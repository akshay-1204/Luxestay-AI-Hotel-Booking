from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime

class HotelCreate(BaseModel):
    name: str = Field(min_length=2)
    location: str = Field(min_length=2)
    address: str = ""
    description: str = ""
    contact_number: str = ""
    email: str = ""
    price_per_night: float = Field(default=0.0, ge=0)
    total_rooms: int = Field(default=10, gt=0)

class HotelUpdate(BaseModel):
    name: Optional[str] = None
    location: Optional[str] = None
    address: Optional[str] = None
    description: Optional[str] = None
    contact_number: Optional[str] = None
    email: Optional[str] = None
    price_per_night: Optional[float] = None
    total_rooms: Optional[int] = None
    is_active: Optional[bool] = None

class HotelResponse(BaseModel):
    id: int
    owner_id: Optional[int] = None
    name: str
    location: str
    address: Optional[str] = ""
    description: Optional[str] = ""
    contact_number: Optional[str] = ""
    email: Optional[str] = ""
    price_per_night: float
    total_rooms: int
    is_approved: bool
    is_active: bool
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True

