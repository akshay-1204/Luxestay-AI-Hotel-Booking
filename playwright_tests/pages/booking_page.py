"""
Page Object for Reservation Booking (3_Booking.py), Razorpay Checkout (4_Payment.py),
and My Bookings History (5_My_Bookings.py).
Interacts strictly through the Streamlit UI.
"""
import re
from datetime import date
from pages.base_page import BasePage
from utils.config import TestConfig


class BookingPage(BasePage):
    def _set_streamlit_date(self, label: str, target_date: date) -> None:
        """Sets a Streamlit st.date_input field (YYYY/MM/DD) and closes its popover."""
        date_str = target_date.strftime("%Y/%m/%d")
        date_input = self.page.get_by_label(label)
        self.wait_visible(date_input)
        date_input.scroll_into_view_if_needed()
        date_input.click()
        date_input.press("Control+a")
        date_input.fill(date_str)
        date_input.press("Enter")
        self.page.keyboard.press("Escape")
        self.wait_for_streamlit_ready()

    def select_dates(self, check_in: date, check_out: date) -> None:
        """Selects Check-In and Check-Out dates on the Reservation Booking page."""
        self._set_streamlit_date("Check-In Date:", check_in)
        self._set_streamlit_date("Check-Out Date:", check_out)

    def set_rooms_and_guests(self, rooms: int = 1, guests: int = 2) -> None:
        rooms_input = self.page.get_by_label("Number of Rooms:")
        self.safe_fill(rooms_input, str(rooms))
        rooms_input.press("Enter")
        self.wait_for_streamlit_ready()

        guests_input = self.page.get_by_label("Number of Guests:")
        self.safe_fill(guests_input, str(guests))
        guests_input.press("Enter")
        self.wait_for_streamlit_ready()

    def get_financial_summary_text(self) -> str:
        """Returns the visible text from the Reservation Financial Summary card."""
        summary_heading = self.page.get_by_text("Reservation Financial Summary").first
        self.wait_visible(summary_heading)
        card = summary_heading.locator("xpath=ancestor::div[2]")
        return card.inner_text()

    def get_date_validation_error_text(self) -> str:
        """Waits for and returns the invalid date-range alert text."""
        err = self.page.get_by_text(
            re.compile(r"Check-out date must be strictly after check-in date", re.IGNORECASE)
        ).first
        self.wait_visible(err)
        return err.inner_text()

    def get_auth_required_warning_text(self) -> str:
        """Waits for and returns the login-required warning when booking as a guest."""
        warn = self.page.get_by_text(
            re.compile(r"You must be logged in to confirm your booking", re.IGNORECASE)
        ).first
        self.wait_visible(warn)
        return warn.inner_text()

    def is_proceed_to_payment_visible(self) -> bool:
        btn = self.page.get_by_role(
            "button", name=re.compile(r"Proceed to Razorpay Payment", re.IGNORECASE)
        )
        return btn.count() > 0 and btn.first.is_visible()

    def proceed_to_payment(self) -> None:
        """Clicks Proceed to Razorpay Payment and validates navigation to Payment page."""
        pay_nav_btn = self.page.get_by_role(
            "button", name=re.compile(r"Proceed to Razorpay Payment", re.IGNORECASE)
        )
        self.safe_click(pay_nav_btn)
        self.assert_url_contains("Payment")
        self.assert_text_visible(r"Razorpay Advance Payment")

    def get_booking_reference_id(self) -> str:
        """Extracts the numeric booking reference ID from the Payment page."""
        ref_heading = self.page.get_by_text(
            re.compile(r"Booking Reference #\d+", re.IGNORECASE)
        ).first
        self.wait_visible(ref_heading)
        match = re.search(r"#(\d+)", ref_heading.inner_text())
        assert match is not None, f"Could not extract booking ID from: {ref_heading.inner_text()}"
        return match.group(1)

    def complete_payment_and_confirm(self) -> str:
        """Completes payment checkout and verifies the Booking Voucher Confirmed card."""
        pay_btn = self.page.get_by_role(
            "button", name=re.compile(r"Pay\s+.*\s+via Razorpay", re.IGNORECASE)
        )
        self.safe_click(pay_btn)

        self.assert_text_visible(r"Payment verified and booking confirmed")
        voucher = self.page.get_by_text(
            re.compile(r"Booking Voucher Confirmed", re.IGNORECASE)
        ).first
        self.wait_visible(voucher)
        card = voucher.locator("xpath=ancestor::div[1]")
        return card.inner_text()

    def navigate_to_my_bookings(self) -> None:
        """Navigates to My Bookings via confirmation button or sidebar link and verifies load."""
        view_btn = self.page.get_by_role(
            "button", name=re.compile(r"View in My Bookings", re.IGNORECASE)
        )
        if view_btn.count() > 0 and view_btn.first.is_visible():
            self.safe_click(view_btn.first)
        else:
            self.navigate_sidebar(r"My Bookings", "My_Bookings")

        self.assert_url_contains("My_Bookings")
        self.assert_text_visible(r"My Bookings & Reservations")

    def get_booking_card_text(self, booking_id: str) -> str:
        """Finds and returns the text of a specific booking card on My Bookings page."""
        booking_heading = self.page.get_by_text(
            re.compile(rf"Booking #{re.escape(booking_id)}\b", re.IGNORECASE)
        ).first
        self.wait_visible(booking_heading)
        card = booking_heading.locator("xpath=ancestor::div[2]")
        return card.inner_text()
