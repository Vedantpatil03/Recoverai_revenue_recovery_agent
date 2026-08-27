from pydantic import BaseModel


class Policy(BaseModel):
    policy_id: str
    merchant_id: str

    auto_recovery_enabled: bool = True

    max_payment_retries: int = 2
    max_reminders: int = 3

    minimum_recovery_amount: float = 0.0
    maximum_recovery_amount: float = 100000.0