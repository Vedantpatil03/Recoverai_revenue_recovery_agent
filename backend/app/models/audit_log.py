from pydantic import BaseModel
from typing import Optional


class AuditLog(BaseModel):
    audit_id: str

    case_id: str
    merchant_id: str

    event_type: str
    actor: str

    action: Optional[str] = None
    reason: Optional[str] = None

    result: Optional[str] = None

    metadata: Optional[dict] = None