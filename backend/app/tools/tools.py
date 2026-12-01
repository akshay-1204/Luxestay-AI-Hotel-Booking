from datetime import date, datetime
from typing import Optional
from langchain.tools import tool
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.services.hotel_service import (
    search_hotels as _search, available_room_count, quote_booking
)

def _parse_date(date_str: str) -> date:
    """Helper to parse dates in YYYY-MM-DD format, with fallback for common formats."""
    date_str = str(date_str).strip()
    try:
        return date.fromisoformat(date_str)
    except Exception:
        pass

    # Try common explicit date formats
    for fmt in ("%Y-%m-%d", "%d-%m-%Y", "%d/%m/%Y", "%Y/%m/%d", "%B %d, %Y", "%d %B %Y", "%b %d, %Y", "%d %b %Y"):
        try:
            return datetime.strptime(date_str, fmt).date()
        except Exception:
            continue

    # Try appending current year if year is omitted (e.g., '20 November', 'November 20', '11-20')
    current_year = datetime.now().year
    for fmt in ("%B %d", "%b %d", "%d %B", "%d %b", "%m-%d", "%m/%d", "%d-%m", "%d/%m"):
        try:
            parsed = datetime.strptime(f"{date_str} {current_year}", f"{fmt} %Y")
            return parsed.date()
        except Exception:
            continue

    raise ValueError(f"Could not parse date '{date_str}'. Please use YYYY-MM-DD format.")

@tool
def search_hotels(query: str) -> list[dict]:
    """Search active hotels by city, location, or hotel name (e.g. 'Hyderabad', 'Bengaluru', 'Tech Park')."""
    with SessionLocal() as db:
        return _search(db, query)

@tool
def check_availability(hotel_id: int, check_in: str, check_out: str) -> dict:
    """Check the number of rooms available for a hotel and date range (dates formatted as YYYY-MM-DD)."""
    with SessionLocal() as db:
        try:
            d_in = _parse_date(check_in)
            d_out = _parse_date(check_out)
            count = available_room_count(db, hotel_id, d_in, d_out)
            return {
                "hotel_id": hotel_id,
                "check_in": str(d_in),
                "check_out": str(d_out),
                "available_rooms": count
            }
        except Exception as e:
            return {"error": str(e)}

@tool
def get_hotel_price(hotel_id: int) -> dict:
    """Retrieve the current per-night price for a hotel by its ID."""
    from app.models.hotel import Hotel
    with SessionLocal() as db:
        hotel = db.get(Hotel, hotel_id)
        if not hotel:
            return {"error": "Hotel not found"}
        return {
            "hotel_id": hotel.id,
            "hotel_name": hotel.name,
            "location": hotel.location,
            "price_per_night": float(hotel.price_per_night)
        }

@tool
def calculate_booking_cost(hotel_id: int, check_in: str, check_out: str, number_of_rooms: int = 1) -> dict:
    """Calculate a booking quote and 20% advance breakdown. Dates must be YYYY-MM-DD."""
    with SessionLocal() as db:
        try:
            d_in = _parse_date(check_in)
            d_out = _parse_date(check_out)
            return quote_booking(db, hotel_id, d_in, d_out, number_of_rooms)
        except Exception as e:
            return {"error": str(e)}
