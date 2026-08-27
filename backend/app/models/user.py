from pydantic import BaseModel, EmailStr


class User(BaseModel):
    user_id: str
    name: str
    email: EmailStr
    role: str
    merchant_id: str
    is_active: bool = True