import uuid
import streamlit as st
import sys
from pathlib import Path

_frontend_dir = Path(__file__).resolve().parent.parent
if str(_frontend_dir) not in sys.path:
    sys.path.insert(0, str(_frontend_dir))

from utils.session import init_session
from utils.api_client import api_client
from components.navbar import render_navbar

st.set_page_config(page_title="Advance Payment", page_icon="💳", layout="wide")
init_session()
render_navbar()

st.title("💳 Razorpay Advance Payment (20%)")

booking = st.session_state.get("pending_booking")
if not booking:
    st.warning("No active booking found waiting for payment.")
    if st.button("⬅️ View My Bookings"):
        st.switch_page("pages/5_My_Bookings.py")
    st.stop()

# Create or fetch Razorpay order
order = st.session_state.get("razorpay_order")
if not order:
    try:
        order = api_client.create_razorpay_order(booking["id"])
        st.session_state["razorpay_order"] = order
    except Exception as e:
        st.error(f"Could not generate Razorpay order: {e}")
        st.stop()

col1, col2 = st.columns([3, 2])

with col1:
    st.markdown(
        f"""
        <div style="border: 1px solid #CBD5E1; border-radius: 8px; padding: 20px; background-color: #FFFFFF;">
            <h3 style="margin-top: 0; color: #1E3A8A;">Booking Reference #{booking.get('id')}</h3>
            <p><b>Check-In:</b> {booking.get('check_in')} | <b>Check-Out:</b> {booking.get('check_out')}</p>
            <p><b>Rooms:</b> {booking.get('number_of_rooms')} | <b>Guests:</b> {booking.get('guests', 1)}</p>
            <hr style="border: 0; border-top: 1px solid #E2E8F0;">
            <p style="font-size: 1.1em;"><b>Total Amount:</b> ₹{booking.get('total_amount', 0):,.2f}</p>
            <h2 style="color: #047857; margin: 10px 0;">Advance Amount Due: ₹{order.get('amount', 0):,.2f}</h2>
            <p style="color: #64748B; font-size: 0.9em;">
                (Remaining balance of ₹{booking.get('remaining_amount', 0):,.2f} will be collected at hotel check-in.)
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

with col2:
    st.markdown(
        f"""
        <div style="background-color: #F0FDF4; border: 1px solid #86EFAC; border-radius: 8px; padding: 18px;">
            <h4 style="margin-top: 0; color: #166534;">🔒 Razorpay Secure Checkout</h4>
            <p style="font-size: 0.9em; color: #166534;">
                Razorpay Order ID: <code>{order.get('order_id')}</code><br>
                Currency: <b>{order.get('currency', 'INR')}</b>
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )
    
    st.write("")
    # Razorpay standard payment verification
    payment_method = st.selectbox("Select Payment Method:", ["UPI / QR Code", "Credit / Debit Card", "Net Banking", "Wallets"])
    
    if st.button("Pay ₹{:,.2f} via Razorpay".format(order.get('amount', 0)), type="primary", use_container_width=True):
        simulated_payment_id = f"pay_{uuid.uuid4().hex[:12]}"
        simulated_signature = f"simulated_sig_{uuid.uuid4().hex[:16]}"
        
        with st.spinner("Verifying Razorpay payment signature on backend..."):
            try:
                verify_res = api_client.verify_payment(
                    booking_id=booking["id"],
                    order_id=order["order_id"],
                    payment_id=simulated_payment_id,
                    signature=simulated_signature
                )
                
                st.session_state["pending_booking"] = None
                st.session_state["razorpay_order"] = None
                
                st.balloons()
                st.success("🎉 Payment verified and booking confirmed!")
                
                st.markdown(
                    f"""
                    <div style="border: 2px solid #059669; border-radius: 8px; padding: 16px; margin-top: 12px; background-color: #ECFDF5;">
                        <h4 style="color: #065F46; margin-top: 0;">✅ Booking Voucher Confirmed</h4>
                        <p><b>Booking ID:</b> #{booking.get('id')}<br>
                        <b>Status:</b> CONFIRMED<br>
                        <b>Payment ID:</b> {simulated_payment_id}<br>
                        <b>Advance Paid:</b> ₹{order.get('amount'):,.2f}</p>
                    </div>
                    """,
                    unsafe_allow_html=True
                )
                
                if st.button("View in My Bookings ➔"):
                    st.switch_page("pages/5_My_Bookings.py")
            except Exception as err:
                st.error(f"Payment verification failed: {err}")

