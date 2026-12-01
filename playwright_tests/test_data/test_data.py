"""
Reusable Test Data definitions for LuxeStay AI UI automation.
Strictly decoupled from Page Objects and Test Cases.
"""
import os
from dataclasses import dataclass
from datetime import date, timedelta


@dataclass(frozen=True)
class Credentials:
    email: str
    password: str


class AuthTestData:
    VALID_CUSTOMER = Credentials(
        email=os.getenv("TEST_CUSTOMER_EMAIL", "customer@hotelbooking.com"),
        password=os.getenv("TEST_CUSTOMER_PASSWORD", "customer123"),
    )
    INVALID_USER = Credentials(
        email="nonexistent_user@hotelbooking.com",
        password="InvalidPassword#999",
    )
    EMPTY_USERNAME = Credentials(
        email="",
        password=os.getenv("TEST_CUSTOMER_PASSWORD", "customer123"),
    )
    EMPTY_PASSWORD = Credentials(
        email=os.getenv("TEST_CUSTOMER_EMAIL", "customer@hotelbooking.com"),
        password="",
    )


class SearchTestData:
    PRIMARY_CITY: str = os.getenv("TEST_SEARCH_CITY", "Hyderabad")
    SECONDARY_CITY: str = os.getenv("TEST_ALT_SEARCH_CITY", "Bengaluru")
    NON_EXISTENT_CITY: str = "AtlantisNonExistentCityXYZ"
    NO_RESULTS_MESSAGE: str = "No hotels matched your search criteria"


class BookingTestData:
    @staticmethod
    def valid_stay_dates(start_offset_days: int = 10, nights: int = 3) -> tuple[date, date]:
        check_in = date.today() + timedelta(days=start_offset_days)
        check_out = check_in + timedelta(days=nights)
        return check_in, check_out

    @staticmethod
    def invalid_stay_dates() -> tuple[date, date]:
        """Returns a check-out date earlier than check-in date for negative UI validation."""
        check_in = date.today() + timedelta(days=12)
        check_out = date.today() + timedelta(days=5)
        return check_in, check_out

    DEFAULT_ROOMS: int = 1
    DEFAULT_GUESTS: int = 2
    DATE_VALIDATION_ERROR: str = "Check-out date must be strictly after check-in date"
    AUTH_REQUIRED_WARNING: str = "You must be logged in to confirm your booking and pay advance"
    EXPECTED_CONFIRMED_STATUS: str = "CONFIRMED"
