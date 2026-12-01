from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class CustomerCreate(BaseModel):
    name: str
    email: str = Field(min_length=3)
    phone: str = ""

class CustomerResponse(BaseModel):
    id: int
    user_id: Optional[int] = None
    name: str
    email: str
    phone: str
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True
