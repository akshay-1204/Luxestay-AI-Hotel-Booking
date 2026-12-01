import streamlit as st
import sys
from pathlib import Path

_frontend_dir = Path(__file__).resolve().parent.parent
if str(_frontend_dir) not in sys.path:
    sys.path.insert(0, str(_frontend_dir))

from utils.session import init_session
from utils.api_client import api_client
from utils.images import get_hotel_image, get_room_image
from utils.theme import inject_custom_css
from components.navbar import render_navbar

st.set_page_config(page_title="Hotel Details | LuxeStay AI", page_icon="🏨", layout="wide")
init_session()
render_navbar()

hotel_id = st.session_state.get("selected_hotel_id")

if not hotel_id:
    st.warning("No hotel selected. Please select a hotel from the search page.")
    if st.button("⬅️ Browse Hotels"):
        st.switch_page("pages/1_Search_Hotels.py")
    st.stop()

try:
    hotel = api_client.get_hotel(hotel_id)
except Exception as e:
    st.error(f"Error fetching hotel details: {e}")
    st.stop()

hotel_name = hotel.get('name', 'Hotel')
hotel_loc = hotel.get('location', '')
image_url = get_hotel_image(hotel_name, hotel_loc)

# Hero Hotel Banner
st.markdown(
    f"""
    <div style="position: relative; border-radius: 16px; overflow: hidden; margin-bottom: 28px; box-shadow: 0 10px 25px -5px rgba(0,0,0,0.15);">
        <img src="{image_url}" alt="{hotel_name}" style="width: 100%; height: 380px; object-fit: cover; filter: brightness(0.75);" />
        <div style="position: absolute; bottom: 30px; left: 32px; color: #ffffff;">
            <span style="background: rgba(37, 99, 235, 0.9); padding: 4px 12px; border-radius: 20px; font-size: 0.8rem; font-weight: 700; text-transform: uppercase;">
                📍 {hotel_loc} &bull; Verified 5-Star Experience
            </span>
            <h1 style="font-size: 2.5rem; font-weight: 800; margin: 10px 0 6px 0; color: #ffffff;">{hotel_name}</h1>
            <p style="font-size: 1.05rem; color: #E2E8F0; margin: 0;">📍 {hotel.get('address', hotel_loc)}</p>
        </div>
        <div style="position: absolute; top: 24px; right: 28px; background: rgba(255, 255, 255, 0.95); padding: 8px 16px; border-radius: 24px; font-weight: 800; color: #B45309;">
            ⭐ 4.9 / 5.0 (Exceptional)
        </div>
    </div>
    """,
    unsafe_allow_html=True
)

# Overview & Amenities
col_info, col_sidebar = st.columns([2, 1])

with col_info:
    st.markdown("### 📖 About the Property")
    st.markdown(
        f"""
        <div style="background: #ffffff; border: 1px solid #E2E8F0; border-radius: 12px; padding: 20px; margin-bottom: 24px; line-height: 1.6; color: #334155;">
            {hotel.get('description', 'Experience luxurious living with modern design, exceptional culinary choices, and personalized 24/7 guest service.')}
        </div>
        """,
        unsafe_allow_html=True
    )
    
    st.markdown("### ✨ Hotel Amenities")
    c_a1, c_a2, c_a3 = st.columns(3)
    with c_a1:
        st.markdown("🏊 **Infinity Pool & Spa**")
        st.markdown("📶 **High-Speed WiFi**")
    with c_a2:
        st.markdown("🍽️ **Multi-Cuisine Dining**")
        st.markdown("🚗 **Valet Parking**")
    with c_a3:
        st.markdown("🏋️ **Fitness Center**")
        st.markdown("❄️ **Climate Controlled**")

