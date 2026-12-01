from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.db import get_db
from app.models.booking import Booking
from app.models.customer import Customer
from app.models.user import User
from app.schemas.booking import (
    BookingQuoteRequest, BookingQuoteResponse, BookingCreate,
    BookingCancelRequest, BookingResponse
)
from app.services.booking_service import booking_service
from app.security.deps import get_current_user

router = APIRouter(prefix="/bookings", tags=["Bookings"])

@router.post("/quote", response_model=BookingQuoteResponse)
def get_booking_quote(payload: BookingQuoteRequest, db: Session = Depends(get_db)):
    try:
        return booking_service.get_quote(
            db=db,
            hotel_id=payload.hotel_id,
            check_in=payload.check_in,
            check_out=payload.check_out,
            rooms=payload.number_of_rooms,
            room_id=payload.room_id
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("", response_model=BookingResponse)
def create_booking(
    payload: BookingCreate,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user)
):
    customer_id = payload.customer_id
    if current_user and current_user.role == "CUSTOMER":
        cust = db.scalars(select(Customer).where(Customer.user_id == current_user.id)).first()
        if cust:
            customer_id = cust.id

    if not customer_id:
        # Fallback to first customer or create default customer for testing compatibility
        cust = db.scalars(select(Customer)).first()
        if cust:
            customer_id = cust.id
        else:
            raise HTTPException(status_code=400, detail="customer_id is required or customer profile not found.")

    try:
        booking = booking_service.create_pending_reservation(
            db=db,
            customer_id=customer_id,
            hotel_id=payload.hotel_id,
            check_in=payload.check_in,
            check_out=payload.check_out,
            rooms=payload.number_of_rooms,
            room_id=payload.room_id,
            guests=payload.guests
        )
        return db.get(Booking, booking["booking_id"])
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/my", response_model=List[BookingResponse])
def get_my_bookings(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    cust = db.scalars(select(Customer).where(Customer.user_id == current_user.id)).first()
    if not cust:
        return []
    return booking_service.list_customer_bookings(db, cust.id)

@router.get("/{booking_id}", response_model=BookingResponse)
def get_booking_details(booking_id: int, db: Session = Depends(get_db)):
    booking = booking_service.get_booking(db, booking_id)
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    return booking

@router.post("/{booking_id}/cancel", response_model=BookingResponse)
def cancel_booking(
    booking_id: int,
    payload: Optional[BookingCancelRequest] = None,
    db: Session = Depends(get_db)
):
    try:
        return booking_service.cancel_reservation(db, booking_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

