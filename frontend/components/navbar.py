import streamlit as st
from utils.session import is_logged_in, get_user, set_logout
from utils.theme import inject_custom_css

def render_navbar():
    """Renders the top navigation header with user status and logout controls."""
    inject_custom_css()
    
    col1, col2 = st.columns([3, 2])
    with col1:
        st.markdown(
            """
            <div style="display: flex; align-items: center; gap: 10px; padding: 4px 0;">
                <span style="font-size: 2rem;">🏨</span>
                <div>
                    <h3 style="margin: 0; font-weight: 800; color: #0F172A; letter-spacing: -0.02em;">LuxeStay <span style="color: #2563EB;">AI</span></h3>
                    <p style="margin: 0; font-size: 0.8rem; color: #64748B;">Intelligent Hotel Booking & Property Management</p>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )
    with col2:
        if is_logged_in():
            user = get_user()
            role = user.get("role", "CUSTOMER")
            role_color = "#2563EB" if role == "CUSTOMER" else ("#7C3AED" if role == "HOTEL_OWNER" else "#DC2626")
            
            c_info, c_btn = st.columns([3, 1])
            with c_info:
                st.markdown(
                    f"""
                    <div style="text-align: right; padding-top: 6px;">
                        <span style="font-size: 0.9em; font-weight: 600; color: #1E293B;">👤 {user.get('email')}</span><br>
                        <span style="background: {role_color}18; color: {role_color}; font-size: 0.75em; font-weight: 700; padding: 2px 8px; border-radius: 12px; border: 1px solid {role_color}40;">{role}</span>
                    </div>
                    """,
                    unsafe_allow_html=True
                )
            with c_btn:
                st.write("")
                if st.button("Logout", key="nav_logout_btn", use_container_width=True):
                    set_logout()
                    st.rerun()
        else:
            st.markdown(
                """
                <div style="text-align: right; padding-top: 10px;">
                    <span style="background: #F1F5F9; color: #475569; padding: 6px 12px; border-radius: 20px; font-size: 0.82rem; font-weight: 600;">
                        👋 Guest Access &bull; Sign in below
                    </span>
                </div>
                """,
                unsafe_allow_html=True
            )
    st.divider()
