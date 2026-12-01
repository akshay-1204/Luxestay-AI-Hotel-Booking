from pydantic import BaseModel, Field
from typing import Optional
from datetime import date, datetime

class BookingQuoteRequest(BaseModel):
    hotel_id: int
    room_id: Optional[int] = None
    check_in: date
    check_out: date
    number_of_rooms: int = Field(default=1, gt=0)

class BookingQuoteResponse(BaseModel):
    hotel_id: int
    hotel_name: str
    room_id: Optional[int] = None
    nights: int
    number_of_rooms: int
    price_per_night: float
    total_amount: float
    advance_percentage: int
    advance_amount: float
    remaining_amount: float

class BookingCreate(BaseModel):
    customer_id: Optional[int] = None
    hotel_id: int
    room_id: Optional[int] = None
    check_in: date
    check_out: date
    number_of_rooms: int = Field(default=1, gt=0)
    guests: int = Field(default=1, ge=1)

class BookingCancelRequest(BaseModel):
    reason: Optional[str] = ""

class BookingResponse(BaseModel):
    id: int
    customer_id: int
    hotel_id: int
    room_id: Optional[int] = None
    check_in: date
    check_out: date
    number_of_rooms: int
    guests: int
    total_nights: int
    price_per_night: float
    total_amount: float
    advance_amount: float
    remaining_amount: float
    status: str
    payment_status: str
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True

