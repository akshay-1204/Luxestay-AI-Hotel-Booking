from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.db import get_db
from app.models.user import User
from app.models.hotel import Hotel
from app.models.owner import HotelOwner
from app.models.booking import Booking
from app.models.payment import Payment
from app.schemas.auth import UserResponse
from app.schemas.hotel import HotelResponse
from app.schemas.booking import BookingResponse
from app.schemas.payment import PaymentResponse
from app.security.deps import require_role

router = APIRouter(
    prefix="/admin", 
    tags=["Admin"], 
    dependencies=[Depends(require_role(["ADMIN"]))]
    )

@router.get("/users", response_model=List[UserResponse])
def get_all_users(db: Session = Depends(get_db)):
    return db.scalars(select(User).order_by(User.id)).all()

@router.get("/hotels/pending", response_model=List[HotelResponse])
def get_pending_hotels(db: Session = Depends(get_db)):
    return db.scalars(select(Hotel).where(Hotel.is_approved.is_(False))).all()

@router.post("/hotels/{hotel_id}/approve", response_model=HotelResponse)
def approve_hotel(hotel_id: int, db: Session = Depends(get_db)):
    hotel = db.get(Hotel, hotel_id)
    if not hotel:
        raise HTTPException(status_code=404, detail="Hotel not found")
    hotel.is_approved = True
    db.commit()
    db.refresh(hotel)
    return hotel

@router.post("/hotels/{hotel_id}/reject", response_model=HotelResponse)
def reject_hotel(hotel_id: int, db: Session = Depends(get_db)):
    hotel = db.get(Hotel, hotel_id)
    if not hotel:
        raise HTTPException(status_code=404, detail="Hotel not found")
    hotel.is_approved = False
    hotel.is_active = False
    db.commit()
    db.refresh(hotel)
    return hotel

@router.get("/bookings", response_model=List[BookingResponse])
def get_all_bookings(db: Session = Depends(get_db)):
    return db.scalars(select(Booking).order_by(Booking.created_at.desc())).all()

@router.get("/payments", response_model=List[PaymentResponse])
def get_all_payments(db: Session = Depends(get_db)):
    return db.scalars(select(Payment).order_by(Payment.created_at.desc())).all()
