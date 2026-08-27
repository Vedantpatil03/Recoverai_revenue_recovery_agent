from pydantic import BaseModel
from typing import Optional


class ProductDetails(BaseModel):
    product_id: str
    product_name: str
    quantity: int = 1


class Transaction(BaseModel):
    transaction_id: str
    merchant_id: str
    customer_id: str
    order_id: str

    amount: float
    currency: str = "INR"

    status: str

    product_details: Optional[ProductDetails] = None