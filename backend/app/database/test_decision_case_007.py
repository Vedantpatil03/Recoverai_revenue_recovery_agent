from app.database.connection import db

from app.services.payment_service import create_payment
from app.services.recovery_case_service import create_recovery_case
from app.services.recovery_action_service import create_recovery_action


print("\n========================================")
print("RECOVERAI ESCALATION CASE TEST - PAY007")
print("========================================\n")


# =========================================================
# 1. Create PAY007
# =========================================================

payment = {
    "payment_id": "PAY007",
    "transaction_id": "TXN007",
    "merchant_id": "MER001",
    "customer_id": "CUS001",
    "amount": 2499,
    "currency": "INR",
    "payment_method": "upi",
    "status": "failed",

    # Payment failure reason
    "failure_reason": "temporary_failure",

    # Third attempt
    # Decision Engine should escalate
    "attempt_number": 3
}

payment_result = create_payment(payment)

print("PAY007:")
print(payment_result)


# =========================================================
# 2. Create REC007
#
# Do NOT provide recommended_action.
#
# Recovery Case Service / Decision Engine should
# determine the correct action automatically.
# =========================================================

recovery_case = {
    "case_id": "REC007",
    "merchant_id": "MER001",
    "customer_id": "CUS001",
    "case_type": "failed_payment",
    "source_id": "PAY007",
    "amount_at_risk": 2499,
    "currency": "INR",
    "status": "action_required",
    "recovered_amount": 0
}

case_result = create_recovery_case(
    recovery_case
)

print("\nREC007:")
print(case_result)


# =========================================================
# 3. Check Decision Engine Result
# =========================================================

recommended_action = case_result.get(
    "recommended_action"
)

decision_reason = case_result.get(
    "decision_reason"
)

decision_priority = case_result.get(
    "decision_priority"
)


print("\nDecision:")
print(
    f"Action   : {recommended_action}"
)

print(
    f"Reason   : {decision_reason}"
)

print(
    f"Priority : {decision_priority}"
)


# =========================================================
# 4. Retry action should NOT be created
#
# Escalation means RecoverAI should NOT automatically
# create a Razorpay retry action.
# =========================================================

if recommended_action == "retry_payment":

    recovery_action = {
        "action_id": "ACT-PAY007",
        "case_id": "REC007",
        "action_type": "retry_payment",
        "status": "pending",
        "reason": decision_reason,
        "attempted_at": None,
        "completed_at": None,
        "result": None,
        "recovered_amount": 0
    }

    action_result = create_recovery_action(
        recovery_action
    )

    print("\nWARNING:")
    print("Retry action was created unexpectedly.")

    print("\nACT-PAY007:")
    print(action_result)

else:

    print("\nNo retry action created.")

    print(
        "Correct: RecoverAI recommended "
        f"'{recommended_action}'."
    )


# =========================================================
# 5. Final Validation
# =========================================================

if (
    recommended_action == "escalate"
    and decision_priority == "high"
):

    print("\n========================================")
    print("ESCALATION DECISION VERIFIED")
    print("========================================")

    print(
        "RecoverAI correctly detected "
        "multiple failed attempts."
    )

    print(
        "Recommended Action : escalate"
    )

    print(
        "Priority            : high"
    )

    print(
        "Automatic Retry     : BLOCKED"
    )

else:

    print("\n========================================")
    print("ESCALATION DECISION NOT AS EXPECTED")
    print("========================================")

    print(
        "Expected:"
    )

    print(
        "Action   : escalate"
    )

    print(
        "Priority : high"
    )


print("\n========================================")
print("ESCALATION CASE TEST COMPLETE")
print("========================================")