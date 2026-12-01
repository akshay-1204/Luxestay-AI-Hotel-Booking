from pydantic import BaseModel, Field
from typing import Optional

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    role: str
    user_id: int
    email: str

class TokenData(BaseModel):
    user_id: Optional[int] = None
    email: Optional[str] = None
    role: Optional[str] = None

class LoginRequest(BaseModel):
    email: str = Field(min_length=3)
    password: str

class CustomerRegister(BaseModel):
    name: str = Field(min_length=2)
    email: str = Field(min_length=3)
    phone: str = ""
    password: str = Field(min_length=6)

class HotelOwnerRegister(BaseModel):
    business_name: str = Field(min_length=2)
    email: str = Field(min_length=3)
    phone: str = ""
    password: str = Field(min_length=6)

class UserResponse(BaseModel):
    id: int
    email: str
    role: str
    is_active: bool

    class Config:
        from_attributes = True