with col_sidebar:
    st.markdown(
        f"""
        <div style="background: #F8FAFC; border: 1px solid #E2E8F0; border-radius: 14px; padding: 22px;">
            <h4 style="margin: 0 0 12px 0; color: #0F172A;">💰 Best Available Rate</h4>
            <div style="font-size: 1.8rem; font-weight: 800; color: #059669; margin-bottom: 4px;">
                ₹{hotel.get('price_per_night', 0):,.2f} <span style="font-size: 0.85rem; color: #64748B; font-weight: 500;">/ night</span>
            </div>
            <div style="background: #ECFDF5; border: 1px solid #A7F3D0; color: #065F46; border-radius: 8px; padding: 8px 12px; font-size: 0.85rem; font-weight: 600; margin-bottom: 16px;">
                💳 Pay only 20% advance now via Razorpay!
            </div>
            <div style="font-size: 0.85rem; color: #64748B; line-height: 1.8;">
                • <b>Total Rooms:</b> {hotel.get('total_rooms', 20)}<br>
                • <b>Contact:</b> {hotel.get('contact_number', '+91 90000 00000')}<br>
                • <b>Email:</b> {hotel.get('email', 'support@hotel.com')}<br>
                • <b>Check-in:</b> 2:00 PM | <b>Check-out:</b> 11:00 AM
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

st.divider()

# Room Categories Section
st.markdown("### 🛏️ Available Room Categories & Suites")

try:
    rooms = api_client.list_rooms(hotel_id)
    if rooms:
        for r in rooms:
            room_type = r.get('room_type', 'Deluxe Room')
            room_img = get_room_image(room_type)
            
            with st.container():
                st.markdown(
                    f"""
                    <div style="background: #ffffff; border: 1px solid #E2E8F0; border-radius: 14px; overflow: hidden; margin-bottom: 20px; box-shadow: 0 2px 4px rgba(0,0,0,0.04);">
                        <div style="display: flex; flex-direction: row; flex-wrap: wrap;">
                            <img src="{room_img}" alt="{room_type}" style="width: 260px; height: 180px; object-fit: cover; display: block;" />
                            <div style="padding: 18px 24px; flex: 1;">
                                <div style="display: flex; justify-content: space-between; align-items: flex-start;">
                                    <div>
                                        <h4 style="margin: 0 0 6px 0; color: #0F172A; font-size: 1.25rem; font-weight: 700;">{room_type}</h4>
                                        <p style="margin: 0 0 10px 0; font-size: 0.88rem; color: #64748B;">{r.get('description', 'Comfortable luxury room with plush bedding, designer bathroom, and city views.')}</p>
                                    </div>
                                    <div style="text-align: right;">
                                        <div style="font-size: 1.45rem; font-weight: 800; color: #059669;">₹{r.get('price_per_night', 0):,.2f}</div>
                                        <div style="font-size: 0.78rem; color: #64748B;">per night</div>
                                    </div>
                                </div>
                                <div style="display: flex; gap: 12px; margin-top: 8px; font-size: 0.85rem; color: #475569;">
                                    <span>👥 <b>Max Capacity:</b> {r.get('max_occupancy', 2)} Guests</span>
                                    <span>🛏️ <b>Inventory:</b> {r.get('total_rooms', 5)} Rooms</span>
                                    <span>✓ Free Cancellation Available</span>
                                </div>
                            </div>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )
                col_sp, col_b = st.columns([4, 1])
                with col_b:
                    if st.button(f"Reserve {room_type} ➔", key=f"book_room_{r.get('id')}", type="primary", use_container_width=True):
                        st.session_state["selected_room"] = r
                        st.switch_page("pages/3_Booking.py")
    else:
        st.info("Standard luxury suite available at this property.")
        c_l, c_r = st.columns([4, 1])
        with c_r:
            if st.button("Book Standard Suite ➔", key="book_standard_btn", type="primary", use_container_width=True):
                st.session_state["selected_room"] = None
                st.switch_page("pages/3_Booking.py")
except Exception as e:
    st.error(f"Error loading room inventory: {e}")

st.write("")
if st.button("⬅️ Back to Hotel Search"):
    st.switch_page("pages/1_Search_Hotels.py")
