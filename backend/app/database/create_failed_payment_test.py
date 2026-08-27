from app.database.connection import db

from app.services.payment_service import create_payment
from app.services.recovery_case_service import create_recovery_case
from app.services.recovery_action_service import create_recovery_action


print("\n================================")
print("CREATING FAILED PAYMENT TEST")
print("================================\n")


# =========================================================
# 1. Create PAY002
# =========================================================

payment = {
    "payment_id": "PAY002",
    "transaction_id": "TXN002",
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

print("PAY002 created:")
print(payment_result)


# =========================================================
# 2. Create REC002
# =========================================================

recovery_case = {
    "case_id": "REC002",
    "merchant_id": "MER001",
    "customer_id": "CUS001",
    "case_type": "failed_payment",
    "source_id": "PAY002",
    "amount_at_risk": 2499,
    "currency": "INR",
    "status": "action_required",
    "recommended_action": "retry_payment",
    "recovery_probability": None,
    "recovered_amount": 0
}

case_result = create_recovery_case(
    recovery_case
)

print("\nREC002 created:")
print(case_result)


# =========================================================
# 3. Create ACT-PAY002
# =========================================================

recovery_action = {
    "action_id": "ACT-PAY002",
    "case_id": "REC002",
    "action_type": "retry_payment",
    "status": "pending",
    "reason": "Temporary payment failure",
    "attempted_at": None,
    "completed_at": None,
    "result": None,
    "recovered_amount": 0
}

action_result = create_recovery_action(
    recovery_action
)

print("\nACT-PAY002 created:")
print(action_result)


print("\n================================")
print("FAILED PAYMENT TEST READY")
print("================================")