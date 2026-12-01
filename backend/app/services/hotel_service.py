from datetime import date
from decimal import Decimal
from typing import Optional, List, Dict, Any
from sqlalchemy import select, func, and_, or_
from sqlalchemy.orm import Session
from app.config import settings
from app.models.hotel import Hotel
from app.models.room import Room
from app.models.booking import Booking
from app.models.customer import Customer

def validate_dates(check_in: date, check_out: date):
    if check_out <= check_in:
        raise ValueError("Check-out date must be after check-in date.")

def search_hotels(db: Session, query: str):
    hotels = db.scalars(
        select(Hotel).where(
            Hotel.is_active.is_(True),
            Hotel.is_approved.is_(True),
            or_(
                Hotel.location.ilike(f"%{query}%"),
                Hotel.name.ilike(f"%{query}%")
            )
        ).order_by(Hotel.price_per_night)
    ).all()
    return [
        {
            "id": h.id,
            "name": h.name,
            "location": h.location,
            "description": h.description,
            "price_per_night": float(h.price_per_night),
            "total_rooms": h.total_rooms
        } for h in hotels
    ]

def available_room_count(db: Session, hotel_id: int, check_in: date, check_out: date, room_id: Optional[int] = None):
    validate_dates(check_in, check_out)
    hotel = db.get(Hotel, hotel_id)
    if not hotel or not hotel.is_active:
        raise ValueError("Hotel not found or inactive.")

    if room_id:
        room = db.get(Room, room_id)
        if not room or not room.is_active or room.hotel_id != hotel_id:
            raise ValueError("Room not found or inactive.")
        total = room.total_rooms
        occupied = db.scalar(
            select(func.coalesce(func.sum(Booking.number_of_rooms), 0)).where(
                Booking.hotel_id == hotel_id,
                Booking.room_id == room_id,
                Booking.status.in_(["CONFIRMED", "PENDING_PAYMENT"]),
                Booking.check_in < check_out,
                Booking.check_out > check_in
            )
        )
        return max(0, total - int(occupied or 0))

    # Fallback to hotel-level capacity if no specific room is chosen
    total = hotel.total_rooms
    occupied = db.scalar(
        select(func.coalesce(func.sum(Booking.number_of_rooms), 0)).where(
            Booking.hotel_id == hotel_id,
            Booking.status.in_(["CONFIRMED", "PENDING_PAYMENT"]),
            Booking.check_in < check_out,
            Booking.check_out > check_in
        )
    )
    return max(0, total - int(occupied or 0))

def quote_booking(db: Session, hotel_id: int, check_in: date, check_out: date, rooms: int = 1, room_id: Optional[int] = None):
    validate_dates(check_in, check_out)
    if rooms < 1:
        raise ValueError("At least one room is required.")
    hotel = db.get(Hotel, hotel_id)
    if not hotel or not hotel.is_active:
        raise ValueError("Hotel not found or inactive.")

    price = hotel.price_per_night
    if room_id:
        room = db.get(Room, room_id)
        if room and room.price_per_night:
            price = room.price_per_night

    nights = (check_out - check_in).days
    total = Decimal(str(price)) * nights * rooms
    advance_pct = settings.ADVANCE_PERCENT
    advance = (total * Decimal(str(advance_pct))) / Decimal("100")
    remaining = total - advance

    return {
        "hotel_id": hotel.id,
        "hotel_name": hotel.name,
        "room_id": room_id,
        "nights": nights,
        "number_of_rooms": rooms,
        "price_per_night": float(price),
        "total_amount": float(total),
        "advance_percentage": advance_pct,
        "advance_amount": float(advance),
        "remaining_amount": float(remaining)
    }

def create_booking(db: Session, customer_id: int, hotel_id: int,
                   check_in: date, check_out: date, rooms: int = 1,
                   room_id: Optional[int] = None, guests: int = 1,
                   status: str = "CONFIRMED"):
    validate_dates(check_in, check_out)
    hotel = db.get(Hotel, hotel_id)
    if not hotel:
        raise ValueError("Hotel not found.")
    customer = db.get(Customer, customer_id)
    if not customer:
        raise ValueError("Customer not found.")

    try:
        available = available_room_count(db, hotel_id, check_in, check_out, room_id=room_id)
        if available < rooms:
            raise ValueError(f"Only {available} room(s) are available.")

        quote = quote_booking(db, hotel_id, check_in, check_out, rooms=rooms, room_id=room_id)
        booking = Booking(
            customer_id=customer_id,
            hotel_id=hotel_id,
            room_id=room_id,
            check_in=check_in,
            check_out=check_out,
            number_of_rooms=rooms,
            guests=guests,
            total_nights=quote["nights"],
            price_per_night=quote["price_per_night"],
            total_amount=quote["total_amount"],
            advance_amount=quote["advance_amount"],
            remaining_amount=quote["remaining_amount"],
            status=status
        )
        db.add(booking)
        db.flush()
        db.commit()
        db.refresh(booking)
        return {
            "booking_id": booking.id,
            "status": booking.status,
            **quote,
            "check_in": str(check_in),
            "check_out": str(check_out)
        }
    except Exception:
        db.rollback()
        raise

def cancel_booking(db: Session, booking_id: int):
    booking = db.get(Booking, booking_id)
    if not booking:
        raise ValueError("Booking not found.")
    if booking.status == "CANCELLED":
        raise ValueError("Booking is already cancelled.")
    booking.status = "CANCELLED"
    db.commit()
    return booking
