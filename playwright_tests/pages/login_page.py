"""
Page Object for LuxeStay AI Home / Member Login & Navbar Session Controls.
Interacts strictly through the Streamlit UI.
"""
import re
from playwright.sync_api import Locator, expect
from pages.base_page import BasePage
from utils.config import TestConfig


class LoginPage(BasePage):
    def open(self) -> None:
        """Navigates to the Home page and waits for Streamlit UI hydration."""
        self.navigate_to("")

    def ensure_logged_out(self) -> None:
        """Logs out via the navbar Logout button if a user session is active."""
        logout_btn = self.page.get_by_role("button", name="Logout")
        if logout_btn.count() > 0 and logout_btn.first.is_visible():
            self.safe_click(logout_btn.first)
        self.wait_visible(self.page.get_by_text("Member Access & Guest Services"))

    def logout(self) -> None:
        """Clicks the navbar Logout button and verifies the guest login panel returns."""
        logout_btn = self.page.get_by_role("button", name="Logout").first
        self.safe_click(logout_btn)
        self.wait_visible(self.page.get_by_text("Member Access & Guest Services"))

    def _active_login_panel(self) -> Locator:
        """Selects the Existing Member Login tab and returns its visible tabpanel locator."""
        login_tab = self.page.get_by_role(
            "tab", name=re.compile(r"Existing Member Login", re.IGNORECASE)
        )
        self.wait_visible(login_tab)
        login_tab.scroll_into_view_if_needed()
        login_tab.click()
        panel = self.page.locator('[role="tabpanel"]:visible').first
        return self.wait_visible(panel)

    def login(self, email: str, password: str) -> None:
        """Performs a complete UI login flow inside the Existing Member Login tab."""
        panel = self._active_login_panel()
        email_input = panel.get_by_label("Email Address:")
        password_input = panel.get_by_label("Password:")
        sign_in_btn = panel.get_by_role(
            "button", name=re.compile(r"Sign In", re.IGNORECASE)
        )

        self.safe_fill(email_input, email)
        self.safe_fill(password_input, password)
        self.safe_click(sign_in_btn)

    def is_logged_in(self, expected_email: str | None = None) -> bool:
        """Checks whether the authenticated navbar state is rendered."""
        logout_btn = self.page.get_by_role("button", name="Logout")
        try:
            self.wait_visible(logout_btn.first)
        except Exception:
            return False

        if expected_email:
            expect(self.page.get_by_text(expected_email).first).to_be_visible(
                timeout=TestConfig.TIMEOUT_MS
            )
        return True

    def is_login_form_visible(self) -> bool:
        """Verifies the guest login section is displayed."""
        return self.page.get_by_text("Member Access & Guest Services").is_visible()

    def get_error_alert_text(self) -> str:
        """Waits for and returns the error alert displayed by Streamlit on login failure."""
        alert = self.page.locator('[data-testid="stAlert"]').filter(
            has_text=re.compile(
                r"(Error|Invalid|credentials|required|401|422|field|at least)",
                re.IGNORECASE,
            )
        ).first
        self.wait_visible(alert)
        return alert.inner_text()
