"""
UI automation tests for Authentication & Login Flows on LuxeStay AI.
Covers positive & negative login scenarios, error messages, and UI session state.
"""
import pytest
from test_data.test_data import AuthTestData


@pytest.mark.smoke
@pytest.mark.regression
@pytest.mark.functional
def test_valid_login(login_page):
    """Positive: Verify customer login with valid credentials and navbar logout state."""
    login_page.open()
    login_page.ensure_logged_out()

    login_page.login(AuthTestData.VALID_CUSTOMER.email, AuthTestData.VALID_CUSTOMER.password)

    assert login_page.is_logged_in(expected_email=AuthTestData.VALID_CUSTOMER.email)
    assert not login_page.is_login_form_visible()

    # Verify logout resets UI back to guest login form
    login_page.logout()
    assert not login_page.is_logged_in()
    assert login_page.is_login_form_visible()


@pytest.mark.smoke
@pytest.mark.regression
def test_invalid_login(login_page):
    """Negative: Verify invalid credentials display an authentication error alert."""
    login_page.open()
    login_page.ensure_logged_out()

    login_page.login(AuthTestData.INVALID_USER.email, AuthTestData.INVALID_USER.password)

    assert not login_page.is_logged_in()
    error_text = login_page.get_error_alert_text()
    assert any(
        token in error_text.lower()
        for token in ("invalid", "401", "error", "credentials")
    ), f"Unexpected error alert text: {error_text}"


@pytest.mark.regression
@pytest.mark.functional
def test_empty_username(login_page):
    """Negative UI Validation: Submitting empty email rejects login and shows error."""
    login_page.open()
    login_page.ensure_logged_out()

    login_page.login(AuthTestData.EMPTY_USERNAME.email, AuthTestData.EMPTY_USERNAME.password)

    assert not login_page.is_logged_in()
    error_text = login_page.get_error_alert_text()
    assert any(
        token in error_text.lower()
        for token in ("error", "422", "401", "at least", "invalid", "email")
    ), f"Expected validation/auth error for empty email, got: {error_text}"


@pytest.mark.regression
@pytest.mark.functional
def test_empty_password(login_page):
    """Negative UI Validation: Submitting empty password rejects login and shows error."""
    login_page.open()
    login_page.ensure_logged_out()

    login_page.login(AuthTestData.EMPTY_PASSWORD.email, AuthTestData.EMPTY_PASSWORD.password)

    assert not login_page.is_logged_in()
    error_text = login_page.get_error_alert_text()
    assert any(
        token in error_text.lower()
        for token in ("error", "422", "401", "invalid", "password")
    ), f"Expected validation/auth error for empty password, got: {error_text}"
