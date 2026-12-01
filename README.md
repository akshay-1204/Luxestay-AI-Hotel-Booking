# 🏨 LuxeStay AI — Hotel Booking & Management System

An AI-powered, full-stack hotel booking and property management platform built with **FastAPI**, **PostgreSQL + SQLAlchemy 2.0**, **LangChain**, **LangGraph**, **NVIDIA NIM**, **Razorpay**, and **Streamlit**.

---

## ✨ Key Features

- **Multi-Turn AI Hotel Assistant (LangChain Tool Calling):** Understands conversational context across turns (dates, cities, hotel names), checks real-time room availability, calculates booking quotes, and answers cancellation/platform policy questions via RAG.
- **Human-in-the-Loop Booking Workflow (LangGraph):** Orchestrates intent classification, availability checks, quote preparation, and interactive approval checkpoints (`interrupt` / `Command(resume=...)`) before confirming reservations.
- **Read-Only SQL Database Analyst Agent:** Answers administrative and operational queries safely against the relational database.
- **20% Advance Payment Flow (Razorpay):** Calculates a configurable 20% advance payment and 80% check-in balance, creates Razorpay orders (in paise), and performs HMAC SHA-256 signature & webhook verification.
- **Role-Based Access Control (JWT + RBAC):** Dedicated portals and guarded endpoints for `CUSTOMER`, `HOTEL_OWNER`, and `ADMIN` roles.
- **RAG Policy Retrieval:** Document upload, chunking, embedding (`nvidia/nv-embedqa-e5-v5`), and vector similarity retrieval for hotel & platform policies.
- **Modern Streamlit UI:** Multi-page web application with curated property/room photography, split booking summaries, role dashboards, and multi-mode AI chat.

---

## 🛠️ Tech Stack

| Layer | Technologies |
| :--- | :--- |
| **Backend API** | FastAPI, Pydantic v2, Uvicorn |
| **Database & ORM** | PostgreSQL, SQLAlchemy 2.0, Psycopg 3 |
| **AI & Orchestration** | LangChain, LangGraph (`InMemorySaver`, HITL `interrupt`), NVIDIA NIM (`ChatNVIDIA` & Embeddings) |
| **Payments** | Razorpay SDK (HMAC SHA-256 Verification & Webhooks) |
| **Security** | JWT Authentication (`HS256`), Password Hashing (`bcrypt`), Role Guards |
| **Frontend** | Streamlit (Multi-page UI, Custom CSS Theme, REST API Client) |

---

## 📁 Project Structure

```text
hotel_booking_agent/
├── backend/
│   ├── app/
│   │   ├── main.py            # FastAPI application entrypoint & router registration
│   │   ├── config.py          # Pydantic BaseSettings (.env loader)
│   │   ├── database.py        # SQLAlchemy engine, SessionLocal, Base
│   │   ├── db.py              # Database session dependency (get_db)
│   │   ├── seed.py            # Idempotent schema reset & demo data seeder
│   │   ├── models/            # SQLAlchemy models (users, customers, hotel_owners, hotels,
│   │   │                      # rooms, bookings, payments, documents, policy_chunks,
│   │   │                      # platform_policies, audit_logs)
│   │   ├── schemas/           # Pydantic v2 request/response schemas
│   │   ├── routers/           # auth, hotels, rooms, bookings, payments, documents, assistant, admin
│   │   ├── security/          # Password hashing, JWT tokens, RBAC dependencies
│   │   ├── services/          # Business logic (quotes, bookings, payments, documents, audit)
│   │   ├── agents/            # Hotel Assistant Agent & Read-Only SQL Agent
│   │   ├── tools/             # Search, availability, pricing, and RAG policy tools
│   │   ├── workflow/          # LangGraph StateGraph with HITL booking approval
│   │   ├── rag/               # Document loader, text splitter, embeddings, vector store, retrieval
│   │   └── payments/          # Razorpay order creation & signature verification
│   ├── tests/                 # Automated API & workflow test suite
│   ├── uploads/               # Uploaded policy documents (ignored by Git)
│   └── requirements.txt       # Backend dependencies
├── frontend/
│   ├── app.py                 # Home page, featured properties, login/registration
│   ├── components/            # navbar.py, hotel_card.py, booking_summary.py
│   ├── pages/                 # Search, Hotel Details, Booking, Payment, My Bookings,
│   │                          # Customer/Owner/Admin Dashboards, AI Assistant
│   ├── utils/                 # api_client.py, session.py, images.py, theme.py
│   └── requirements.txt       # Frontend dependencies
├── docs/
│   └── architecture.md        # System architecture diagram & component breakdown
├── .env.example               # Environment variable template
├── .gitignore                 # Excludes .env, venv, __pycache__, uploads
└── README.md
```

---

## 🚀 Quickstart

### 1. Clone & Create Virtual Environment

```bash
git clone <your-repo-url>
cd hotel_booking_agent

python -m venv venv
# Windows PowerShell:
.\venv\Scripts\activate
# Linux/macOS:
# source venv/bin/activate
```

### 2. Install Dependencies

```bash
pip install -r backend/requirements.txt
pip install -r frontend/requirements.txt
```

### 3. Configure Environment Variables

```bash
cp .env.example .env
```

Update `.env` with your local credentials:
- `DATABASE_URL` — PostgreSQL connection string
- `NVIDIA_API_KEY` — NVIDIA NIM API key (for LLM & Embeddings)
- `SECRET_KEY` — Strong random JWT signing secret
- `RAZORPAY_KEY_ID`, `RAZORPAY_KEY_SECRET`, `RAZORPAY_WEBHOOK_SECRET` — Razorpay test keys (runs in simulated mode if omitted)

### 4. Seed the Database

```bash
cd backend
python -m app.seed
cd ..
```

**Seeded Demo Accounts:**
- **Customer:** `customer@hotelbooking.com` / `customer123`
- **Hotel Owner:** `owner@hotelbooking.com` / `owner123`
- **Admin:** `admin@hotelbooking.com` / `admin123`

### 5. Run the Backend & Frontend

**Terminal 1 — FastAPI Backend:**
```bash
uvicorn backend.app.main:app --reload --port 8000
```
- Swagger UI: **http://127.0.0.1:8000/docs**

**Terminal 2 — Streamlit Frontend:**
```bash
streamlit run frontend/app.py
```
- Web UI: **http://localhost:8501**

---

## 🧪 Running Automated Tests

The test suite uses an isolated in-memory SQLite database so it runs without needing an active PostgreSQL or external LLM connection:

```powershell
# Windows PowerShell
$env:PYTHONPATH='backend'; python -m unittest backend/tests/test_suite.py
```

```bash
# Linux/macOS
PYTHONPATH=backend python -m unittest backend/tests/test_suite.py
```

---

## 📐 System Architecture

See [docs/architecture.md](docs/architecture.md) for the full Mermaid architecture diagram and layer breakdown.
