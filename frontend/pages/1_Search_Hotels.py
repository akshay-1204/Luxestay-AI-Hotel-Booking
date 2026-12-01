import streamlit as st
import sys
from pathlib import Path

# Ensure frontend root is on sys.path
_frontend_dir = Path(__file__).resolve().parent.parent
if str(_frontend_dir) not in sys.path:
    sys.path.insert(0, str(_frontend_dir))

from utils.session import init_session
from utils.api_client import api_client
from utils.theme import inject_custom_css
from components.navbar import render_navbar
from components.hotel_card import render_hotel_card

st.set_page_config(page_title="Search Hotels | LuxeStay AI", page_icon="🔍", layout="wide")
init_session()
render_navbar()

st.markdown(
    """
    <div style="margin-bottom: 24px;">
        <h2 style="font-weight: 800; color: #0F172A; margin-bottom: 4px;">🔍 Search & Discover Luxury Stays</h2>
        <p style="color: #64748B; font-size: 1rem;">Filter by location, price, and luxury amenities with real-time room availability.</p>
    </div>
    """,
    unsafe_allow_html=True
)

# Search Filters Card
with st.container():
    st.markdown(
        """
        <div style="background: #F8FAFC; border: 1px solid #E2E8F0; border-radius: 14px; padding: 20px; margin-bottom: 24px;">
        """,
        unsafe_allow_html=True
    )
    col1, col2, col3 = st.columns([3, 2, 1])
    with col1:
        location_input = st.text_input("📍 Destination / City:", placeholder="e.g. Hyderabad, Bengaluru, Goa")
    with col2:
        max_price = st.slider("💰 Max Price per Night (₹):", min_value=1000, max_value=30000, value=15000, step=500)
    with col3:
        st.write("")
        st.write("")
        search_btn = st.button("Apply Filter", type="primary", use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

loc_filter = location_input.strip() if location_input else None

try:
    hotels = api_client.list_hotels(location=loc_filter)
    filtered_hotels = [h for h in hotels if float(h.get("price_per_night", 0)) <= max_price]

    st.markdown(f"#### 🏨 Showing **{len(filtered_hotels)}** Matching Properties")
    if filtered_hotels:
        for i in range(0, len(filtered_hotels), 2):
            cols = st.columns(2)
            for j in range(2):
                if i + j < len(filtered_hotels):
                    hotel = filtered_hotels[i + j]
                    with cols[j]:
                        def on_select(hotel_id=hotel["id"]):
                            st.session_state["selected_hotel_id"] = hotel_id
                            st.switch_page("pages/2_Hotel_Details.py")
                        render_hotel_card(hotel, on_select=on_select)
    else:
        st.info("No hotels matched your search criteria. Try a different location or adjusting the price slider.")
except Exception as e:
    st.error(f"Error fetching hotels from backend: {e}")
