# FastAPI + React (TypeScript) Starter

A minimal full-stack scaffold:

- **backend/** — Python FastAPI, with CORS configured for the frontend dev server
- **frontend/** — React + TypeScript, built with Vite

## Quick start

**1. Backend**

```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

**2. Frontend** (in a second terminal)

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173 — the page calls the backend's `/api/health`
endpoint and shows the result, confirming the two sides are wired up
correctly. API docs are at http://localhost:8000/docs.

## Next steps

- Add real routes/models in `backend/app/main.py` (split into
  `app/routers/` as it grows)
- Add a database (SQLite/PostgreSQL via SQLAlchemy, or your ORM of choice)
- Add routing on the frontend (e.g. `react-router-dom`) as you add pages
- Add auth if needed (e.g. JWT via `fastapi-users` or a custom flow)
