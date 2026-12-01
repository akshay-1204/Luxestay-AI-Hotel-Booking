"""
Page Object for Hotel Search (1_Search_Hotels.py) and Hotel Details (2_Hotel_Details.py).
Interacts strictly through the Streamlit UI.
"""
import re
from pages.base_page import BasePage
from utils.config import TestConfig


class HotelPage(BasePage):
    def open_search_page(self) -> None:
        """Navigates to Search Hotels via sidebar and verifies heading & URL."""
        self.navigate_sidebar(r"Search Hotels", "Search_Hotels")
        self.assert_text_visible(r"Search & Discover Luxury Stays")

    def search_by_city(self, city: str) -> None:
        """Enters a city/destination filter and clicks Apply Filter."""
        city_input = self.page.get_by_label(
            re.compile(r"Destination / City", re.IGNORECASE)
        )
        self.safe_fill(city_input, city)
        apply_btn = self.page.get_by_role(
            "button", name=re.compile(r"Apply Filter", re.IGNORECASE)
        )
        self.safe_click(apply_btn)

    def get_matching_count_text(self) -> str:
        heading = self.page.get_by_text(
            re.compile(r"Showing\s+\d+\s+Matching Properties", re.IGNORECASE)
        ).first
        self.wait_visible(heading)
        return heading.inner_text()

    def get_hotel_buttons_count(self) -> int:
        return self.page.get_by_role(
            "button", name=re.compile(r"Explore & Reserve", re.IGNORECASE)
        ).count()

    def has_no_results_message(self) -> bool:
        msg = self.page.get_by_text(
            re.compile(r"No hotels matched your search criteria", re.IGNORECASE)
        )
        try:
            self.wait_visible(msg.first)
            return True
        except Exception:
            return False

    def page_contains_text(self, text: str) -> bool:
        return self.page.get_by_text(re.compile(re.escape(text), re.IGNORECASE)).count() > 0

    def select_first_hotel(self) -> None:
        """Clicks Explore & Reserve on the first hotel card and validates Hotel Details load."""
        explore_btn = self.page.get_by_role(
            "button", name=re.compile(r"Explore & Reserve", re.IGNORECASE)
        ).first
        self.safe_click(explore_btn)
        self.assert_url_contains("Hotel_Details")
        self.assert_text_visible(r"Available Room Categories & Suites")

    def reserve_first_available_room(self) -> None:
        """On Hotel Details page, reserves the first room category and verifies Booking page load."""
        reserve_room_btn = self.page.get_by_role(
            "button", name=re.compile(r"Reserve\s+.+", re.IGNORECASE)
        )
        standard_btn = self.page.get_by_role(
            "button", name=re.compile(r"Book Standard Suite", re.IGNORECASE)
        )

        btn = reserve_room_btn.first if reserve_room_btn.count() > 0 else standard_btn.first
        self.safe_click(btn)
        self.assert_url_contains("Booking")
        self.assert_text_visible(r"Complete Your Reservation")
