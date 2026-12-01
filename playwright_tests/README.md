# Playwright + Pytest UI Automation Framework

An industry-standard, end-to-end UI test automation framework for **LuxeStay AI — Hotel Booking & Management System**, built using **Python**, **Playwright**, **Pytest**, **pytest-html**, and the **Page Object Model (POM)**.

All tests interact exclusively with the live **Streamlit web UI** and do not modify backend source code, database schemas, or frontend application files.

---

## 📁 Framework Structure

```text
playwright_tests/
├── conftest.py                  # Reusable Pytest fixtures, HTML report setup & failure screenshot hook
├── pytest.ini                   # Pytest discovery, marker definitions & default CLI options
├── requirements.txt             # Playwright, Pytest, pytest-playwright, pytest-html
├── pages/                       # Page Object Model (POM) layer
│   ├── __init__.py
│   ├── base_page.py             # Shared explicit waits, resilient clicks/fills & navigation assertions
│   ├── login_page.py            # Home login tab, navbar session verification, logout & error alerts
│   ├── hotel_page.py            # Search Hotels, city filters, Hotel Details & room selection
│   └── booking_page.py          # Date selection, UI validation errors, payment & My Bookings history
├── test_data/                   # Test Data layer (decoupled from test logic & POM)
│   ├── __init__.py
│   └── test_data.py             # Auth credentials, search queries, valid/invalid stay date generators
├── tests/                       # Test Cases layer
│   ├── __init__.py
│   ├── test_login.py            # Positive & negative authentication tests
│   ├── test_search.py           # City search, empty results & page navigation tests
│   └── test_booking.py          # Date validation, auth guards, booking confirmation & history tests
├── utils/                       # Utilities layer
│   ├── __init__.py
│   ├── config.py                # Environment-driven URLs, timeouts & artifact paths
│   └── helpers.py               # Screenshot capture on failure & filename sanitization
├── reports/                     # Auto-generated self-contained HTML reports (test_report.html)
├── screenshots/                 # Auto-captured full-page failure screenshots (FAIL_*.png)
└── README.md
```

---

## 🧠 Testing Types Explained

### 1. Functional Testing (`-m functional`)
Verifies individual UI features, input validations, and business behaviors against expected requirements—such as validating login error alerts for empty fields, checking invalid date-range error messages (`check_out <= check_in`), verifying unauthenticated booking guards, and confirming live financial quote recalculation.

### 2. Smoke Testing (`-m smoke`)
A fast, critical-path subset executed before deeper testing or after deployments to confirm core system health and availability: valid customer login, invalid login rejection, city-based hotel search, date quote calculation, and end-to-end room booking.

### 3. Regression Testing (`-m regression`)
The comprehensive suite combining positive, negative, boundary, and UI-validation test cases across authentication, search, navigation, reservation, and history modules to ensure recent changes do not break existing functionality.

### 4. End-to-End (E2E) Testing (`-m e2e`)
Validates complete multi-page user journeys from start to finish through the browser UI: Customer Login → City Search → Property Details → Room Selection → Date Input → Payment Checkout → Voucher Confirmation → Booking History Validation (`My Bookings`).

---

## ⚙️ Prerequisites

Start the FastAPI backend and Streamlit frontend with seeded demo data before executing UI tests:

```powershell
# 1. Seed demo database (one-time)
cd backend
python -m app.seed
cd ..

# 2. Terminal 1 — Start FastAPI Backend
uvicorn backend.app.main:app --reload --port 8000

# 3. Terminal 2 — Start Streamlit Frontend
streamlit run frontend/app.py
```

---

## 📦 Installation

```powershell
.\venv\Scripts\activate
pip install -r playwright_tests/requirements.txt
playwright install chromium
```

---

## ▶️ Running Tests

### Run Full Regression Suite (Generates HTML Report Automatically)
```powershell
pytest playwright_tests
```
The self-contained HTML report is written automatically to `playwright_tests/reports/test_report.html`.

### Run Smoke Test Suite
```powershell
pytest playwright_tests -m smoke
```

### Run Functional Test Suite
```powershell
pytest playwright_tests -m functional
```

### Run End-to-End (E2E) Suite
```powershell
pytest playwright_tests -m e2e
```

### Run with Visible Browser (Headed Mode)
```powershell
pytest playwright_tests --headed
```

### Generate a Custom HTML Report Path
```powershell
pytest playwright_tests --html=playwright_tests/reports/custom_report.html --self-contained-html
```

### Run Individual Test Files
```powershell
pytest playwright_tests/tests/test_login.py
pytest playwright_tests/tests/test_search.py
pytest playwright_tests/tests/test_booking.py
```

---

## 📸 Failure Screenshots & HTML Reports

- **Failure Screenshots:** On any test failure (`setup` or `call`), `conftest.py` automatically saves a full-page PNG screenshot to `playwright_tests/screenshots/FAIL_<test_name>_<timestamp>.png`.
- **HTML Reports (`pytest-html`):** Self-contained reports in `playwright_tests/reports/test_report.html` automatically embed failure screenshots directly inside the expandable test log row.

---

## 🧪 Test Suite Coverage Summary

| File | Test Case | Markers | Scenario |
| :--- | :--- | :--- | :--- |
| `test_login.py` | `test_valid_login` | `smoke`, `regression`, `functional` | Valid customer login, navbar verification, and logout |
| `test_login.py` | `test_invalid_login` | `smoke`, `regression` | Invalid credentials trigger error alert & block login |
| `test_login.py` | `test_empty_username` | `regression`, `functional` | Empty email validation error |
| `test_login.py` | `test_empty_password` | `regression`, `functional` | Empty password validation error |
| `test_search.py` | `test_hotel_search_by_city` | `smoke`, `regression`, `functional` | Search `Hyderabad` & verify hotel cards |
| `test_search.py` | `test_hotel_search_alternate_city` | `regression`, `functional` | Filter `Bengaluru` & verify updated cards |
| `test_search.py` | `test_hotel_search_no_matching_results` | `regression`, `functional` | Unmatched city displays empty-state alert |
| `test_search.py` | `test_hotel_navigation_to_details_and_booking_page` | `regression`, `functional` | Verify Search → Details → Booking URL & content transitions |
| `test_booking.py` | `test_date_selection_updates_quote` | `smoke`, `regression`, `functional` | Valid dates update stay nights & financial summary |
| `test_booking.py` | `test_invalid_date_range_shows_validation_error` | `regression`, `functional` | `check_out <= check_in` displays UI error & hides payment |
| `test_booking.py` | `test_unauthenticated_booking_requires_login` | `regression`, `functional` | Guest booking shows login-required warning & hides payment |
| `test_booking.py` | `test_room_booking_confirmation_and_history_validation` | `smoke`, `regression`, `e2e` | Complete booking flow from search to `CONFIRMED` history card |
