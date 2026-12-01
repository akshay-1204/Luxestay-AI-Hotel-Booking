import streamlit as st
import sys
from datetime import date, timedelta
from pathlib import Path

_frontend_dir = Path(__file__).resolve().parent.parent
if str(_frontend_dir) not in sys.path:
    sys.path.insert(0, str(_frontend_dir))

from utils.session import init_session, is_logged_in, get_user
from utils.api_client import api_client
from components.navbar import render_navbar
from components.booking_summary import render_booking_summary

st.set_page_config(page_title="Reservation Booking", page_icon="📋", layout="wide")
init_session()
render_navbar()

st.title("📋 Complete Your Reservation")

hotel_id = st.session_state.get("selected_hotel_id")
if not hotel_id:
    st.warning("Please choose a hotel first.")
    if st.button("⬅️ Choose a Hotel"):
        st.switch_page("pages/1_Search_Hotels.py")
    st.stop()

selected_room = st.session_state.get("selected_room")

try:
    hotel = api_client.get_hotel(hotel_id)
except Exception as e:
    st.error(f"Error loading hotel: {e}")
    st.stop()

st.write(f"🏨 **Hotel:** {hotel.get('name')} | 📍 {hotel.get('location')}")
if selected_room:
    st.write(f"🛏️ **Room Type:** {selected_room.get('room_type')} (₹{selected_room.get('price_per_night', 0):,.2f} / night)")

st.divider()

col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("📅 Reservation Details")
    today = date.today()
    tomorrow = today + timedelta(days=1)
    
    check_in = st.date_input("Check-In Date:", value=today, min_value=today)
    check_out = st.date_input("Check-Out Date:", value=tomorrow, min_value=today + timedelta(days=1))
    
    num_rooms = st.number_input("Number of Rooms:", min_value=1, max_value=10, value=1)
    num_guests = st.number_input("Number of Guests:", min_value=1, max_value=20, value=2)

    if check_out <= check_in:
        st.error("Check-out date must be strictly after check-in date.")
        st.stop()

    room_id = selected_room["id"] if selected_room else None

    # Fetch live quote
    quote_data = None
    try:
        quote_data = api_client.get_booking_quote(
            hotel_id=hotel_id,
            check_in=str(check_in),
            check_out=str(check_out),
            rooms=num_rooms,
            room_id=room_id
        )
    except Exception as e:
        st.error(f"Could not calculate quote: {e}")

with col2:
    if quote_data:
        render_booking_summary(quote_data)
        
        st.write("")
        if not is_logged_in():
            st.warning("🔒 You must be logged in to confirm your booking and pay advance.")
            if st.button("Sign In / Register"):
                st.switch_page("app.py")
        else:
            user = get_user()
            if st.button("💳 Proceed to Razorpay Payment ➔", type="primary", use_container_width=True):
                try:
                    booking_res = api_client.create_booking(
                        hotel_id=hotel_id,
                        check_in=str(check_in),
                        check_out=str(check_out),
                        rooms=num_rooms,
                        guests=num_guests,
                        customer_id=user.get("id"),
                        room_id=room_id
                    )
                    st.session_state["pending_booking"] = booking_res
                    st.success("Pending booking created! Redirecting to Razorpay checkout...")
                    st.switch_page("pages/4_Payment.py")
                except Exception as err:
                    st.error(f"Booking failed: {err}")

