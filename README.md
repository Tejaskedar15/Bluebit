# Senate Bot Administrator

Autonomous Digital Governance ChatOps Platform — an AI-powered conversational web app for government services.

## Features

- **Business permit application** — Apply via chat (business name, owner, type, address, documents); get an Application ID.
- **Application status** — Check status by Application ID (Submitted / Under Review / Approved / Rejected).
- **Government scheme information** — Query schemes (e.g. small business, startup, agriculture); see description, eligibility, benefits.
- **Eligibility check** — Answer a few questions to see if you qualify for a scheme.

## Tech stack

- **Frontend:** React 18, Vite, Tailwind CSS — chat UI with quick reply buttons.
- **Backend:** FastAPI, SQLAlchemy, SQLite (or PostgreSQL via `DATABASE_URL`).
- **Deployment:** Docker optional; run backend + frontend locally or behind a reverse proxy.

## Quick start

### 1. Backend

```bash
cd backend
python -m venv venv
venv\Scripts\activate   # Windows
# source venv/bin/activate  # macOS/Linux
pip install -r requirements.txt
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

API docs: http://localhost:8000/docs

### 2. Frontend

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173 — the dev server proxies `/api` to the backend.

### 3. Docker (optional)

```bash
docker-compose up --build
```

- Backend: http://localhost:8000  
- Frontend (production build served): http://localhost:3000 (after build completes)

## Environment

| Variable        | Description                    | Default                    |
|----------------|--------------------------------|----------------------------|
| `DATABASE_URL` | Database connection string     | `sqlite:///./senate_bot.db` |

## Project layout

```
backend/
  main.py           # FastAPI app, CORS, lifespan (DB + seed)
  database.py      # SQLAlchemy engine, session
  models.py        # BusinessPermitApplication, GovernmentScheme, ChatSession
  schemas.py       # Pydantic request/response
  intent.py        # Intent detection (rules), slot labels
  chat_service.py  # Conversation flow, session context, permit/scheme/eligibility
  permit_service.py
  eligibility.py
  seed_schemes.py
  routers/        # /api/chat, /api/schemes, /api/permits
frontend/
  src/
    App.jsx        # Chat state, send message, quick replies
    components/    # ChatMessage, QuickReplies, ChatInput
```

## Conversation examples

- *"Hello"* → Welcome and quick reply menu.
- *"I want to apply for a business permit"* → Bot asks for business name, owner, type, address, documents; then submits and returns Application ID.
- *"Check my application status"* → Bot asks for Application ID; returns status.
- *"What schemes are available for small businesses?"* → Lists matching schemes with eligibility and benefits.
- *"Am I eligible for the Startup Support Scheme?"* → Asks age, business type, income, location; then says eligible or not with reason.
