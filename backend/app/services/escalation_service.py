from datetime import datetime

from app.database.connection import db


def escalate_recovery_case(case_id: str):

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

    if case.get("recommended_action") != "escalate":

        return {
            "success": False,
            "message": (
                "Escalation is not the recommended action "
                "for this case"
            )
        }


    # =========================================================
    # 3. Check existing escalation
    # =========================================================

    existing_action = db.recovery_actions.find_one({

        "case_id": case_id,

        "action_type": "escalate",

        "status": "successful"

    })


    if existing_action:

        return {

            "success": True,

            "message": "Case already escalated",

            "case_id": case_id,

            "action_id":
                existing_action["action_id"]

        }


    # =========================================================
    # 4. Generate action ID
    # =========================================================

    action_id = f"ACT-ESC-{case_id}"


    # =========================================================
    # 5. Create escalation action
    # =========================================================

    db.recovery_actions.insert_one({

        "action_id": action_id,

        "case_id": case_id,

        "action_type": "escalate",

        "status": "successful",

        "reason": case.get(

            "decision_reason",

            "Case escalated for manual review"

        ),

        "priority": "high",

        "attempted_at": datetime.utcnow(),

        "completed_at": datetime.utcnow(),

        "result": "success",

        "recovered_amount": 0

    })


    # =========================================================
    # 6. Update recovery case
    # =========================================================

    db.recovery_cases.update_one(

        {
            "case_id": case_id
        },

        {
            "$set": {
                "status": "action_required"
            }
        }

    )


    # =========================================================
    # 7. Create audit log
    # =========================================================

    db.audit_logs.insert_one({

        "event_type": "RECOVERY_ESCALATED",

        "case_id": case_id,

        "action_id": action_id,

        "payment_id": case.get(
            "source_id"
        ),

        "amount": case.get(
            "amount_at_risk",
            0
        ),

        "priority": "high",

        "result": "success",

        "message": (
            "Recovery case escalated for manual review"
        )

    })


    # =========================================================
    # 8. Return result
    # =========================================================

    return {

        "success": True,

        "message": (
            "Recovery case successfully escalated"
        ),

        "case_id": case_id,

        "action_id": action_id,

        "priority": "high"

    }