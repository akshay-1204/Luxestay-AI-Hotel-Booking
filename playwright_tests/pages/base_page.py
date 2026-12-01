"""
Base Page Object containing shared explicit waits, resilient Streamlit interaction
helpers, and navigation assertion utilities.
"""
import re
from playwright.sync_api import Page, Locator, expect
from utils.config import TestConfig


class BasePage:
    def __init__(self, page: Page, base_url: str = TestConfig.BASE_URL):
        self.page = page
        self.base_url = base_url

    def wait_for_streamlit_ready(self, timeout: int = TestConfig.TIMEOUT_MS) -> None:
        """Waits for Streamlit view container mount and active rerun spinner completion."""
        self.page.locator('[data-testid="stAppViewContainer"]').wait_for(
            state="visible", timeout=timeout
        )
        status = self.page.locator('[data-testid="stStatusWidget"]')
        if status.count() > 0:
            try:
                status.first.wait_for(state="hidden", timeout=timeout)
            except Exception:
                pass

    def navigate_to(self, path: str = "") -> None:
        """Navigates to an application route relative to BASE_URL."""
        target = f"{self.base_url}/{path.lstrip('/')}" if path else self.base_url
        self.page.goto(target, wait_until="domcontentloaded")
        self.wait_for_streamlit_ready()

    def navigate_sidebar(self, link_pattern: str, fallback_path: str) -> None:
        """Clicks a visible Streamlit sidebar navigation link or falls back to direct URL."""
        sidebar_link = self.page.locator('[data-testid="stSidebarNav"]').get_by_role(
            "link", name=re.compile(link_pattern, re.IGNORECASE)
        )
        if sidebar_link.count() > 0 and sidebar_link.first.is_visible():
            sidebar_link.first.click()
            self.wait_for_streamlit_ready()
        else:
            self.navigate_to(fallback_path)

    def wait_visible(self, locator: Locator, timeout: int = TestConfig.TIMEOUT_MS) -> Locator:
        """Explicitly waits until a locator becomes visible and returns it."""
        locator.wait_for(state="visible", timeout=timeout)
        return locator

    def safe_click(self, locator: Locator, timeout: int = TestConfig.TIMEOUT_MS) -> None:
        """Waits for element visibility, scrolls into view, clicks, and waits for Streamlit."""
        locator.wait_for(state="visible", timeout=timeout)
        locator.scroll_into_view_if_needed()
        locator.click()
        self.wait_for_streamlit_ready(timeout=timeout)

    def safe_fill(self, locator: Locator, value: str, timeout: int = TestConfig.TIMEOUT_MS) -> None:
        """Waits for input visibility, scrolls into view, and fills value."""
        locator.wait_for(state="visible", timeout=timeout)
        locator.scroll_into_view_if_needed()
        locator.fill(value)

    def assert_url_contains(self, fragment: str, timeout: int = TestConfig.TIMEOUT_MS) -> None:
        """Asserts that the browser URL contains the expected page fragment."""
        expect(self.page).to_have_url(
            re.compile(re.escape(fragment), re.IGNORECASE), timeout=timeout
        )

    def assert_text_visible(self, pattern: str, timeout: int = TestConfig.TIMEOUT_MS) -> None:
        """Asserts that text matching the regex pattern is visible on the page."""
        expect(
            self.page.get_by_text(re.compile(pattern, re.IGNORECASE)).first
        ).to_be_visible(timeout=timeout)
