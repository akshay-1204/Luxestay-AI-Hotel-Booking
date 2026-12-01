import streamlit as st
import sys
from pathlib import Path

_frontend_dir = Path(__file__).resolve().parent.parent
if str(_frontend_dir) not in sys.path:
    sys.path.insert(0, str(_frontend_dir))

from utils.session import init_session, is_logged_in
from utils.api_client import api_client
from components.navbar import render_navbar

st.set_page_config(page_title="My Bookings", page_icon="📜", layout="wide")
init_session()
render_navbar()

st.title("📜 My Bookings & Reservations")

if not is_logged_in():
    st.warning("Please sign in to view your reservation history.")
    if st.button("Sign In"):
        st.switch_page("app.py")
    st.stop()

try:
    bookings = api_client.list_my_bookings()
    if not bookings:
        st.info("You don't have any reservations yet. Search hotels and book your stay!")
        if st.button("Find Hotels"):
            st.switch_page("pages/1_Search_Hotels.py")
    else:
        st.write(f"You have **{len(bookings)}** booking(s):")
        for bk in bookings:
            status = bk.get("status", "CONFIRMED")
            status_color = "#047857" if status == "CONFIRMED" else ("#B45309" if status == "PENDING_PAYMENT" else "#B91C1C")
            
            with st.container():
                st.markdown(
                    f"""
                    <div style="border: 1px solid #E2E8F0; border-radius: 8px; padding: 16px; margin-bottom: 12px; background-color: #FFFFFF;">
                        <div style="display: flex; justify-content: space-between; align-items: center;">
                            <h4 style="margin: 0; color: #1E293B;">Booking #{bk.get('id')} - Hotel #{bk.get('hotel_id')}</h4>
                            <span style="background-color: {status_color}20; color: {status_color}; font-weight: bold; padding: 4px 10px; border-radius: 12px; font-size: 0.85em;">
                                {status}
                            </span>
                        </div>
                        <p style="margin: 8px 0; color: #475569;">
                            📅 <b>Dates:</b> {bk.get('check_in')} to {bk.get('check_out')} ({bk.get('total_nights', 1)} nights) | 
                            🛏️ <b>Rooms:</b> {bk.get('number_of_rooms', 1)} | 👥 <b>Guests:</b> {bk.get('guests', 1)}
                        </p>
                        <div style="display: flex; gap: 24px; margin-top: 8px; font-size: 0.95em;">
                            <span><b>Total Amount:</b> ₹{bk.get('total_amount', 0):,.2f}</span>
                            <span style="color: #047857;"><b>Advance Paid (20%):</b> ₹{bk.get('advance_amount', 0):,.2f}</span>
                            <span style="color: #64748B;"><b>Remaining Due (80%):</b> ₹{bk.get('remaining_amount', 0):,.2f}</span>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )
                
                col1, col2 = st.columns([4, 1])
                with col2:
                    if status == "CONFIRMED":
                        if st.button("Cancel Booking", key=f"cancel_btn_{bk.get('id')}", type="secondary"):
                            try:
                                api_client.cancel_booking(bk.get("id"), reason="User requested cancellation")
                                st.success(f"Booking #{bk.get('id')} has been cancelled.")
                                st.rerun()
                            except Exception as e:
                                st.error(f"Cancellation error: {e}")
                    elif status == "PENDING_PAYMENT":
                        if st.button("Pay Advance ➔", key=f"pay_pending_{bk.get('id')}"):
                            st.session_state["pending_booking"] = bk
                            st.switch_page("pages/4_Payment.py")
except Exception as err:
    st.error(f"Error loading bookings: {err}")

