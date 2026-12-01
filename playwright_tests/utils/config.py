"""
Centralized configuration for Playwright UI automation tests.
Values can be overridden via environment variables without modifying code.
"""
import os
from pathlib import Path

TESTS_ROOT: Path = Path(__file__).resolve().parent.parent


class TestConfig:
    BASE_URL: str = os.getenv("PLAYWRIGHT_BASE_URL", "http://localhost:8501").rstrip("/")

    # Browser execution settings
    HEADLESS: bool = os.getenv("PLAYWRIGHT_HEADLESS", "true").lower() == "true"
    SLOW_MO: int = int(os.getenv("PLAYWRIGHT_SLOW_MO", "0"))
    TIMEOUT_MS: int = int(os.getenv("PLAYWRIGHT_TIMEOUT_MS", "20000"))

    # Artifact paths
    SCREENSHOTS_DIR: Path = TESTS_ROOT / "screenshots"
    REPORTS_DIR: Path = TESTS_ROOT / "reports"
    DEFAULT_HTML_REPORT: Path = REPORTS_DIR / "test_report.html"
