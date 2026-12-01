import streamlit as st
import sys
from pathlib import Path

# Ensure frontend root is on sys.path
_frontend_dir = Path(__file__).resolve().parent
if str(_frontend_dir) not in sys.path:
    sys.path.insert(0, str(_frontend_dir))

from utils.session import init_session, is_logged_in, get_user, set_login, get_role
from utils.api_client import api_client
from utils.theme import inject_custom_css
from components.navbar import render_navbar
from components.hotel_card import render_hotel_card

st.set_page_config(
    page_title="LuxeStay AI - Intelligent Hotel Booking",
    page_icon="🏨",
    layout="wide",
    initial_sidebar_state="expanded"
)
init_session()
render_navbar()

# Hero Section
st.markdown(
    """
    <div class="hero-container">
        <span style="background: rgba(59, 130, 246, 0.3); border: 1px solid rgba(147, 197, 253, 0.4); color: #93C5FD; font-size: 0.8rem; font-weight: 700; padding: 4px 12px; border-radius: 20px; text-transform: uppercase; letter-spacing: 0.05em;">
            ✨ Next-Gen Hospitality AI
        </span>
        <h1 class="hero-title" style="margin-top: 14px;">Find Your Perfect Stay with AI-Powered Ease</h1>
        <p class="hero-subtitle">
            Explore curated luxury hotels, check real-time room availability, reserve with an exclusive <b>20% advance via Razorpay</b>, and let our multi-turn AI Concierge tailor your trip.
        </p>
    </div>
    """,
    unsafe_allow_html=True
)

# Feature Highlights
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.markdown(
        """
        <div class="feature-card">
            <span class="feature-icon">🔍</span>
            <div class="feature-title">Smart Hotel Search</div>
            <div class="feature-desc">Filter by location, price, and luxury amenities with real-time room availability.</div>
        </div>
        """,
        unsafe_allow_html=True
    )
with col2:
    st.markdown(
        """
        <div class="feature-card">
            <span class="feature-icon">🤖</span>
            <div class="feature-title">AI Concierge & RAG</div>
            <div class="feature-desc">Multi-turn date search, instant quote calculations, and automated policy Q&A.</div>
        </div>
        """,
        unsafe_allow_html=True
    )
with col3:
    st.markdown(
        """
        <div class="feature-card">
            <span class="feature-icon">💳</span>
            <div class="feature-title">20% Flexible Advance</div>
            <div class="feature-desc">Lock your reservation with just 20% down via Razorpay. Pay 80% on arrival.</div>
        </div>
        """,
        unsafe_allow_html=True
    )
with col4:
    st.markdown(
        """
        <div class="feature-card">
            <span class="feature-icon">🛡️</span>
            <div class="feature-title">Verified Hospitality</div>
            <div class="feature-desc">Owner verification, room category management, and instant booking receipts.</div>
        </div>
        """,
        unsafe_allow_html=True
    )

st.write("")
st.write("")

# Quick Search & Destination Filter
st.markdown("### 🔎 Explore Available Destinations")
search_col, btn_col = st.columns([5, 1])
with search_col:
    search_query = st.text_input(
        "Search by city, hotel name, or landmark:",
        placeholder="e.g. Hyderabad, Bengaluru, Luxury Palace...",
        label_visibility="collapsed"
    )
with btn_col:
    do_search = st.button("Search Hotels", type="primary", use_container_width=True)

# Quick City Filter Pills
st.markdown(
    """
    <div style="display: flex; gap: 8px; margin-bottom: 20px; align-items: center;">
        <span style="font-size: 0.85rem; color: #64748B; font-weight: 600;">Popular Cities:</span>
        <span style="background: #EFF6FF; color: #1D4ED8; padding: 4px 12px; border-radius: 16px; font-size: 0.82rem; font-weight: 600;">📍 Hyderabad</span>
        <span style="background: #EFF6FF; color: #1D4ED8; padding: 4px 12px; border-radius: 16px; font-size: 0.82rem; font-weight: 600;">📍 Bengaluru</span>
        <span style="background: #EFF6FF; color: #1D4ED8; padding: 4px 12px; border-radius: 16px; font-size: 0.82rem; font-weight: 600;">📍 Goa</span>
        <span style="background: #EFF6FF; color: #1D4ED8; padding: 4px 12px; border-radius: 16px; font-size: 0.82rem; font-weight: 600;">📍 Mumbai</span>
    </div>
    """,
    unsafe_allow_html=True
)

st.divider()

