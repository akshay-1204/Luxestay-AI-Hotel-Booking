"""
Utility helpers for screenshot capture, artifact directories, and test naming.
"""
import re
from datetime import datetime
from pathlib import Path
from playwright.sync_api import Page
from utils.config import TestConfig


def ensure_artifact_dirs() -> None:
    """Creates screenshots and reports output directories if they do not exist."""
    TestConfig.SCREENSHOTS_DIR.mkdir(parents=True, exist_ok=True)
    TestConfig.REPORTS_DIR.mkdir(parents=True, exist_ok=True)


def sanitize_filename(name: str) -> str:
    """Converts a pytest node/test name into a filesystem-safe filename."""
    return re.sub(r"[^A-Za-z0-9_.-]+", "_", name).strip("_")


def capture_failure_screenshot(page: Page, test_name: str) -> Path:
    """Captures a full-page PNG screenshot on test failure and returns its path."""
    ensure_artifact_dirs()
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_name = sanitize_filename(test_name)
    file_path = TestConfig.SCREENSHOTS_DIR / f"FAIL_{safe_name}_{timestamp}.png"
    page.screenshot(path=str(file_path), full_page=True)
    return file_path
