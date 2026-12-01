"""
Pytest configuration, reusable fixtures, HTML report configuration,
and automatic screenshot-on-failure hook for LuxeStay AI UI automation.
"""
import sys
from pathlib import Path
import pytest
from playwright.sync_api import sync_playwright

_TESTS_ROOT = Path(__file__).resolve().parent
if str(_TESTS_ROOT) not in sys.path:
    sys.path.insert(0, str(_TESTS_ROOT))

from utils.config import TestConfig
from utils.helpers import ensure_artifact_dirs, capture_failure_screenshot
from test_data.test_data import AuthTestData
from pages.login_page import LoginPage
from pages.hotel_page import HotelPage
from pages.booking_page import BookingPage


def pytest_configure(config):
    """Ensures artifact directories exist and configures default pytest-html report path."""
    ensure_artifact_dirs()
    if hasattr(config.option, "htmlpath") and not config.option.htmlpath:
        config.option.htmlpath = str(TestConfig.DEFAULT_HTML_REPORT)
    if hasattr(config.option, "self_contained_html"):
        config.option.self_contained_html = True


@pytest.hookimpl(hookwrapper=True, tryfirst=True)
def pytest_runtest_makereport(item, call):
    """Captures a full-page screenshot on test failure and attaches it to pytest-html."""
    outcome = yield
    report = outcome.get_result()

    if report.when in ("setup", "call") and report.failed:
        page = (
            item.funcargs.get("page")
            or item.funcargs.get("authenticated_page")
        )
        if page is None:
            for arg_name in ("login_page", "hotel_page", "booking_page"):
                po = item.funcargs.get(arg_name)
                if po is not None and hasattr(po, "page"):
                    page = po.page
                    break
        if page is not None:
            try:
                screenshot_path = capture_failure_screenshot(page, item.name)
                if item.config.pluginmanager.hasplugin("html"):
                    import pytest_html
                    extras = getattr(report, "extras", [])
                    extras.append(pytest_html.extras.image(str(screenshot_path)))
                    report.extras = extras
            except Exception:
                pass


@pytest.fixture(scope="session")
def pw_browser(request):
    """Launches a Chromium browser instance for the entire test session."""
    try:
        headed = bool(request.config.getoption("--headed"))
    except Exception:
        headed = False

    headless = False if headed else TestConfig.HEADLESS

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=headless, slow_mo=TestConfig.SLOW_MO)
        yield browser
        browser.close()


@pytest.fixture(scope="function")
def page(pw_browser):
    """Provides a fresh, isolated browser context and page per test case."""
    context = pw_browser.new_context(viewport={"width": 1440, "height": 900})
    new_page = context.new_page()
    new_page.set_default_timeout(TestConfig.TIMEOUT_MS)
    yield new_page
    context.close()


@pytest.fixture(scope="function")
def authenticated_page(page):
    """Logs in through the UI using valid customer credentials and yields the page."""
    login = LoginPage(page)
    login.open()
    login.ensure_logged_out()
    login.login(AuthTestData.VALID_CUSTOMER.email, AuthTestData.VALID_CUSTOMER.password)
    assert login.is_logged_in(expected_email=AuthTestData.VALID_CUSTOMER.email), (
        "Precondition failed: could not log in via UI with valid customer credentials."
    )
    return page


@pytest.fixture(scope="function")
def login_page(page) -> LoginPage:
    """Reusable LoginPage Page Object bound to an isolated page."""
    return LoginPage(page)


@pytest.fixture(scope="function")
def hotel_page(page) -> HotelPage:
    """Reusable HotelPage Page Object bound to an isolated page."""
    return HotelPage(page)


@pytest.fixture(scope="function")
def booking_page(authenticated_page) -> BookingPage:
    """Reusable BookingPage Page Object bound to an authenticated customer session."""
    return BookingPage(authenticated_page)
