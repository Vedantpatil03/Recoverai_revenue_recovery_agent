from app.database.connection import db

from app.services.payment_service import create_payment
from app.services.recovery_case_service import create_recovery_case
from app.services.recovery_action_service import create_recovery_action


print("\n========================================")
print("RECOVERAI ESCALATION TEST")
print("========================================\n")


# =========================================================
# 1. Create PAY006
# =========================================================

payment = {
    "payment_id": "PAY006",
    "transaction_id": "TXN006",
    "merchant_id": "MER001",
    "customer_id": "CUS001",
    "amount": 2499,
    "currency": "INR",
    "payment_method": "upi",
    "status": "failed",

    # Temporary failure
    "failure_reason": "temporary_failure",

    # IMPORTANT:
    # Third attempt
    "attempt_number": 3
}

payment_result = create_payment(payment)

print("PAY006:")
print(payment_result)


# =========================================================
# 2. Create REC006
#
# No recommended_action supplied.
# Decision Engine must determine it.
# =========================================================

recovery_case = {
    "case_id": "REC006",
    "merchant_id": "MER001",
    "customer_id": "CUS001",
    "case_type": "failed_payment",
    "source_id": "PAY006",
    "amount_at_risk": 2499,
    "currency": "INR",
    "status": "action_required",
    "recovered_amount": 0
}

case_result = create_recovery_case(
    recovery_case
)

print("\nREC006:")
print(case_result)


# =========================================================
# 3. Retry action should NOT be created
# =========================================================

if case_result.get("recommended_action") == "retry_payment":

    recovery_action = {
        "action_id": "ACT-PAY006",
        "case_id": "REC006",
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

    print("\nACT-PAY006:")
    print(action_result)

else:

    print("\nNo retry action created.")
    print(
        "Decision Engine recommended "
        "a non-retry action."
    )


print("\n========================================")
print("ESCALATION TEST COMPLETE")
print("========================================")