from pydantic import BaseModel, EmailStr
from typing import Optional


class RecoverySettings(BaseModel):
    auto_recovery_enabled: bool = True
    max_payment_retries: int = 2
    max_reminders: int = 3


class Merchant(BaseModel):
    merchant_id: str
    business_name: str
    email: EmailStr
    phone: Optional[str] = None
    industry: Optional[str] = None
    currency: str = "INR"
    razorpay_account_id: Optional[str] = None
    recovery_settings: RecoverySettings = RecoverySettings()