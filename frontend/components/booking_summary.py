import streamlit as st
from typing import Dict, Any

def render_booking_summary(quote: Dict[str, Any]):
    """Renders a modern, polished financial invoice breakdown card."""
    hotel_name = quote.get('hotel_name', 'Selected Hotel')
    nights = quote.get('nights', 1)
    rooms = quote.get('number_of_rooms', 1)
    rate = quote.get('price_per_night', 0)
    total = quote.get('total_amount', 0)
    advance = quote.get('advance_amount', 0)
    remaining = quote.get('remaining_amount', 0)
    advance_pct = quote.get('advance_percentage', 20)

    st.markdown(
        f"""
        <div style="background: #ffffff; border: 1px solid #CBD5E1; border-radius: 14px; padding: 22px; margin-bottom: 20px; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.05);">
            <div style="display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid #E2E8F0; padding-bottom: 12px; margin-bottom: 14px;">
                <h4 style="margin: 0; color: #0F172A; font-weight: 800;">📋 Reservation Financial Summary</h4>
                <span style="background: #EFF6FF; color: #1D4ED8; font-size: 0.78rem; font-weight: 700; padding: 4px 10px; border-radius: 20px;">
                    Instant Quote
                </span>
            </div>
            <table style="width: 100%; border-collapse: collapse; font-size: 0.95em;">
                <tr style="border-bottom: 1px solid #F1F5F9;">
                    <td style="padding: 8px 0; color: #64748B;">Hotel Property:</td>
                    <td style="padding: 8px 0; text-align: right; color: #0F172A; font-weight: 700;">{hotel_name}</td>
                </tr>
                <tr style="border-bottom: 1px solid #F1F5F9;">
                    <td style="padding: 8px 0; color: #64748B;">Duration & Rooms:</td>
                    <td style="padding: 8px 0; text-align: right; color: #0F172A;">{nights} night(s) &bull; {rooms} room(s)</td>
                </tr>
                <tr style="border-bottom: 1px solid #F1F5F9;">
                    <td style="padding: 8px 0; color: #64748B;">Rate per Night:</td>
                    <td style="padding: 8px 0; text-align: right; color: #0F172A;">₹{rate:,.2f}</td>
                </tr>
                <tr style="border-bottom: 2px solid #E2E8F0;">
                    <td style="padding: 10px 0; font-size: 1.05rem; font-weight: 800; color: #0F172A;">Total Stay Amount:</td>
                    <td style="padding: 10px 0; text-align: right; font-size: 1.15rem; font-weight: 800; color: #0F172A;">₹{total:,.2f}</td>
                </tr>
                <tr style="background: #ECFDF5; border-radius: 8px;">
                    <td style="padding: 12px 10px; color: #065F46; font-weight: 800; font-size: 1.02rem;">
                        💳 Advance Due Now ({advance_pct}% via Razorpay):
                    </td>
                    <td style="padding: 12px 10px; text-align: right; font-weight: 800; color: #065F46; font-size: 1.25rem;">
                        ₹{advance:,.2f}
                    </td>
                </tr>
                <tr>
                    <td style="padding: 10px 10px 2px 10px; color: #64748B; font-size: 0.88rem;">
                        Remaining Balance at Check-in (80%):
                    </td>
                    <td style="padding: 10px 10px 2px 10px; text-align: right; color: #64748B; font-size: 0.88rem; font-weight: 600;">
                        ₹{remaining:,.2f}
                    </td>
                </tr>
            </table>
        </div>
        """,
        unsafe_allow_html=True
    )
