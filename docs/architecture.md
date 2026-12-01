# System Architecture

The following diagram illustrates the high-level architecture of the AI-powered Hotel Booking and Management System, representing the communication flow between the User, Streamlit Frontend, FastAPI Backend, AI Agents, LLM, and PostgreSQL Database.

```mermaid
flowchart TD

User[User / Customer / Owner / Admin]

subgraph Frontend [Streamlit Frontend]
    UI[Web UI Pages & Components]
    Client[API Client]
end

subgraph Backend [FastAPI Backend]
    API[FastAPI Routers]
    Security[Security & RBAC]
    Services[Business Services]
    Agent[Hotel & SQL Agents]
    Workflow[LangGraph Workflow]
    Tools[Agent & Policy Tools]
    RAG[RAG Retrieval Pipeline]
    Gateway[Razorpay Payment Gateway]
end

subgraph AI [AI Layer]
    LLM[NVIDIA NIM LLM & Embeddings]
end

subgraph Database [Database Layer]
    DB[(PostgreSQL Database)]
end

User --> UI
UI --> Client
Client --> API
API --> Security
Security --> Services
Services --> DB

API --> Workflow
Workflow --> Agent
Agent --> LLM
Agent --> Tools
Tools --> RAG
Tools --> DB
Services --> Gateway
Gateway --> DB
DB --> Services
Services --> API
API --> Client
Client --> UI
UI --> User
```

## Architectural Components

1. **Frontend (Streamlit)**:
   - Provides user interfaces for Customers, Hotel Owners, and Administrators.
   - Communicates strictly with FastAPI through HTTP REST APIs using JWT Bearer authentication.
   - No direct database access from the frontend.

2. **Backend (FastAPI)**:
   - Modular REST API endpoints organized by domain (`auth`, `hotels`, `rooms`, `bookings`, `payments`, `documents`, `assistant`, `admin`).
   - JWT-based authentication with role-based access control (RBAC).
   - Domain business services handling quotes, availability calculations, and payment verification.

3. **AI Layer (LangChain & LangGraph)**:
   - **Hotel Information Agent**: Natural-language hotel search and room availability queries.
   - **SQL Database Agent**: Read-only validated queries for booking statistics and customer history.
   - **LangGraph Workflow**: Coordinates multi-step booking, 20% advance payment validation, and human-in-the-loop cancellation approvals.
   - **RAG & Policy Tools**: Ingests hotel documents and platform policies for contextual policy answers.

4. **Payment Gateway (Razorpay)**:
   - Advance payment collection (20% configurable advance).
   - Backend HMAC SHA-256 signature verification and webhook processing.

5. **Database (PostgreSQL + SQLAlchemy 2.0)**:
   - Relational schema storing users, customers, hotel owners, hotels, room inventories, bookings, payments, and policy chunks.

