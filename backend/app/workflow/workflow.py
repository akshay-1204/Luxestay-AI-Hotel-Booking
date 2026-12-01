from datetime import date
from typing import TypedDict, Optional, Any
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import interrupt
from langchain_nvidia_ai_endpoints import ChatNVIDIA
from pydantic import BaseModel, Field
from app.config import settings
from app.database import SessionLocal
from app.services.hotel_service import (
    search_hotels, available_room_count, quote_booking,
    create_booking, cancel_booking
)

class IntentData(BaseModel):
    intent: str = Field(description="One of search, book, cancel, other")
    location: Optional[str] = None
    hotel_id: Optional[int] = None
    customer_id: Optional[int] = None
    booking_id: Optional[int] = None
    check_in: Optional[date] = None
    check_out: Optional[date] = None
    number_of_rooms: int = 1

class HotelState(TypedDict, total=False):
    query: str
    intent: str
    location: Optional[str]
    hotel_id: Optional[int]
    customer_id: Optional[int]
    booking_id: Optional[int]
    check_in: Optional[date]
    check_out: Optional[date]
    number_of_rooms: int
    results: list[dict]
    quote: dict
    approval: bool
    response: str
    error: str

_model = None
def get_model():
    global _model
    if _model is None:
        _model = ChatNVIDIA(
            model=settings.LLM_MODEL,
            api_key=settings.NVIDIA_API_KEY,
            base_url=settings.BASE_URL
        )
    return _model

def classify_node(state: HotelState):
    updates = {}
    try:
        model = get_model()
        extractor = model.with_structured_output(IntentData)
        parsed = extractor.invoke(
            "Extract the hotel booking intent and fields from this request. "
            "Use intent search, book, cancel, or other. Do not invent missing IDs or dates.\n"
            f"Request: {state['query']}"
        )
        updates = parsed.model_dump()
    except Exception:
        # Fallback keyword matching
        q = state.get("query", "").lower()
        if "cancel" in q:
            updates = {"intent": "cancel"}
        elif "book" in q or "reservation" in q:
            updates = {"intent": "book"}
        else:
            updates = {"intent": "search"}

    # Extract dates or IDs using regex from query if missing
    q_raw = state.get("query", "")
    import re
    # Check for YYYY-MM-DD dates in query
    dates = re.findall(r"\b(\d{4}-\d{2}-\d{2})\b", q_raw)
    if dates:
        if len(dates) >= 1 and not updates.get("check_in"):
            try:
                updates["check_in"] = date.fromisoformat(dates[0])
            except Exception:
                pass
        if len(dates) >= 2 and not updates.get("check_out"):
            try:
                updates["check_out"] = date.fromisoformat(dates[1])
            except Exception:
                pass

    # Check for hotel ID in query (e.g. "hotel 1" or "hotel_id: 1" or "hotel #1")
    hotel_m = re.search(r"\bhotel\s*(?:id|#)?\s*[:=]?\s*(\d+)\b", q_raw, re.IGNORECASE)
    if hotel_m and not updates.get("hotel_id"):
        updates["hotel_id"] = int(hotel_m.group(1))

    # Check for customer ID in query (e.g. "customer 1" or "customer_id: 1")
    cust_m = re.search(r"\bcustomer\s*(?:id|#)?\s*[:=]?\s*(\d+)\b", q_raw, re.IGNORECASE)
    if cust_m and not updates.get("customer_id"):
        updates["customer_id"] = int(cust_m.group(1))

    for key in ("location", "hotel_id", "customer_id", "booking_id", "check_in", "check_out", "number_of_rooms"):
        if state.get(key) is not None:
            updates[key] = state[key]
    return updates

def route_intent(state: HotelState):
    return state.get("intent", "other")

def search_node(state: HotelState):
    loc = state.get("location") or state.get("query")
    if not loc:
        return {"response": "Please provide a hotel location or name to search."}
    with SessionLocal() as db:
        hotels = search_hotels(db, loc)
        if not hotels:
            return {"results": [], "response": f"No hotels found matching '{loc}'."}
        summary = "\n".join([f"• **{h['name']}** in {h['location']} — ₹{h['price_per_night']:,.0f}/night (ID: {h['id']})" for h in hotels[:5]])
        return {"results": hotels, "response": f"Found {len(hotels)} hotel(s):\n{summary}"}

