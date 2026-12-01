from pydantic import BaseModel
from typing import Optional

class UserStatusUpdate(BaseModel):
    is_active: bool

class HotelApprovalUpdate(BaseModel):
    is_approved: bool

class OwnerApprovalUpdate(BaseModel):
    approval_status: str  # APPROVED or REJECTED

