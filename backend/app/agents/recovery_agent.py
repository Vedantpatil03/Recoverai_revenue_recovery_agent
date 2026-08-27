from datetime import datetime

from app.database.connection import db

from app.services.recovery_decision_engine import (
    decide_recovery_action
)

from app.services.recovery_execution import (
    prepare_recovery_payment
)

from app.services.reminder_service import (
    send_recovery_reminder
)

from app.services.escalation_service import (
    escalate_recovery_case
)


# ============================================================
# RecoverAI Agent
# ============================================================
#
# Responsible for:
#
# 1. Detecting a failed payment
# 2. Finding / creating its recovery case
# 3. Asking the Decision Engine for the best intervention
# 4. Applying the decision to the recovery case
# 5. Executing the bounded recovery action
# 6. Returning the result
#
# The Agent does NOT duplicate:
#
# - Decision Engine logic
# - Policy Engine logic
# - Razorpay logic
# - Reminder logic
# - Escalation logic
#
# It orchestrates those existing services.
# ============================================================


def run_recovery_agent(payment_id: str):

    # ========================================================
    # 1. DETECT REVENUE AT RISK
    # ========================================================

    payment = db.payments.find_one({
        "payment_id": payment_id
    })

    if not payment:

        return {
            "success": False,
            "stage": "detection",
            "message": "Payment not found"
        }


    # ========================================================
    # 2. CHECK PAYMENT STATUS
    # ========================================================

    if payment.get("status") != "failed":

        return {
            "success": False,
            "stage": "detection",
            "message": (
                "Payment is not eligible for recovery"
            ),
            "payment_id": payment_id
        }


    # ========================================================
    # 3. FIND EXISTING RECOVERY CASE
    # ========================================================

    recovery_case = db.recovery_cases.find_one({

        "source_id": payment_id,

        "case_type": "failed_payment"

    })


    # ========================================================
    # 4. CREATE RECOVERY CASE IF REQUIRED
    # ========================================================

    if not recovery_case:

        case_id = f"REC-{payment_id}"

        recovery_case = {

            "case_id": case_id,

            "merchant_id":
                payment["merchant_id"],

            "customer_id":
                payment["customer_id"],

            "case_type":
                "failed_payment",

            "source_id":
                payment_id,

            "amount_at_risk":
                payment["amount"],

            "currency":
                payment.get("currency", "INR"),

            "status":
                "action_required",

            "recovered_amount":
                0
        }

        # ----------------------------------------------------
        # IMPORTANT:
        # Use the existing Decision Engine before inserting
        # the case so the decision is stored with the case.
        # ----------------------------------------------------

        decision = decide_recovery_action(

            merchant_id=
                payment["merchant_id"],

            amount_at_risk=
                payment["amount"],

            failure_reason=
                payment.get(
                    "failure_reason",
                    "unknown_failure"
                ),

            attempt_number=
                payment.get(
                    "attempt_number",
                    1
                )
        )


        recovery_case["recommended_action"] = (
            decision["action"]
        )

        recovery_case["decision_reason"] = (
            decision["reason"]
        )

        recovery_case["decision_priority"] = (
            decision["priority"]
        )


        result = db.recovery_cases.insert_one(
            recovery_case
        )

        recovery_case["_id"] = result.inserted_id


    # ========================================================
    # 5. CASE ALREADY EXISTS
    # ========================================================

    else:

        case_id = recovery_case["case_id"]

        # ----------------------------------------------------
        # If the case has already been recovered, STOP.
        # ----------------------------------------------------

        if recovery_case.get("status") == "recovered":

            return {

                "success": True,

                "stage": "stop",

                "message":
                    "Recovery case is already recovered",

                "payment_id":
                    payment_id,

                "case_id":
                    case_id,

                "status":
                    "recovered",

                "action":
                    "none"
            }


        # ----------------------------------------------------
        # Re-evaluate the decision for the current payment.
        # ----------------------------------------------------

        decision = decide_recovery_action(

            merchant_id=
                payment["merchant_id"],

            amount_at_risk=
                recovery_case["amount_at_risk"],

            failure_reason=
                payment.get(
                    "failure_reason",
                    "unknown_failure"
                ),

            attempt_number=
                payment.get(
                    "attempt_number",
                    1
                )
        )


        # ----------------------------------------------------
        # Update current decision
        # ----------------------------------------------------

        db.recovery_cases.update_one(

            {
                "_id":
                    recovery_case["_id"]
            },

            {
                "$set": {

                    "recommended_action":
                        decision["action"],

                    "decision_reason":
                        decision["reason"],

                    "decision_priority":
                        decision["priority"],

                    "status":
                        "action_required"

                }
            }
        )


        # Update local object

        recovery_case[
            "recommended_action"
        ] = decision["action"]

        recovery_case[
            "decision_reason"
        ] = decision["reason"]

        recovery_case[
            "decision_priority"
        ] = decision["priority"]


    # ========================================================
    # 6. GET FINAL AGENT DECISION
    # ========================================================

    action = recovery_case.get(
        "recommended_action"
    )

    reason = recovery_case.get(
        "decision_reason",
        "No decision reason available"
    )

    priority = recovery_case.get(
        "decision_priority",
        "normal"
    )


    # ========================================================
    # 7. BOUNDED STOPPING RULE
    # ========================================================

    # If the decision engine says escalate,
    # automatic retry is NOT allowed.

    if action == "escalate":

        result = escalate_recovery_case(
            case_id
        )

        return {

            "success":
                result.get("success", False),

            "stage":
                "execution",

            "agent":
                "RecoverAI",

            "case_id":
                case_id,

            "payment_id":
                payment_id,

            "action":
                "escalate",

            "priority":
                priority,

            "reason":
                reason,

            "execution":
                result
        }


    # ========================================================
    # 8. REMINDER ACTION
    # ========================================================

    if action == "send_reminder":

        result = send_recovery_reminder(
            case_id
        )

        return {

            "success":
                result.get("success", False),

            "stage":
                "execution",

            "agent":
                "RecoverAI",

            "case_id":
                case_id,

            "payment_id":
                payment_id,

            "action":
                "send_reminder",

            "priority":
                priority,

            "reason":
                reason,

            "execution":
                result
        }


    # ========================================================
    # 9. RETRY PAYMENT
    # ========================================================

    if action == "retry_payment":

        # ----------------------------------------------------
        # Check whether a pending retry action already exists.
        # ----------------------------------------------------

        existing_action = db.recovery_actions.find_one({

            "case_id":
                case_id,

            "action_type":
                "retry_payment",

            "status":
                "pending"

        })


        # ----------------------------------------------------
        # Create retry action if required.
        # ----------------------------------------------------

        if not existing_action:

            action_id = (
                f"ACT-{payment_id}"
            )

            db.recovery_actions.insert_one({

                "action_id":
                    action_id,

                "case_id":
                    case_id,

                "action_type":
                    "retry_payment",

                "status":
                    "pending",

                "reason":
                    reason,

                "attempted_at":
                    None,

                "completed_at":
                    None,

                "result":
                    None,

                "recovered_amount":
                    0,

                "created_at":
                    datetime.utcnow()

            })

        else:

            action_id = existing_action[
                "action_id"
            ]


        # ----------------------------------------------------
        # Prepare Razorpay recovery payment.
        #
        # IMPORTANT:
        # This prepares the bounded recovery action.
        # The customer still completes the payment through
        # Razorpay Checkout.
        # ----------------------------------------------------

        result = prepare_recovery_payment(
            case_id
        )


        return {

            "success":
                result.get("success", False),

            "stage":
                "execution",

            "agent":
                "RecoverAI",

            "case_id":
                case_id,

            "payment_id":
                payment_id,

            "action":
                "retry_payment",

            "priority":
                priority,

            "reason":
                reason,

            "action_id":
                action_id,

            "execution":
                result
        }


    # ========================================================
    # 10. UNKNOWN ACTION
    # ========================================================

    return {

        "success": False,

        "stage":
            "decision",

        "agent":
            "RecoverAI",

        "case_id":
            case_id,

        "payment_id":
            payment_id,

        "message":
            "Decision Engine returned an unsupported action",

        "action":
            action
    }