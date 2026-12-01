"""
UI automation tests for Date Selection, UI Validations, Room Booking,
Booking Confirmation, and Booking History Validation on LuxeStay AI.
"""
import pytest
from pages.hotel_page import HotelPage
from pages.booking_page import BookingPage
from test_data.test_data import SearchTestData, BookingTestData


@pytest.mark.smoke
@pytest.mark.regression
@pytest.mark.functional
def test_date_selection_updates_quote(authenticated_page, booking_page):
    """Positive: Selecting valid dates updates stay nights and financial summary."""
    hotel_page = HotelPage(authenticated_page)
    hotel_page.open_search_page()
    hotel_page.search_by_city(SearchTestData.PRIMARY_CITY)
    hotel_page.select_first_hotel()
    hotel_page.reserve_first_available_room()

    check_in, check_out = BookingTestData.valid_stay_dates(start_offset_days=10, nights=3)
    booking_page.select_dates(check_in, check_out)

    summary_text = booking_page.get_financial_summary_text()
    assert "3 night(s)" in summary_text, (
        f"Expected 3 night(s) in financial summary after date selection, got: {summary_text}"
    )
    assert "Total Stay Amount:" in summary_text
    assert "Advance Due Now" in summary_text


@pytest.mark.regression
@pytest.mark.functional
def test_invalid_date_range_shows_validation_error(authenticated_page, booking_page):
    """Negative UI Validation: Check-out <= Check-in shows error and blocks payment."""
    hotel_page = HotelPage(authenticated_page)
    hotel_page.open_search_page()
    hotel_page.search_by_city(SearchTestData.PRIMARY_CITY)
    hotel_page.select_first_hotel()
    hotel_page.reserve_first_available_room()

    check_in, check_out = BookingTestData.invalid_stay_dates()
    booking_page.select_dates(check_in, check_out)

    error_text = booking_page.get_date_validation_error_text()
    assert BookingTestData.DATE_VALIDATION_ERROR.lower() in error_text.lower()
    assert not booking_page.is_proceed_to_payment_visible()


@pytest.mark.regression
@pytest.mark.functional
def test_unauthenticated_booking_requires_login(login_page, hotel_page):
    """Negative Auth Guard: Guest user cannot proceed to payment without signing in."""
    login_page.open()
    login_page.ensure_logged_out()

    hotel_page.open_search_page()
    hotel_page.search_by_city(SearchTestData.PRIMARY_CITY)
    hotel_page.select_first_hotel()
    hotel_page.reserve_first_available_room()

    booking_page = BookingPage(login_page.page)
    warning_text = booking_page.get_auth_required_warning_text()
    assert BookingTestData.AUTH_REQUIRED_WARNING.lower() in warning_text.lower()
    assert not booking_page.is_proceed_to_payment_visible()


@pytest.mark.smoke
@pytest.mark.regression
@pytest.mark.e2e
def test_room_booking_confirmation_and_history_validation(authenticated_page, booking_page):
    """
    End-to-End UI Journey:
    1. Authenticated customer searches city & opens hotel details
    2. Selects a room category and navigates to Booking page
    3. Selects valid Check-In/Check-Out dates & room/guest counts
    4. Proceeds to Payment checkout and captures Booking Reference ID
    5. Completes advance payment and verifies Booking Confirmation voucher
    6. Navigates to My Bookings and validates booking history entry & CONFIRMED status
    """
    hotel_page = HotelPage(authenticated_page)
    hotel_page.open_search_page()
    hotel_page.search_by_city(SearchTestData.PRIMARY_CITY)
    hotel_page.select_first_hotel()
    hotel_page.reserve_first_available_room()

    check_in, check_out = BookingTestData.valid_stay_dates(start_offset_days=15, nights=2)
    booking_page.select_dates(check_in, check_out)
    booking_page.set_rooms_and_guests(
        rooms=BookingTestData.DEFAULT_ROOMS,
        guests=BookingTestData.DEFAULT_GUESTS,
    )

    summary_text = booking_page.get_financial_summary_text()
    assert "2 night(s)" in summary_text

    booking_page.proceed_to_payment()
    booking_id = booking_page.get_booking_reference_id()

    voucher_text = booking_page.complete_payment_and_confirm()
    assert f"#{booking_id}" in voucher_text
    assert BookingTestData.EXPECTED_CONFIRMED_STATUS in voucher_text.upper()

    booking_page.navigate_to_my_bookings()
    history_card_text = booking_page.get_booking_card_text(booking_id)

    assert f"Booking #{booking_id}" in history_card_text
    assert BookingTestData.EXPECTED_CONFIRMED_STATUS in history_card_text.upper()
    assert str(check_in) in history_card_text
    assert str(check_out) in history_card_text
