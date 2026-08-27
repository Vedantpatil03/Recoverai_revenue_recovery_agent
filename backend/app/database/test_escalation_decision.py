from app.services.recovery_decision_engine import (
    decide_recovery_action
)


print("\n================================")
print("ESCALATION DECISION TEST")
print("================================\n")


result = decide_recovery_action(
    merchant_id="MER001",
    amount_at_risk=2499,
    failure_reason="temporary_failure",
    attempt_number=3
)

print("Decision:")
print(result)


print("\n================================")
print("TEST COMPLETE")
print("================================")