from app.services.policy_engine import check_payment_retry_policy


result = check_payment_retry_policy(
    merchant_id="MER001",
    attempt_number=3
)

print(result)