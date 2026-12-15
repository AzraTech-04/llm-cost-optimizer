# LLM Cost Optimizer

A minimal full-stack starter with a React + TypeScript + Vite frontend and a Python + FastAPI backend. Supabase PostgreSQL is reserved for future work; no database, AI provider, or cost engine is connected yet.

## Requirements

- Node.js 20.19+ or 22.12+
- Python 3.10+

## Backend

```powershell
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1
Copy-Item .env.example .env
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload --port 8000
```

The API health check is at <http://localhost:8000/health>; interactive API docs are at <http://localhost:8000/docs>.

## Frontend

In a second terminal:

```powershell
cd frontend
Copy-Item .env.example .env
npm install
npm run dev
```

Open <http://localhost:5173>. The Vite development server proxies `/api` requests to `http://localhost:8000`; the browser calls `/api/health` and does not receive backend secrets. Set `VITE_API_BASE_URL` only to a public API base URL if you need to override the relative `/api` path. Never put credentials or server-only configuration in `VITE_*` variables.

## Quality checks

Frontend checks (run from `frontend/`):

```powershell
npm run lint
npm run typecheck
npm test
npm run build
```

Backend checks (run from `backend/`):

```powershell
python -m pip install -r requirements-dev.txt
python -m ruff check .
python -m mypy app
python -m pytest
```

## Configuration

Copy each `.env.example` to `.env` for local overrides. Backend settings stay server-side. Supabase URL and keys are intentionally not required until database integration is implemented; service role keys must never be added to frontend environment variables.
