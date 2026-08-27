from pydantic import BaseModel
from typing import Optional


class Payment(BaseModel):
    payment_id: str
    transaction_id: str
    merchant_id: str
    customer_id: str

    amount: float
    currency: str = "INR"

    payment_method: str
    status: str

    failure_reason: Optional[str] = None

    attempt_number: int = 1

    razorpay_payment_id: Optional[str] = None