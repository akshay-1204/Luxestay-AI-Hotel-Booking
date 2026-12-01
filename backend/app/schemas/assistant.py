from pydantic import BaseModel, Field
from datetime import date
from typing import Optional

class AssistantRequest(BaseModel):
    query: str = Field(min_length=1)
    messages: Optional[list[dict]] = None
    customer_id: Optional[int] = None
    hotel_id: Optional[int] = None
    booking_id: Optional[int] = None
    location: Optional[str] = None
    check_in: Optional[date] = None
    check_out: Optional[date] = None
    guests: int = Field(default=1, ge=1, le=20)
    number_of_rooms: int = Field(default=1, ge=1, le=10)

class ApprovalRequest(BaseModel):
    approved: bool

class AssistantResponse(BaseModel):
    status: str
    response: str
    thread_id: Optional[str] = None
    approval_required: bool = False
    details: Optional[dict] = None

