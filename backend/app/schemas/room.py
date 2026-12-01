from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class RoomCreate(BaseModel):
    room_type: str = Field(min_length=2)  # e.g., Deluxe, Standard, Suite
    price_per_night: float = Field(gt=0)
    total_rooms: int = Field(gt=0)
    available_rooms: Optional[int] = None
    max_occupancy: int = Field(default=2, gt=0)
    description: str = ""

class RoomUpdate(BaseModel):
    room_type: Optional[str] = None
    price_per_night: Optional[float] = None
    total_rooms: Optional[int] = None
    available_rooms: Optional[int] = None
    max_occupancy: Optional[int] = None
    description: Optional[str] = None
    is_active: Optional[bool] = None

class RoomResponse(BaseModel):
    id: int
    hotel_id: int
    room_type: str
    price_per_night: float
    total_rooms: int
    available_rooms: int
    max_occupancy: int
    description: str
    is_active: bool
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class AvailabilityResponse(BaseModel):
    hotel_id: int
    room_id: Optional[int] = None
    check_in: str
    check_out: str
    available_rooms: int

