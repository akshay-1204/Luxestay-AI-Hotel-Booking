import streamlit as st
from typing import Optional, Dict, Any

def init_session():
    """Initializes default session state variables if they do not exist."""
    if "token" not in st.session_state:
        st.session_state["token"] = None
    if "user" not in st.session_state:
        st.session_state["user"] = None
    if "role" not in st.session_state:
        st.session_state["role"] = None
    if "selected_hotel_id" not in st.session_state:
        st.session_state["selected_hotel_id"] = None
    if "pending_booking" not in st.session_state:
        st.session_state["pending_booking"] = None
    if "razorpay_order" not in st.session_state:
        st.session_state["razorpay_order"] = None

def set_login(token: str, role: str, user_id: int, email: str):
    st.session_state["token"] = token
    st.session_state["role"] = role
    st.session_state["user"] = {
        "id": user_id,
        "email": email,
        "role": role
    }

def set_logout():
    st.session_state["token"] = None
    st.session_state["user"] = None
    st.session_state["role"] = None
    st.session_state["selected_hotel_id"] = None
    st.session_state["pending_booking"] = None
    st.session_state["razorpay_order"] = None

def is_logged_in() -> bool:
    return st.session_state.get("token") is not None

def get_role() -> Optional[str]:
    return st.session_state.get("role")

def get_token() -> Optional[str]:
    return st.session_state.get("token")

def get_user() -> Optional[Dict[str, Any]]:
    return st.session_state.get("user")

