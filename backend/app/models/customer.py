from pydantic import BaseModel, EmailStr
from typing import Optional


class Customer(BaseModel):
    customer_id: str
    merchant_id: str
    name: str
    email: EmailStr
    phone: Optional[str] = None

    total_transactions: int = 0
    successful_transactions: int = 0
    failed_transactions: int = 0
    total_spent: float = 0.0