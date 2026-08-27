from datetime import datetime

from app.database.connection import db


def send_recovery_reminder(case_id: str):

    # =========================================================
    # 1. Find recovery case
    # =========================================================

    case = db.recovery_cases.find_one({
        "case_id": case_id
    })

    if not case:

        return {
            "success": False,
            "message": "Recovery case not found"
        }


    # =========================================================
    # 2. Check AI recommendation
    # =========================================================

    if case.get("recommended_action") != "send_reminder":

        return {
            "success": False,
            "message": (
                "Reminder is not the recommended action "
                "for this case"
            )
        }


    # =========================================================
    # 3. Check whether reminder already completed
    # =========================================================

    existing_action = db.recovery_actions.find_one({
        "case_id": case_id,
        "action_type": "send_reminder",
        "status": "successful"
    })

    if existing_action:

        return {
            "success": True,
            "message": "Reminder already sent",
            "case_id": case_id,
            "action_id": existing_action["action_id"]
        }


    # =========================================================
    # 4. Generate action ID
    # =========================================================

    action_id = f"ACT-REM-{case_id}"


    # =========================================================
    # 5. Create recovery action
    # =========================================================

    db.recovery_actions.insert_one({

        "action_id": action_id,

        "case_id": case_id,

        "action_type": "send_reminder",

        "status": "successful",

        "reason": case.get(
            "decision_reason",
            "Payment reminder recommended"
        ),

        "attempted_at": datetime.utcnow(),

        "completed_at": datetime.utcnow(),

        "result": "success",

        "recovered_amount": 0

    })


    # =========================================================
    # 6. Create audit log
    # =========================================================

    db.audit_logs.insert_one({

        "event_type": "RECOVERY_REMINDER_SENT",

        "case_id": case_id,

        "action_id": action_id,

        "payment_id": case.get("source_id"),

        "amount": case.get(
            "amount_at_risk",
            0
        ),

        "result": "success",

        "message": (
            "Payment reminder successfully sent"
        )

    })


    # =========================================================
    # 7. Return result
    # =========================================================

    return {

        "success": True,

        "message": (
            "Payment reminder successfully sent"
        ),

        "case_id": case_id,

        "action_id": action_id

    }