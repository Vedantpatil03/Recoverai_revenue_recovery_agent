from app.database.connection import db

from app.services.payment_service import create_payment
from app.services.recovery_case_service import create_recovery_case
from app.services.recovery_action_service import create_recovery_action


print("\n========================================")
print("RECOVERAI DECISION CASE TEST - PAY004")
print("========================================\n")


# =========================================================
# 1. Create PAY004
# =========================================================

payment = {
    "payment_id": "PAY004",
    "transaction_id": "TXN004",
    "merchant_id": "MER001",
    "customer_id": "CUS001",
    "amount": 2499,
    "currency": "INR",
    "payment_method": "upi",
    "status": "failed",
    "failure_reason": "temporary_failure",
    "attempt_number": 1
}

payment_result = create_payment(payment)

print("PAY004:")
print(payment_result)


# =========================================================
# 2. Create REC004
#
# IMPORTANT:
# We intentionally DO NOT provide:
#
# recommended_action
#
# because the Decision Engine should determine it.
# =========================================================

recovery_case = {
    "case_id": "REC004",
    "merchant_id": "MER001",
    "customer_id": "CUS001",
    "case_type": "failed_payment",
    "source_id": "PAY004",
    "amount_at_risk": 2499,
    "currency": "INR",
    "status": "action_required",
    "recovered_amount": 0
}

case_result = create_recovery_case(
    recovery_case
)

print("\nREC004:")
print(case_result)


# =========================================================
# 3. Create Recovery Action only if the decision
#    recommends retry_payment
# =========================================================

if case_result.get("recommended_action") == "retry_payment":

    recovery_action = {
        "action_id": "ACT-PAY004",
        "case_id": "REC004",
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

    print("\nACT-PAY004:")
    print(action_result)

else:

    print(
        "\nNo retry action created because "
        "Decision Engine did not recommend retry_payment."
    )


print("\n========================================")
print("DECISION CASE TEST COMPLETE")
print("========================================")