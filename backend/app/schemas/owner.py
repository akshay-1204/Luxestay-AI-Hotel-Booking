from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime

class HotelOwnerCreate(BaseModel):
    business_name: str
    phone: str = ""

class HotelOwnerResponse(BaseModel):
    id: int
    user_id: int
    business_name: str
    phone: str
    approval_status: str
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True

