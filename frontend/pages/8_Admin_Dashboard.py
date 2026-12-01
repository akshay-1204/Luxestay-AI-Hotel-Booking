import streamlit as st
import sys
from pathlib import Path

_frontend_dir = Path(__file__).resolve().parent.parent
if str(_frontend_dir) not in sys.path:
    sys.path.insert(0, str(_frontend_dir))

from utils.session import init_session, is_logged_in, get_role
from utils.api_client import api_client
from components.navbar import render_navbar

st.set_page_config(page_title="Admin Dashboard", page_icon="🛡️", layout="wide")
init_session()
render_navbar()

if not is_logged_in():
    st.warning("Please sign in as an Administrator.")
    if st.button("Sign In"):
        st.switch_page("app.py")
    st.stop()

if get_role() != "ADMIN":
    st.error("Access restricted. This page is only accessible by platform Administrators.")
    st.stop()

st.title("🛡️ Platform Administrator Dashboard")
st.markdown("Monitor application users, review and approve hotel listings, and track platform transactions.")

tab_pending_hotels, tab_users, tab_bookings, tab_payments = st.tabs([
    "🏨 Hotel Approvals", "👥 Platform Users", "📋 All Bookings", "💳 Payments & Transactions"
])

with tab_pending_hotels:
    st.subheader("Pending Hotel Approvals")
    try:
        pending = api_client.admin_list_pending_hotels()
        if not pending:
            st.success("No hotels currently pending approval. All listings are up to date.")
        else:
            for h in pending:
                col1, col2, col3 = st.columns([3, 1, 1])
                with col1:
                    st.write(f"**{h.get('name')}** - {h.get('location')} (Owner ID: {h.get('owner_id')})")
                    st.caption(h.get('description'))
                with col2:
                    if st.button("Approve ✅", key=f"app_{h.get('id')}"):
                        api_client.admin_approve_hotel(h.get("id"))
                        st.success(f"Hotel {h.get('name')} approved!")
                        st.rerun()
                with col3:
                    if st.button("Reject ❌", key=f"rej_{h.get('id')}"):
                        api_client.admin_reject_hotel(h.get("id"))
                        st.error(f"Hotel {h.get('name')} rejected.")
                        st.rerun()
    except Exception as e:
        st.error(f"Error loading pending hotels: {e}")

with tab_users:
    st.subheader("Registered Accounts")
    try:
        users = api_client.admin_list_users()
        if users:
            st.dataframe(users, use_container_width=True)
        else:
            st.info("No users registered yet.")
    except Exception as e:
        st.error(f"Error loading users: {e}")

with tab_bookings:
    st.subheader("Platform Bookings")
    try:
        bks = api_client.admin_list_bookings()
        if bks:
            st.dataframe(bks, use_container_width=True)
        else:
            st.info("No bookings placed yet.")
    except Exception as e:
        st.error(f"Error loading bookings: {e}")

with tab_payments:
    st.subheader("Financial Transactions")
    try:
        pmts = api_client.admin_list_payments()
        if pmts:
            st.dataframe(pmts, use_container_width=True)
        else:
            st.info("No payments recorded yet.")
    except Exception as e:
        st.error(f"Error loading payments: {e}")

