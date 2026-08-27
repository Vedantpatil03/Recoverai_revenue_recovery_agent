import hmac
import hashlib
from datetime import datetime

from app.config.settings import RAZORPAY_KEY_SECRET
from app.database.connection import db


def verify_razorpay_payment(
    razorpay_order_id: str,
    razorpay_payment_id: str,
    razorpay_signature: str
):
    # ---------------------------------------------------------
    # 1. Find our recovery action using OUR stored order ID
    # ---------------------------------------------------------

    action = db.recovery_actions.find_one({
        "razorpay_order_id": razorpay_order_id
    })

    if not action:
        return {
            "success": False,
            "message": "Recovery action not found"
        }

    # ---------------------------------------------------------
    # 2. Create expected Razorpay signature
    # ---------------------------------------------------------

    message = (
        razorpay_order_id
        + "|"
        + razorpay_payment_id
    )

    generated_signature = hmac.new(
        RAZORPAY_KEY_SECRET.encode("utf-8"),
        message.encode("utf-8"),
        hashlib.sha256
    ).hexdigest()

    # ---------------------------------------------------------
    # 3. Secure signature verification
    # ---------------------------------------------------------

    if not hmac.compare_digest(
        generated_signature,
        razorpay_signature
    ):
        return {
            "success": False,
            "message": "Invalid Razorpay payment signature"
        }

    # ---------------------------------------------------------
    # 4. Idempotency check
    # ---------------------------------------------------------

    if action.get("status") == "successful":
        return {
            "success": True,
            "message": "Payment already processed",
            "action_id": action["action_id"],
            "recovered_amount": action.get(
                "recovered_amount",
                0
            )
        }

    # ---------------------------------------------------------
    # 5. Find recovery case
    # ---------------------------------------------------------

    case = db.recovery_cases.find_one({
        "case_id": action["case_id"]
    })

    if not case:
        return {
            "success": False,
            "message": "Recovery case not found"
        }

    # ---------------------------------------------------------
    # 6. Find original payment
    # ---------------------------------------------------------

    payment = db.payments.find_one({
        "payment_id": case["source_id"]
    })

    if not payment:
        return {
            "success": False,
            "message": "Original payment not found"
        }

    amount_to_recover = case["amount_at_risk"]

    # ---------------------------------------------------------
    # 7. Update original payment
    # ---------------------------------------------------------

    db.payments.update_one(
        {
            "payment_id": case["source_id"]
        },
        {
            "$set": {
                "status": "successful",
                "razorpay_payment_id": razorpay_payment_id,
                "razorpay_order_id": razorpay_order_id,

                # Store verified signature for audit/reconciliation
                "razorpay_signature": razorpay_signature
            }
        }
    )

    # ---------------------------------------------------------
    # 8. Update recovery action
    # ---------------------------------------------------------

    db.recovery_actions.update_one(
        {
            "action_id": action["action_id"],
            "status": "pending"
        },
        {
            "$set": {
                "status": "successful",
                "completed_at": datetime.utcnow(),
                "result": "success",
                "recovered_amount": amount_to_recover,
                "razorpay_payment_id": razorpay_payment_id
            }
        }
    )

    # ---------------------------------------------------------
    # 9. Update recovery case
    # ---------------------------------------------------------

    db.recovery_cases.update_one(
        {
            "case_id": case["case_id"]
        },
        {
            "$set": {
                "status": "recovered",
                "recovered_amount": amount_to_recover
            }
        }
    )

    # ---------------------------------------------------------
    # 10. Create audit log
    # ---------------------------------------------------------

    db.audit_logs.insert_one({
        "event_type": "RECOVERY_SUCCESS",
        "case_id": case["case_id"],
        "action_id": action["action_id"],
        "payment_id": case["source_id"],
        "razorpay_payment_id": razorpay_payment_id,
        "amount": amount_to_recover,
        "result": "success",
        "message": (
            "Payment successfully verified "
            "and revenue recovered"
        )
    })

    # ---------------------------------------------------------
    # 11. Return successful result
    # ---------------------------------------------------------

    return {
        "success": True,
        "message": "Payment verified and revenue recovered",
        "case_id": case["case_id"],
        "action_id": action["action_id"],
        "recovered_amount": amount_to_recover
    }