def book_prepare_node(state: HotelState):
    hotel_id = state.get("hotel_id")
    customer_id = state.get("customer_id")
    check_in = state.get("check_in")
    check_out = state.get("check_out")
    number_of_rooms = state.get("number_of_rooms", 1) or 1

    # Attempt to resolve hotel_id if missing but location or hotel name was given
    if hotel_id is None:
        lookup = state.get("location")
        if lookup:
            with SessionLocal() as db:
                found = search_hotels(db, lookup)
                if found:
                    hotel_id = found[0]["id"]
                    state["hotel_id"] = hotel_id

    missing = []
    if hotel_id is None:
        missing.append("hotel name or hotel ID")
    if check_in is None:
        missing.append("check-in date (YYYY-MM-DD)")
    if check_out is None:
        missing.append("check-out date (YYYY-MM-DD)")
    if customer_id is None:
        missing.append("customer ID")

    if missing:
        return {
            "response": (
                f"To prepare a booking quote, please provide: {', '.join(missing)}.\n\n"
                f"💡 **Example:** *'Book hotel 1 for customer 1 from 2026-11-20 to 2026-11-22'*"
            )
        }

    if check_out <= check_in:
        return {
            "error": "Check-out must be after check-in.",
            "response": "⚠️ Check-out date must be after check-in date. Please provide valid dates."
        }

    with SessionLocal() as db:
        available = available_room_count(db, hotel_id, check_in, check_out)
        if available < number_of_rooms:
            return {
                "response": f"⚠️ Insufficient availability: Only {available} room(s) available for those dates at hotel #{hotel_id}."
            }
        quote = quote_booking(db, hotel_id, check_in, check_out, number_of_rooms)

    return {
        "hotel_id": hotel_id,
        "customer_id": customer_id,
        "check_in": check_in,
        "check_out": check_out,
        "number_of_rooms": number_of_rooms,
        "quote": quote,
        "response": (
            f"📋 **Booking Quote Prepared!**\n\n"
            f"- **Hotel:** {quote.get('hotel_name')}\n"
            f"- **Dates:** {check_in} to {check_out} ({quote.get('nights')} night(s))\n"
            f"- **Rooms:** {number_of_rooms}\n"
            f"- **Total Amount:** ₹{quote.get('total_amount', 0):,.2f}\n"
            f"- **20% Advance Required:** ₹{quote.get('advance_amount', 0):,.2f}\n\n"
            f"Please review the details below and approve or decline to proceed."
        )
    }

def route_booking(state: HotelState):
    if state.get("quote"):
        return "approval"
    return "end"

def approval_node(state: HotelState):
    quote = state.get("quote") or {}
    decision = interrupt({
        "type": "booking_approval",
        "message": f"Approve booking for {quote.get('hotel_name', 'Hotel')}?",
        "booking": {
            **quote,
            "customer_id": state.get("customer_id"),
            "check_in": str(state.get("check_in", "")),
            "check_out": str(state.get("check_out", "")),
            "number_of_rooms": state.get("number_of_rooms", 1)
        }
    })
    return {"approval": bool(decision.get("approved", False))}

def create_node(state: HotelState):
    if not state.get("approval"):
        return {"response": "Booking was cancelled or declined."}
    with SessionLocal() as db:
        try:
            booking = create_booking(
                db,
                customer_id=state["customer_id"],
                hotel_id=state["hotel_id"],
                check_in=state["check_in"],
                check_out=state["check_out"],
                rooms=state.get("number_of_rooms", 1)
            )
            return {
                "results": [booking],
                "response": (
                    f"🎉 **Booking Confirmed!**\n\n"
                    f"- **Booking ID:** `#{booking['booking_id']}`\n"
                    f"- **Hotel ID:** {booking['hotel_id']}\n"
                    f"- **Total Amount:** ₹{booking.get('total_amount', 0):,.2f}\n"
                    f"- **20% Advance Due:** ₹{booking.get('advance_amount', 0):,.2f}\n"
                    f"- **Status:** {booking.get('status')}\n\n"
                    f"You can view and pay for this reservation in **My Bookings**."
                )
            }
        except Exception as e:
            return {"error": str(e), "response": f"Failed to confirm booking: {e}"}

def cancel_node(state: HotelState):
    booking_id = state.get("booking_id")
    if not booking_id:
        return {"response": "Please provide a valid booking_id to cancel (e.g. 'Cancel booking 1')."}
    with SessionLocal() as db:
        try:
            cancel_booking(db, booking_id)
            return {"response": f"Booking #{booking_id} has been cancelled successfully."}
        except ValueError as exc:
            return {"error": str(exc), "response": str(exc)}

def other_node(state: HotelState):
    return {"response": "I can help you search hotels, calculate quotes, coordinate reservations, or cancel bookings. What would you like to do?"}

builder = StateGraph(HotelState)
builder.add_node("classify", classify_node)
builder.add_node("search", search_node)
builder.add_node("book_prepare", book_prepare_node)
builder.add_node("approval", approval_node)
builder.add_node("create", create_node)
builder.add_node("cancel", cancel_node)
builder.add_node("other", other_node)

builder.add_edge(START, "classify")
builder.add_conditional_edges("classify", route_intent, {
    "search": "search",
    "book": "book_prepare",
    "cancel": "cancel",
    "other": "other"
})
builder.add_conditional_edges("book_prepare", route_booking, {
    "approval": "approval",
    "end": END
})
builder.add_edge("approval", "create")
builder.add_edge("search", END)
builder.add_edge("create", END)
builder.add_edge("cancel", END)
builder.add_edge("other", END)

checkpointer = InMemorySaver()
graph = builder.compile(checkpointer=checkpointer)
