from datetime import date
from typing import Optional, List
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models.booking import Booking
from app.models.customer import Customer
from app.services.hotel_service import (
    available_room_count, quote_booking, create_booking, cancel_booking
)

class BookingService:
    @staticmethod
    def get_booking(db: Session, booking_id: int) -> Optional[Booking]:
        return db.get(Booking, booking_id)

    @staticmethod
    def list_customer_bookings(db: Session, customer_id: int) -> List[Booking]:
        return db.scalars(
            select(Booking).where(Booking.customer_id == customer_id).order_by(Booking.created_at.desc())
        ).all()

    @staticmethod
    def list_hotel_bookings(db: Session, hotel_id: int) -> List[Booking]:
        return db.scalars(
            select(Booking).where(Booking.hotel_id == hotel_id).order_by(Booking.created_at.desc())
        ).all()

    @staticmethod
    def get_quote(db: Session, hotel_id: int, check_in: date, check_out: date, rooms: int, room_id: Optional[int] = None):
        return quote_booking(db, hotel_id, check_in, check_out, rooms=rooms, room_id=room_id)

    @staticmethod
    def create_pending_reservation(
        db: Session, customer_id: int, hotel_id: int,
        check_in: date, check_out: date, rooms: int = 1,
        room_id: Optional[int] = None, guests: int = 1
    ):
        return create_booking(
            db=db,
            customer_id=customer_id,
            hotel_id=hotel_id,
            check_in=check_in,
            check_out=check_out,
            rooms=rooms,
            room_id=room_id,
            guests=guests,
            status="PENDING_PAYMENT"
        )

    @staticmethod
    def cancel_reservation(db: Session, booking_id: int):
        return cancel_booking(db, booking_id)

booking_service = BookingService()

