from app.database.connection import db
from app.services.recovery_decision_engine import decide_recovery_action


def create_recovery_case(case_data: dict):

    # =========================================================
    # 1. Find the original payment
    # =========================================================

    payment = db.payments.find_one({
        "payment_id": case_data["source_id"]
    })

    if not payment:
        return {
            "success": False,
            "message": "Original payment not found"
        }

    # =========================================================
    # 2. Get payment information required by Decision Engine
    # =========================================================

    merchant_id = case_data["merchant_id"]

    amount_at_risk = case_data["amount_at_risk"]

    failure_reason = payment.get(
        "failure_reason",
        "unknown_failure"
    )

    attempt_number = payment.get(
        "attempt_number",
        1
    )

    # =========================================================
    # 3. Ask Recovery Decision Engine
    # =========================================================

    decision = decide_recovery_action(
        merchant_id=merchant_id,
        amount_at_risk=amount_at_risk,
        failure_reason=failure_reason,
        attempt_number=attempt_number
    )

    # =========================================================
    # 4. Store Decision Engine result
    # =========================================================

    case_data["recommended_action"] = decision["action"]

    case_data["decision_reason"] = decision["reason"]

    case_data["decision_priority"] = decision["priority"]

    # =========================================================
    # 5. Insert recovery case into MongoDB
    # =========================================================

    result = db.recovery_cases.insert_one(
        case_data
    )

    # =========================================================
    # 6. Return result
    # =========================================================

    return {
        "success": True,
        "message": "Recovery case created successfully",
        "case_id": case_data["case_id"],
        "recommended_action": decision["action"],
        "decision_reason": decision["reason"],
        "decision_priority": decision["priority"],
        "database_id": str(result.inserted_id)
    }