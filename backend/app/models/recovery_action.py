from pydantic import BaseModel
from typing import Optional


class RecoveryAction(BaseModel):
    action_id: str
    case_id: str

    action_type: str

    status: str = "pending"

    reason: Optional[str] = None

    attempted_at: Optional[str] = None
    completed_at: Optional[str] = None

    result: Optional[str] = None

    recovered_amount: float = 0.0