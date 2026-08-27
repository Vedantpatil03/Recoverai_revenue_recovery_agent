from app.database.connection import db
from app.services.recovery_engine import analyze_failed_payment


def process_failed_payment(payment_id: str):

    # 1. Analyze payment
    decision = analyze_failed_payment(payment_id)

    if not decision["success"]:
        return decision

    # 2. Get payment
    payment = db.payments.find_one({
        "payment_id": payment_id
    })

    if not payment:
        return {
            "success": False,
            "message": "Payment not found"
        }

    # 3. Handle retry decision
    if decision["decision"] == "RETRY_PAYMENT":

        # ---------------------------------
        # Find existing recovery case
        # ---------------------------------

        existing_case = db.recovery_cases.find_one({
            "source_id": payment_id,
            "case_type": "failed_payment"
        })

        if existing_case:

            case_id = existing_case["case_id"]

            # Update existing case
            db.recovery_cases.update_one(
                {"_id": existing_case["_id"]},
                {
                    "$set": {
                        "status": "action_required",
                        "recommended_action": "retry_payment"
                    }
                }
            )

        else:

            case_id = f"REC-{payment_id}"

            recovery_case = {
                "case_id": case_id,
                "merchant_id": payment["merchant_id"],
                "customer_id": payment["customer_id"],
                "case_type": "failed_payment",
                "source_id": payment_id,
                "amount_at_risk": payment["amount"],
                "currency": payment["currency"],
                "status": "action_required",
                "recommended_action": "retry_payment",
                "recovery_probability": None,
                "recovered_amount": 0
            }

            db.recovery_cases.insert_one(recovery_case)

        # ---------------------------------
        # Check existing recovery action
        # ---------------------------------

        existing_action = db.recovery_actions.find_one({
            "case_id": case_id,
            "action_type": "retry_payment",
            "status": "pending"
        })

        if existing_action:

            return {
                "success": True,
                "case_id": case_id,
                "action_id": existing_action["action_id"],
                "decision": "RETRY_PAYMENT",
                "message": "Recovery action already exists",
                "amount_at_risk": payment["amount"]
            }

        # ---------------------------------
        # Create new recovery action
        # ---------------------------------

        action_id = f"ACT-{payment_id}"

        action = {
            "action_id": action_id,
            "case_id": case_id,
            "action_type": "retry_payment",
            "status": "pending",
            "reason": decision["reason"],
            "attempted_at": None,
            "completed_at": None,
            "result": None,
            "recovered_amount": 0
        }

        db.recovery_actions.insert_one(action)

        return {
            "success": True,
            "case_id": case_id,
            "action_id": action_id,
            "decision": "RETRY_PAYMENT",
            "amount_at_risk": payment["amount"]
        }

    return decision