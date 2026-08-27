from pydantic import BaseModel
from typing import Optional


class RecoveryCase(BaseModel):
    case_id: str

    merchant_id: str
    customer_id: str

    case_type: str
    source_id: str

    amount_at_risk: float
    currency: str = "INR"

    status: str = "pending"

    recommended_action: Optional[str] = None
    recovery_probability: Optional[float] = None
    recovered_amount: float = 0.0