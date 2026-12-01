import streamlit as st
from typing import Dict, Any, Callable
from utils.images import get_hotel_image

def render_hotel_card(hotel: Dict[str, Any], on_select: Callable[[int], None] = None):
    """Renders a modern, visually stunning hotel card with high-res photo, badges, and pricing."""
    image_url = get_hotel_image(hotel.get("name", ""), hotel.get("location", ""))
    hotel_id = hotel.get("id")
    
    with st.container():
        st.markdown(
            f"""
            <div style="background: #ffffff; border: 1px solid #E2E8F0; border-radius: 16px; overflow: hidden; margin-bottom: 24px; box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.06); transition: transform 0.2s ease;">
                <div style="position: relative;">
                    <img src="{image_url}" alt="{hotel.get('name')}" style="width: 100%; height: 230px; object-fit: cover; display: block;" />
                    <div style="position: absolute; top: 14px; left: 14px; display: flex; gap: 8px;">
                        <span style="background: rgba(15, 23, 42, 0.85); backdrop-filter: blur(4px); color: #ffffff; font-size: 0.78rem; font-weight: 700; padding: 4px 10px; border-radius: 20px;">
                            📍 {hotel.get('location')}
                        </span>
                        <span style="background: rgba(4, 120, 87, 0.90); backdrop-filter: blur(4px); color: #ffffff; font-size: 0.78rem; font-weight: 700; padding: 4px 10px; border-radius: 20px;">
                            ✓ Verified Property
                        </span>
                    </div>
                    <div style="position: absolute; top: 14px; right: 14px;">
                        <span style="background: rgba(255, 255, 255, 0.95); backdrop-filter: blur(4px); color: #B45309; font-size: 0.8rem; font-weight: 800; padding: 4px 10px; border-radius: 20px; box-shadow: 0 2px 4px rgba(0,0,0,0.1);">
                            ⭐ 4.8 / 5.0
                        </span>
                    </div>
                </div>
                <div style="padding: 20px;">
                    <div style="display: flex; justify-content: space-between; align-items: flex-start;">
                        <div>
                            <h3 style="margin: 0 0 6px 0; font-size: 1.35rem; font-weight: 800; color: #0F172A;">{hotel.get('name')}</h3>
                            <p style="margin: 0 0 10px 0; font-size: 0.88rem; color: #64748B;">📍 {hotel.get('address', hotel.get('location'))}</p>
                        </div>
                    </div>
                    <p style="margin: 0 0 14px 0; font-size: 0.92rem; color: #475569; line-height: 1.5;">
                        {hotel.get('description', 'Luxury accommodations featuring premium bedding, fine dining, and full amenities.')}
                    </p>
                    <div style="display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 16px;">
                        <span style="background: #F1F5F9; color: #334155; padding: 4px 10px; border-radius: 6px; font-size: 0.78rem; font-weight: 600;">📶 High-speed WiFi</span>
                        <span style="background: #F1F5F9; color: #334155; padding: 4px 10px; border-radius: 6px; font-size: 0.78rem; font-weight: 600;">🏊 Pool & Spa</span>
                        <span style="background: #F1F5F9; color: #334155; padding: 4px 10px; border-radius: 6px; font-size: 0.78rem; font-weight: 600;">🍽️ Fine Dining</span>
                        <span style="background: #F1F5F9; color: #334155; padding: 4px 10px; border-radius: 6px; font-size: 0.78rem; font-weight: 600;">❄️ Climate Control</span>
                    </div>
                    <hr style="border: none; border-top: 1px solid #F1F5F9; margin: 12px 0;" />
                    <div style="display: flex; justify-content: space-between; align-items: center;">
                        <div>
                            <span style="font-size: 1.45rem; font-weight: 800; color: #059669;">₹{hotel.get('price_per_night', 0):,.2f}</span>
                            <span style="font-size: 0.85rem; color: #64748B;"> / night</span>
                            <div style="font-size: 0.78rem; color: #047857; font-weight: 600;">💳 Only 20% advance required to book</div>
                        </div>
                        <div style="text-align: right;">
                            <span style="font-size: 0.82rem; color: #64748B; background: #F8FAFC; border: 1px solid #E2E8F0; padding: 4px 8px; border-radius: 8px;">🛏️ {hotel.get('total_rooms', 0)} rooms available</span>
                        </div>
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )
        col_space, col_action = st.columns([3, 1])
        with col_action:
            if st.button("Explore & Reserve ➔", key=f"btn_hotel_{hotel_id}", type="primary", use_container_width=True):
                if on_select:
                    on_select(hotel_id)
