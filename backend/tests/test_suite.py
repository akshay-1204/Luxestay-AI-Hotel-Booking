import sys
import unittest
import uuid
from pathlib import Path
from datetime import date

# Ensure backend root is on sys.path
_backend_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_backend_dir))

from tests.conftest import TestingSessionLocal
from app.routers.auth import register_customer, login
from app.routers.hotels import list_hotels, create_hotel
from app.routers.bookings import get_booking_quote, create_booking
from app.routers.payments import create_razorpay_order, verify_payment
from app.schemas.auth import CustomerRegister, LoginRequest
from app.schemas.hotel import HotelCreate
from app.schemas.booking import BookingQuoteRequest, BookingCreate
from app.schemas.payment import RazorpayOrderCreate, RazorpayVerifyRequest

class BackendAPITests(unittest.TestCase):
    def setUp(self):
        self.db = TestingSessionLocal()

    def tearDown(self):
        self.db.close()

    def test_01_customer_registration_and_login(self):
        email = f"user_{uuid.uuid4().hex[:6]}@example.com"
        reg = register_customer(CustomerRegister(
            name="Alice Walker",
            email=email,
            phone="9876543210",
            password="securePassword123"
        ), db=self.db)
        self.assertEqual(reg["role"], "CUSTOMER")
        self.assertEqual(reg["email"], email)

        tok = login(LoginRequest(email=email, password="securePassword123"), db=self.db)
        self.assertTrue("access_token" in tok)
        self.assertEqual(tok["role"], "CUSTOMER")

    def test_02_hotel_creation_and_listing(self):
        h_name = f"Taj Resort {uuid.uuid4().hex[:4]}"
        hotel = create_hotel(HotelCreate(
            name=h_name,
            location="Hyderabad",
            price_per_night=5000.0,
            total_rooms=10
        ), db=self.db, current_user=None)
        self.assertEqual(hotel.name, h_name)

        hotels = list_hotels(location="Hyderabad", db=self.db)
        self.assertTrue(any(h.name == h_name for h in hotels))

    def test_03_booking_quote_20_percent_advance(self):
        hotel = create_hotel(HotelCreate(
            name="Palace Hotel",
            location="Jaipur",
            price_per_night=10000.0,
            total_rooms=10
        ), db=self.db, current_user=None)

        # 3 nights x 1 room = 30,000; advance 20% = 6,000; remaining = 24,000
        quote = get_booking_quote(BookingQuoteRequest(
            hotel_id=hotel.id,
            check_in=date(2026, 12, 10),
            check_out=date(2026, 12, 13),
            number_of_rooms=1
        ), db=self.db)

        self.assertEqual(quote["nights"], 3)
        self.assertEqual(quote["total_amount"], 30000.0)
        self.assertEqual(quote["advance_percentage"], 20)
        self.assertEqual(quote["advance_amount"], 6000.0)
        self.assertEqual(quote["remaining_amount"], 24000.0)

    def test_04_advance_payment_and_booking_confirmation(self):
        # 1. Customer
        cust_reg = register_customer(CustomerRegister(
            name="Bob Customer",
            email=f"bob_{uuid.uuid4().hex[:6]}@example.com",
            phone="9123456789",
            password="bobPassword123"
        ), db=self.db)

        # 2. Hotel
        hotel = create_hotel(HotelCreate(
            name="Bayview Inn",
            location="Goa",
            price_per_night=6000.0,
            total_rooms=5
        ), db=self.db, current_user=None)

        # 3. Create Booking (2 nights x 1 room = 12,000; advance 20% = 2,400)
        bk = create_booking(BookingCreate(
            customer_id=cust_reg["user_id"],
            hotel_id=hotel.id,
            check_in=date(2026, 12, 20),
            check_out=date(2026, 12, 22),
            number_of_rooms=1
        ), db=self.db, current_user=None)

        self.assertEqual(bk.status, "PENDING_PAYMENT")
        self.assertEqual(bk.total_amount, 12000.0)
        self.assertEqual(bk.advance_amount, 2400.0)

        # 4. Create Razorpay Order
        order = create_razorpay_order(RazorpayOrderCreate(booking_id=bk.id), db=self.db)
        self.assertTrue(order["order_id"].startswith("order_"))
        self.assertEqual(order["amount"], 2400.0)

        # 5. Verify Payment
        res = verify_payment(RazorpayVerifyRequest(
            booking_id=bk.id,
            razorpay_order_id=order["order_id"],
            razorpay_payment_id="pay_simulated_999",
            razorpay_signature="simulated_sig_999"
        ), db=self.db)

        self.assertEqual(res["status"], "success")
        self.assertEqual(res["booking_status"], "CONFIRMED")

    def test_05_date_parsing_and_hotel_tools(self):
        from app.tools.tools import _parse_date
        d1 = _parse_date("2026-11-20")
        self.assertEqual(d1, date(2026, 11, 20))

        d2 = _parse_date("20-11-2026")
        self.assertEqual(d2, date(2026, 11, 20))

        d3 = _parse_date("20 November")
        self.assertEqual(d3.month, 11)
        self.assertEqual(d3.day, 20)

    def test_06_langgraph_workflow_safe_missing_details(self):
        from app.workflow.workflow import graph
        res = graph.invoke(
            {"query": "book hotel"},
            config={"configurable": {"thread_id": f"test_thread_{uuid.uuid4().hex[:6]}"}}
        )
        self.assertIn("response", res)
        self.assertIn("To prepare a booking quote", res["response"])

if __name__ == "__main__":
    unittest.main()
