from app.database.connection import db
from app.services.policy_engine import check_payment_retry_policy
from app.services.razorpay_service import create_order
from app.config.settings import RAZORPAY_KEY_ID


def prepare_recovery_payment(case_id: str):

    # =========================================================
    # 1. Find recovery case
    # =========================================================

    recovery_case = db.recovery_cases.find_one({
        "case_id": case_id
    })

    if not recovery_case:
        return {
            "success": False,
            "message": "Recovery case not found"
        }

    # =========================================================
    # 2. Check recovery case status
    # =========================================================

    if recovery_case.get("status") == "recovered":
        return {
            "success": False,
            "message": "Recovery case is already recovered"
        }

    # =========================================================
    # 3. Check recommended action
    # =========================================================

    if recovery_case.get("recommended_action") != "retry_payment":
        return {
            "success": False,
            "message": (
                "Recovery case is not eligible "
                "for payment retry"
            )
        }

    # =========================================================
    # 4. Find pending recovery action
    # =========================================================

    action = db.recovery_actions.find_one({
        "case_id": case_id,
        "action_type": "retry_payment",
        "status": "pending"
    })

    if not action:
        return {
            "success": False,
            "message": "No pending retry action found"
        }

    # =========================================================
    # 5. Find original payment
    # =========================================================

    payment = db.payments.find_one({
        "payment_id": recovery_case["source_id"]
    })

    if not payment:
        return {
            "success": False,
            "message": "Original payment not found"
        }

    # =========================================================
    # 6. Check merchant retry policy
    # =========================================================

    policy_result = check_payment_retry_policy(
        merchant_id=recovery_case["merchant_id"],
        attempt_number=payment["attempt_number"]
    )

    if not policy_result["allowed"]:
        return {
            "success": False,
            "decision": "BLOCK",
            "reason": policy_result["reason"]
        }

    # =========================================================
    # 7. Prevent duplicate Razorpay order creation
    # =========================================================

    existing_order_id = action.get("razorpay_order_id")

    if existing_order_id:
        return {
            "success": True,
            "case_id": case_id,
            "action_id": action["action_id"],
            "razorpay_order_id": existing_order_id,
            "amount": recovery_case["amount_at_risk"] * 100,
            "currency": recovery_case["currency"],
            "razorpay_key_id": RAZORPAY_KEY_ID,
            "message": "Existing Razorpay order reused"
        }

    # =========================================================
    # 8. Create Razorpay Test Order
    # =========================================================

    amount_in_paise = int(
        recovery_case["amount_at_risk"] * 100
    )

    order = create_order(
        amount=recovery_case["amount_at_risk"],
        currency=recovery_case["currency"],
        receipt=case_id
    )

    # =========================================================
    # 9. Save Razorpay order ID
    # =========================================================

    db.recovery_actions.update_one(
        {
            "_id": action["_id"],
            "status": "pending"
        },
        {
            "$set": {
                "razorpay_order_id": order["id"]
            }
        }
    )

    # =========================================================
    # 10. Return Checkout information
    # =========================================================

    return {
        "success": True,
        "case_id": case_id,
        "action_id": action["action_id"],
        "razorpay_order_id": order["id"],
        "amount": order["amount"],
        "currency": order["currency"],
        "razorpay_key_id": RAZORPAY_KEY_ID
    }