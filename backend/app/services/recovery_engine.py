from app.database.connection import db
from app.services.policy_engine import check_payment_retry_policy


def analyze_failed_payment(payment_id: str):

    # 1. Find payment
    payment = db.payments.find_one({
        "payment_id": payment_id
    })

    if not payment:
        return {
            "success": False,
            "message": "Payment not found"
        }

    # 2. Check whether payment actually failed
    if payment["status"] != "failed":
        return {
            "success": False,
            "message": "Payment is not eligible for recovery"
        }

    # 3. Get merchant policy
    policy_check = check_payment_retry_policy(
        merchant_id=payment["merchant_id"],
        attempt_number=payment["attempt_number"]
    )

    # 4. Policy blocked recovery
    if not policy_check["allowed"]:
        return {
            "success": False,
            "decision": "BLOCK",
            "reason": policy_check["reason"]
        }

    # 5. Basic recovery decision
    if payment["failure_reason"] == "temporary_failure":

        return {
            "success": True,
            "decision": "RETRY_PAYMENT",
            "reason": "Temporary payment failure",
            "amount_at_risk": payment["amount"]
        }

    return {
        "success": True,
        "decision": "NO_ACTION",
        "reason": "Payment failure is not currently eligible for automatic retry"
    }