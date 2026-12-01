import streamlit as st
import sys
from pathlib import Path

_frontend_dir = Path(__file__).resolve().parent.parent
if str(_frontend_dir) not in sys.path:
    sys.path.insert(0, str(_frontend_dir))

from utils.session import init_session, is_logged_in, get_user
from utils.api_client import api_client
from components.navbar import render_navbar

st.set_page_config(page_title="Customer Dashboard", page_icon="👤", layout="wide")
init_session()
render_navbar()

if not is_logged_in():
    st.warning("Please sign in to view your customer dashboard.")
    if st.button("Sign In"):
        st.switch_page("app.py")
    st.stop()

user = get_user()

st.title(f"👤 Welcome, {user.get('email')}")
st.write(f"Account Role: **{user.get('role')}**")

st.divider()

# Summary Metrics
try:
    bookings = api_client.list_my_bookings()
    confirmed_bks = [b for b in bookings if b.get("status") == "CONFIRMED"]
    pending_bks = [b for b in bookings if b.get("status") == "PENDING_PAYMENT"]
    total_spent = sum(float(b.get("advance_amount", 0)) for b in confirmed_bks)

    m1, m2, m3, m4 = st.columns(4)
    with m1:
        st.metric("Total Bookings", len(bookings))
    with m2:
        st.metric("Confirmed Bookings", len(confirmed_bks))
    with m3:
        st.metric("Pending Payments", len(pending_bks))
    with m4:
        st.metric("Total Advance Paid", f"₹{total_spent:,.2f}")

    st.write("")
    st.subheader("Upcoming / Recent Bookings")
    if bookings:
        for b in bookings[:3]:
            st.info(
                f"Booking #{b.get('id')} - Hotel #{b.get('hotel_id')} | "
                f"Dates: {b.get('check_in')} to {b.get('check_out')} | "
                f"Status: {b.get('status')} | Total: ₹{b.get('total_amount', 0):,.2f}"
            )
        if st.button("View All Bookings ➔"):
            st.switch_page("pages/5_My_Bookings.py")
    else:
        st.write("No bookings found yet.")
        if st.button("Search & Book Hotels"):
            st.switch_page("pages/1_Search_Hotels.py")

except Exception as e:
    st.error(f"Error fetching dashboard data: {e}")

