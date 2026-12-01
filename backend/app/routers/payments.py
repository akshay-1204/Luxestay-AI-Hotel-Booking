from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Request, Header
from sqlalchemy.orm import Session
from app.db import get_db
from app.models.booking import Booking
from app.models.payment import Payment
from app.schemas.payment import (
    PaymentCreate, RazorpayOrderCreate, RazorpayOrderResponse,
    RazorpayVerifyRequest, PaymentResponse
)
from app.services.payment_service import payment_service
from app.payments.razorpay_service import razorpay_service

router = APIRouter(prefix="/payments", tags=["Payments"])

@router.post("/create-order", response_model=RazorpayOrderResponse)
def create_razorpay_order(payload: RazorpayOrderCreate, db: Session = Depends(get_db)):
    try:
        return payment_service.create_advance_order(db, payload.booking_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/verify")
def verify_payment(payload: RazorpayVerifyRequest, db: Session = Depends(get_db)):
    try:
        booking = payment_service.verify_and_confirm_payment(
            db=db,
            booking_id=payload.booking_id,
            razorpay_order_id=payload.razorpay_order_id,
            razorpay_payment_id=payload.razorpay_payment_id,
            razorpay_signature=payload.razorpay_signature
        )
        return {
            "status": "success",
            "message": "Payment verified and booking confirmed successfully",
            "booking_id": booking.id,
            "booking_status": booking.status
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/webhook")
async def razorpay_webhook(
    request: Request,
    x_razorpay_signature: Optional[str] = Header(None),
    db: Session = Depends(get_db)
):
    body_bytes = await request.body()
    if x_razorpay_signature:
        if not razorpay_service.verify_webhook_signature(body_bytes, x_razorpay_signature):
            raise HTTPException(status_code=400, detail="Invalid webhook signature")
    payload = await request.json()
    payment_service.process_webhook(db, payload)
    return {"status": "ok"}

@router.get("/{payment_id}", response_model=PaymentResponse)
def get_payment(payment_id: int, db: Session = Depends(get_db)):
    payment = db.get(Payment, payment_id)
    if not payment:
        raise HTTPException(status_code=404, detail="Payment record not found")
    return payment

# Legacy endpoint for TESTS.txt compatibility
@router.post("")
def add_payment(payload: PaymentCreate, db: Session = Depends(get_db)):
    booking = db.get(Booking, payload.booking_id)
    if not booking:
        raise HTTPException(status_code=404, detail=f"Booking {payload.booking_id} not found")

    payment = Payment(
        booking_id=booking.id,
        amount=payload.amount,
        payment_status=payload.payment_status,
        payment_method=payload.payment_method
    )
    db.add(payment)
    if payload.payment_status == "PAID":
        booking.status = "CONFIRMED"
        booking.payment_status = "PAID"
    db.commit()
    db.refresh(payment)
    return {
        "payment_id": payment.id,
        "booking_id": payment.booking_id,
        "amount": float(payment.amount),
        "payment_status": payment.payment_status,
        "payment_method": payment.payment_method
    }

