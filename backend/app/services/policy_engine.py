from app.database.connection import db


def check_payment_retry_policy(
    merchant_id: str,
    attempt_number: int
):
    policy = db.policies.find_one({
        "merchant_id": merchant_id
    })

    if not policy:
        return {
            "allowed": False,
            "reason": "No policy found for merchant"
        }

    if not policy["auto_recovery_enabled"]:
        return {
            "allowed": False,
            "reason": "Automatic recovery is disabled"
        }

    if attempt_number > policy["max_payment_retries"]:
        return {
            "allowed": False,
            "reason": "Maximum payment retry limit reached"
        }

    return {
        "allowed": True,
        "reason": "Payment retry is within policy limits"
    }