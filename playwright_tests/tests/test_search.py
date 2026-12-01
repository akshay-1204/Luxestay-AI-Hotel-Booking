"""
UI automation tests for Hotel Search, Filtering & Multi-Page Navigation on LuxeStay AI.
"""
import pytest
from test_data.test_data import SearchTestData


@pytest.mark.smoke
@pytest.mark.regression
@pytest.mark.functional
def test_hotel_search_by_city(login_page, hotel_page):
    """Positive: Verify navigation to Search Hotels and filtering by primary city."""
    login_page.open()
    hotel_page.open_search_page()
    hotel_page.assert_url_contains("Search_Hotels")

    hotel_page.search_by_city(SearchTestData.PRIMARY_CITY)

    count_text = hotel_page.get_matching_count_text()
    assert "Showing 0 Matching Properties" not in count_text
    assert hotel_page.get_hotel_buttons_count() >= 1
    assert hotel_page.page_contains_text(SearchTestData.PRIMARY_CITY)


@pytest.mark.regression
@pytest.mark.functional
def test_hotel_search_alternate_city(login_page, hotel_page):
    """Positive: Verify filtering by alternate city updates matching hotel cards."""
    login_page.open()
    hotel_page.open_search_page()

    hotel_page.search_by_city(SearchTestData.SECONDARY_CITY)

    assert hotel_page.get_hotel_buttons_count() >= 1
    assert hotel_page.page_contains_text(SearchTestData.SECONDARY_CITY)


@pytest.mark.regression
@pytest.mark.functional
def test_hotel_search_no_matching_results(login_page, hotel_page):
    """Negative: Verify unmatched city filter displays 0 cards and empty-state notice."""
    login_page.open()
    hotel_page.open_search_page()

    hotel_page.search_by_city(SearchTestData.NON_EXISTENT_CITY)

    assert hotel_page.get_hotel_buttons_count() == 0
    assert hotel_page.has_no_results_message()
    assert hotel_page.page_contains_text(SearchTestData.NO_RESULTS_MESSAGE)


@pytest.mark.regression
@pytest.mark.functional
def test_hotel_navigation_to_details_and_booking_page(login_page, hotel_page):
    """Navigation: Verify Search -> Hotel Details -> Booking page transitions via UI."""
    login_page.open()
    hotel_page.open_search_page()
    hotel_page.search_by_city(SearchTestData.PRIMARY_CITY)

    hotel_page.select_first_hotel()
    hotel_page.assert_url_contains("Hotel_Details")
    hotel_page.assert_text_visible(r"About the Property")

    hotel_page.reserve_first_available_room()
    hotel_page.assert_url_contains("Booking")
    hotel_page.assert_text_visible(r"Reservation Details")
