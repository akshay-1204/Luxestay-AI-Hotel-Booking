import os
import requests
from typing import Dict, Any, Optional, List
import streamlit as st

API_BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")

class APIClient:
    def __init__(self, base_url: str = API_BASE_URL):
        self.base_url = base_url.rstrip("/")

    def _get_headers(self) -> Dict[str, str]:
        headers = {"Content-Type": "application/json"}
        token = st.session_state.get("token")
        if token:
            headers["Authorization"] = f"Bearer {token}"
        return headers

    def _handle_response(self, response: requests.Response) -> Dict[str, Any]:
        try:
            data = response.json()
        except Exception:
            data = {"detail": response.text}

        if response.status_code >= 400:
            error_msg = data.get("detail", "An error occurred during API request.")
            raise Exception(f"Error {response.status_code}: {error_msg}")
        return data

    # Auth
    def login(self, email: str, password: str) -> Dict[str, Any]:
        url = f"{self.base_url}/auth/login"
        res = requests.post(url, json={"email": email, "password": password})
        return self._handle_response(res)

    def register_customer(self, name: str, email: str, phone: str, password: str) -> Dict[str, Any]:
        url = f"{self.base_url}/auth/register/customer"
        res = requests.post(url, json={"name": name, "email": email, "phone": phone, "password": password})
        return self._handle_response(res)

    def register_hotel_owner(self, business_name: str, email: str, phone: str, password: str) -> Dict[str, Any]:
        url = f"{self.base_url}/auth/register/hotel-owner"
        res = requests.post(url, json={"business_name": business_name, "email": email, "phone": phone, "password": password})
        return self._handle_response(res)

    def get_me(self) -> Dict[str, Any]:
        url = f"{self.base_url}/auth/me"
        res = requests.get(url, headers=self._get_headers())
        return self._handle_response(res)

    # Hotels
    def list_hotels(self, location: Optional[str] = None) -> List[Dict[str, Any]]:
        url = f"{self.base_url}/hotels"
        params = {}
        if location:
            params["location"] = location
        res = requests.get(url, params=params, headers=self._get_headers())
        return self._handle_response(res)

    def get_hotel(self, hotel_id: int) -> Dict[str, Any]:
        url = f"{self.base_url}/hotels/{hotel_id}"
        res = requests.get(url, headers=self._get_headers())
        return self._handle_response(res)

    def create_hotel(self, data: Dict[str, Any]) -> Dict[str, Any]:
        url = f"{self.base_url}/hotels"
        res = requests.post(url, json=data, headers=self._get_headers())
        return self._handle_response(res)

    def update_hotel(self, hotel_id: int, data: Dict[str, Any]) -> Dict[str, Any]:
        url = f"{self.base_url}/hotels/{hotel_id}"
        res = requests.put(url, json=data, headers=self._get_headers())
        return self._handle_response(res)

    # Rooms
    def list_rooms(self, hotel_id: int) -> List[Dict[str, Any]]:
        url = f"{self.base_url}/hotels/{hotel_id}/rooms"
        res = requests.get(url, headers=self._get_headers())
        return self._handle_response(res)

    def create_room(self, hotel_id: int, data: Dict[str, Any]) -> Dict[str, Any]:
        url = f"{self.base_url}/hotels/{hotel_id}/rooms"
        res = requests.post(url, json=data, headers=self._get_headers())
        return self._handle_response(res)

    # Bookings
    def get_booking_quote(self, hotel_id: int, check_in: str, check_out: str, rooms: int, room_id: Optional[int] = None) -> Dict[str, Any]:
        url = f"{self.base_url}/bookings/quote"
        payload = {
            "hotel_id": hotel_id,
            "check_in": check_in,
            "check_out": check_out,
            "number_of_rooms": rooms
        }
        if room_id:
            payload["room_id"] = room_id
        res = requests.post(url, json=payload, headers=self._get_headers())
        return self._handle_response(res)

    def create_booking(self, hotel_id: int, check_in: str, check_out: str, rooms: int, guests: int, customer_id: Optional[int] = None, room_id: Optional[int] = None) -> Dict[str, Any]:
        url = f"{self.base_url}/bookings"
        payload = {
            "hotel_id": hotel_id,
            "check_in": check_in,
            "check_out": check_out,
            "number_of_rooms": rooms,
            "guests": guests
        }
        if customer_id:
            payload["customer_id"] = customer_id
        if room_id:
            payload["room_id"] = room_id
        res = requests.post(url, json=payload, headers=self._get_headers())
        return self._handle_response(res)

    def list_my_bookings(self) -> List[Dict[str, Any]]:
        url = f"{self.base_url}/bookings/my"
        res = requests.get(url, headers=self._get_headers())
        return self._handle_response(res)

    def get_booking(self, booking_id: int) -> Dict[str, Any]:
        url = f"{self.base_url}/bookings/{booking_id}"
        res = requests.get(url, headers=self._get_headers())
        return self._handle_response(res)

    def cancel_booking(self, booking_id: int, reason: str = "") -> Dict[str, Any]:
        url = f"{self.base_url}/bookings/{booking_id}/cancel"
        res = requests.post(url, json={"reason": reason}, headers=self._get_headers())
        return self._handle_response(res)

    # Payments
    def create_razorpay_order(self, booking_id: int) -> Dict[str, Any]:
        url = f"{self.base_url}/payments/create-order"
        res = requests.post(url, json={"booking_id": booking_id}, headers=self._get_headers())
        return self._handle_response(res)

    def verify_payment(self, booking_id: int, order_id: str, payment_id: str, signature: str) -> Dict[str, Any]:
        url = f"{self.base_url}/payments/verify"
        payload = {
            "booking_id": booking_id,
            "razorpay_order_id": order_id,
            "razorpay_payment_id": payment_id,
            "razorpay_signature": signature
        }
        res = requests.post(url, json=payload, headers=self._get_headers())
        return self._handle_response(res)

    # AI Assistant
    def ask_assistant(self, query: str, **kwargs) -> Dict[str, Any]:
        url = f"{self.base_url}/assistant"
        payload = {"query": query, **kwargs}
        res = requests.post(url, json=payload, headers=self._get_headers())
        return self._handle_response(res)

    def submit_approval(self, thread_id: str, approved: bool) -> Dict[str, Any]:
        url = f"{self.base_url}/approvals/{thread_id}"
        res = requests.post(url, json={"approved": approved}, headers=self._get_headers())
        return self._handle_response(res)

    def ask_hotel_agent(self, query: str, messages: Optional[List[Dict[str, Any]]] = None) -> Dict[str, Any]:
        url = f"{self.base_url}/hotel-agent"
        payload: Dict[str, Any] = {"query": query}
        if messages:
            payload["messages"] = messages
        res = requests.post(url, json=payload, headers=self._get_headers())
        return self._handle_response(res)

    def ask_sql_agent(self, query: str) -> Dict[str, Any]:
        url = f"{self.base_url}/sql-agent"
        res = requests.post(url, json={"query": query}, headers=self._get_headers())
        return self._handle_response(res)

    # Admin
    def admin_list_users(self) -> List[Dict[str, Any]]:
        url = f"{self.base_url}/admin/users"
        res = requests.get(url, headers=self._get_headers())
        return self._handle_response(res)

    def admin_list_pending_hotels(self) -> List[Dict[str, Any]]:
        url = f"{self.base_url}/admin/hotels/pending"
        res = requests.get(url, headers=self._get_headers())
        return self._handle_response(res)

    def admin_approve_hotel(self, hotel_id: int) -> Dict[str, Any]:
        url = f"{self.base_url}/admin/hotels/{hotel_id}/approve"
        res = requests.post(url, headers=self._get_headers())
        return self._handle_response(res)

    def admin_reject_hotel(self, hotel_id: int) -> Dict[str, Any]:
        url = f"{self.base_url}/admin/hotels/{hotel_id}/reject"
        res = requests.post(url, headers=self._get_headers())
        return self._handle_response(res)

    def admin_list_bookings(self) -> List[Dict[str, Any]]:
        url = f"{self.base_url}/admin/bookings"
        res = requests.get(url, headers=self._get_headers())
        return self._handle_response(res)

    def admin_list_payments(self) -> List[Dict[str, Any]]:
        url = f"{self.base_url}/admin/payments"
        res = requests.get(url, headers=self._get_headers())
        return self._handle_response(res)

api_client = APIClient()

