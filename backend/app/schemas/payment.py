from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class PaymentCreate(BaseModel):
    booking_id: int
    amount: float = Field(gt=0)
    payment_status: str = "PAID"
    payment_method: str = "CARD"

class RazorpayOrderCreate(BaseModel):
    booking_id: int

class RazorpayOrderResponse(BaseModel):
    order_id: str
    booking_id: int
    amount: float
    currency: str = "INR"
    key_id: str

class RazorpayVerifyRequest(BaseModel):
    booking_id: int
    razorpay_order_id: str
    razorpay_payment_id: str
    razorpay_signature: str

class PaymentResponse(BaseModel):
    id: int
    booking_id: int
    razorpay_order_id: Optional[str] = None
    razorpay_payment_id: Optional[str] = None
    amount: float
    payment_status: str
    payment_method: str
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True

