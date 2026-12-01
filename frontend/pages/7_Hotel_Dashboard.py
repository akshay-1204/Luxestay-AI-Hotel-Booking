import streamlit as st
import sys
from pathlib import Path

_frontend_dir = Path(__file__).resolve().parent.parent
if str(_frontend_dir) not in sys.path:
    sys.path.insert(0, str(_frontend_dir))

from utils.session import init_session, is_logged_in, get_role, get_user
from utils.api_client import api_client
from components.navbar import render_navbar

st.set_page_config(page_title="Hotel Owner Dashboard", page_icon="🏢", layout="wide")
init_session()
render_navbar()

if not is_logged_in():
    st.warning("Please sign in with a Hotel Owner account.")
    if st.button("Sign In"):
        st.switch_page("app.py")
    st.stop()

role = get_role()
if role not in ["HOTEL_OWNER", "ADMIN"]:
    st.error("Access denied. This dashboard is reserved for registered Hotel Owners.")
    st.stop()

st.title("🏢 Hotel Owner Dashboard")
st.markdown("Manage your hotels, room categories, pricing, and view customer reservations.")

tab_overview, tab_add_hotel, tab_add_room = st.tabs(["My Hotels & Rooms", "➕ Register New Hotel", "➕ Add Room Inventory"])

with tab_overview:
    try:
        hotels = api_client.list_hotels()
        if not hotels:
            st.info("You don't have any registered hotels yet. Register one below.")
        else:
            for h in hotels:
                with st.expander(f"🏨 {h.get('name')} ({h.get('location')}) - Status: {'Active' if h.get('is_active') else 'Inactive'}"):
                    st.write(f"**Address:** {h.get('address')}")
                    st.write(f"**Base Price per Night:** ₹{h.get('price_per_night', 0):,.2f}")
                    st.write(f"**Description:** {h.get('description')}")
                    
                    # Show rooms
                    rooms = api_client.list_rooms(h.get("id"))
                    st.markdown("##### Room Inventory:")
                    if rooms:
                        for r in rooms:
                            st.write(f"- **{r.get('room_type')}**: ₹{r.get('price_per_night'):,.2f}/night | Total: {r.get('total_rooms')} | Available: {r.get('available_rooms')}")
                    else:
                        st.caption("No custom room categories created yet. Default hotel capacity is being used.")
    except Exception as e:
        st.error(f"Error loading hotels: {e}")

with tab_add_hotel:
    with st.form("add_hotel_form"):
        h_name = st.text_input("Hotel Name:")
        h_loc = st.text_input("City / Location:")
        h_addr = st.text_input("Full Address:")
        h_desc = st.text_area("Description:")
        h_contact = st.text_input("Contact Number:")
        h_email = st.text_input("Contact Email:")
        h_price = st.number_input("Starting Price per Night (₹):", min_value=500.0, value=3000.0, step=500.0)
        h_rooms = st.number_input("Total Initial Rooms:", min_value=1, value=10)
        
        submit_hotel = st.form_submit_button("Register Hotel")
        if submit_hotel:
            try:
                new_h = api_client.create_hotel({
                    "name": h_name,
                    "location": h_loc,
                    "address": h_addr,
                    "description": h_desc,
                    "contact_number": h_contact,
                    "email": h_email,
                    "price_per_night": h_price,
                    "total_rooms": h_rooms
                })
                st.success(f"Hotel '{new_h.get('name')}' registered successfully!")
                st.rerun()
            except Exception as err:
                st.error(f"Failed to register hotel: {err}")

with tab_add_room:
    try:
        hotels = api_client.list_hotels()
        if not hotels:
            st.warning("Please create a hotel before adding room inventory.")
        else:
            hotel_options = {f"{h['name']} (ID: {h['id']})": h['id'] for h in hotels}
            selected_h_label = st.selectbox("Select Hotel:", list(hotel_options.keys()))
            target_hotel_id = hotel_options[selected_h_label]
            
            with st.form("add_room_form"):
                r_type = st.selectbox("Room Category:", ["Deluxe Room", "Super Deluxe Room", "Executive Suite", "Standard Room", "Family Suite"])
                r_price = st.number_input("Price per Night (₹):", min_value=500.0, value=4500.0, step=250.0)
                r_total = st.number_input("Total Rooms of this Type:", min_value=1, value=5)
                r_max_occ = st.number_input("Max Occupancy (Guests):", min_value=1, value=2)
                r_desc = st.text_input("Room Amenities & Description:", "Air conditioned, king size bed, free breakfast")
                
                submit_room = st.form_submit_button("Add Room Category")
                if submit_room:
                    try:
                        api_client.create_room(target_hotel_id, {
                            "room_type": r_type,
                            "price_per_night": r_price,
                            "total_rooms": r_total,
                            "available_rooms": r_total,
                            "max_occupancy": r_max_occ,
                            "description": r_desc
                        })
                        st.success(f"Added {r_type} to {selected_h_label}!")
                        st.rerun()
                    except Exception as err:
                        st.error(f"Failed to add room: {err}")
    except Exception as e:
        st.error(f"Error loading hotels for room creation: {e}")