# Hotel List Showcase
try:
    loc = search_query.strip() if search_query else None
    hotels = api_client.list_hotels(location=loc)
    if hotels:
        st.markdown(f"#### 🏨 Featured Hotels & Suites ({len(hotels)} properties available)")
        
        # Display in 2-column responsive layout
        for i in range(0, len(hotels), 2):
            cols = st.columns(2)
            for j in range(2):
                if i + j < len(hotels):
                    h = hotels[i + j]
                    with cols[j]:
                        def on_select(hotel_id=h["id"]):
                            st.session_state["selected_hotel_id"] = hotel_id
                            st.switch_page("pages/2_Hotel_Details.py")
                        render_hotel_card(h, on_select=on_select)
    else:
        st.warning("No hotels found matching your search. Try searching for 'Hyderabad' or 'Bengaluru'.")
except Exception as e:
    st.warning(f"⚠️ Could not connect to backend API: {e}. Please ensure the FastAPI server is running.")

# Authentication section for guests
if not is_logged_in():
    st.divider()
    st.markdown("### 🔐 Member Access & Guest Services")
    st.markdown("Create an account or sign in to track reservations, manage properties, or access the AI assistant.")
    
    tab_login, tab_cust_reg, tab_owner_reg = st.tabs([
        "🔑 Existing Member Login",
        "👤 Customer Registration",
        "🏢 Hotel Owner Registration"
    ])

    with tab_login:
        c1, c2 = st.columns([1, 1])
        with c1:
            with st.form("login_form"):
                st.markdown("##### Sign in to your account")
                login_email = st.text_input("Email Address:", placeholder="customer@hotelbooking.com")
                login_pass = st.text_input("Password:", type="password")
                submit_login = st.form_submit_button("Sign In ➔", type="primary", use_container_width=True)
                if submit_login:
                    try:
                        res = api_client.login(login_email, login_pass)
                        set_login(
                            token=res["access_token"],
                            role=res["role"],
                            user_id=res["user_id"],
                            email=res["email"]
                        )
                        st.success(f"Welcome back, {res['email']}!")
                        st.rerun()
                    except Exception as err:
                        st.error(str(err))
        with c2:
            st.info(
                "💡 **Demo Accounts:**\n\n"
                "- **Customer:** `customer@hotelbooking.com` / `customer123`\n"
                "- **Hotel Owner:** `owner@hotelbooking.com` / `owner123`\n"
                "- **Admin:** `admin@hotelbooking.com` / `admin123`"
            )

    with tab_cust_reg:
        with st.form("cust_reg_form"):
            st.markdown("##### New Customer Account")
            col_a, col_b = st.columns(2)
            with col_a:
                c_name = st.text_input("Full Name:", placeholder="Jane Doe")
                c_email = st.text_input("Email Address:", placeholder="jane@example.com")
            with col_b:
                c_phone = st.text_input("Phone Number:", placeholder="9876543210")
                c_pass = st.text_input("Create Password (min 6 chars):", type="password")
            submit_cust = st.form_submit_button("Create Customer Account", type="primary", use_container_width=True)
            if submit_cust:
                try:
                    res = api_client.register_customer(c_name, c_email, c_phone, c_pass)
                    set_login(
                        token=res["access_token"],
                        role=res["role"],
                        user_id=res["user_id"],
                        email=res["email"]
                    )
                    st.success("Account created successfully!")
                    st.rerun()
                except Exception as err:
                    st.error(str(err))

    with tab_owner_reg:
        with st.form("owner_reg_form"):
            st.markdown("##### Partner with LuxeStay as a Hotel Owner")
            col_x, col_y = st.columns(2)
            with col_x:
                o_name = st.text_input("Business / Contact Name:", placeholder="Rajesh Patel")
                o_email = st.text_input("Business Email:", placeholder="rajesh@residency.com")
            with col_y:
                o_phone = st.text_input("Contact Phone:", placeholder="9876543211")
                o_pass = st.text_input("Create Password:", type="password")
            submit_owner = st.form_submit_button("Register as Hotel Owner", type="primary", use_container_width=True)
            if submit_owner:
                try:
                    res = api_client.register_hotel_owner(o_name, o_email, o_phone, o_pass)
                    set_login(
                        token=res["access_token"],
                        role=res["role"],
                        user_id=res["user_id"],
                        email=res["email"]
                    )
                    st.success("Owner registered successfully!")
                    st.rerun()
                except Exception as err:
                    st.error(str(err))
