from app.database.connection import db

from app.services.payment_service import create_payment
from app.services.recovery_case_service import create_recovery_case
from app.services.recovery_action_service import create_recovery_action


print("\n========================================")
print("RECOVERAI PERMANENT FAILURE TEST")
print("========================================\n")


# =========================================================
# 1. Create PAY005
# =========================================================

payment = {
    "payment_id": "PAY005",
    "transaction_id": "TXN005",
    "merchant_id": "MER001",
    "customer_id": "CUS001",
    "amount": 2499,
    "currency": "INR",
    "payment_method": "upi",
    "status": "failed",

    # IMPORTANT:
    # This is intentionally a permanent failure.
    "failure_reason": "permanent_failure",

    "attempt_number": 1
}

payment_result = create_payment(payment)

print("PAY005:")
print(payment_result)


# =========================================================
# 2. Create REC005
#
# DO NOT specify recommended_action.
# The Decision Engine must determine it.
# =========================================================

recovery_case = {
    "case_id": "REC005",
    "merchant_id": "MER001",
    "customer_id": "CUS001",
    "case_type": "failed_payment",
    "source_id": "PAY005",
    "amount_at_risk": 2499,
    "currency": "INR",
    "status": "action_required",
    "recovered_amount": 0
}

case_result = create_recovery_case(
    recovery_case
)

print("\nREC005:")
print(case_result)


# =========================================================
# 3. Create retry action ONLY if recommended
#
# For permanent_failure we EXPECT:
#
# send_reminder
#
# Therefore ACT-PAY005 should NOT be created.
# =========================================================

if case_result.get("recommended_action") == "retry_payment":

    recovery_action = {
        "action_id": "ACT-PAY005",
        "case_id": "REC005",
        "action_type": "retry_payment",
        "status": "pending",
        "reason": case_result.get(
            "decision_reason",
            "Recovery decision recommends retry"
        ),
        "attempted_at": None,
        "completed_at": None,
        "result": None,
        "recovered_amount": 0
    }

    action_result = create_recovery_action(
        recovery_action
    )

    print("\nACT-PAY005:")
    print(action_result)

else:

    print(
        "\nNo retry action created."
    )

    print(
        "Decision Engine did not recommend "
        "retry_payment."
    )


print("\n========================================")
print("PERMANENT FAILURE TEST COMPLETE")
print("========================================")