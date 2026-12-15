# LLM Cost Optimizer

TokenWise is a full-stack LLM workload optimizer with a React + TypeScript + Vite frontend and a Python + FastAPI backend. The backend exposes a source-attributed model catalogue, deterministic optimization endpoint, and optional plain-English workload extraction. Supabase PostgreSQL is used for persistent intake budget and rate-limit controls.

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

To enable report storage and lead capture, configure backend-only `DATABASE_URL` in `backend/.env` with a Supabase PostgreSQL connection string. Apply migrations `001_intake_budget.sql`, `002_reports_and_leads.sql`, and `003_lead_capture.sql` in order. Database connections require TLS certificate verification. Add `OPENAI_API_KEY` and `INTAKE_RATE_LIMIT_SECRET` to enable workload extraction. Set `RESEND_API_KEY`, `RESEND_FROM_EMAIL`, and `PUBLIC_APP_URL` to email report links and render absolute public report metadata; use the public site origin for `PUBLIC_APP_URL`. The sender address must use a verified Resend domain. The backend calls Resend's [`POST /emails` API](https://resend.com/docs/api-reference/emails/send-email). Lead requests remain stored if email delivery is unavailable. Never put these values in frontend `VITE_*` variables.

## Frontend

In a second terminal:

```powershell
cd frontend
Copy-Item .env.example .env
npm install
npm run dev
```

Open <http://localhost:5173>. The Vite development server proxies `/api` requests and `/report/:id` to `http://localhost:8000`; the browser calls `/api/health` and does not receive backend secrets. Set `VITE_API_BASE_URL` only to a public API base URL if you need to override the relative `/api` path. Never put credentials or server-only configuration in `VITE_*` variables.

## Public report deployment

Saved reports are publicly viewable at `/report/:id`; older `/reports/:id` links redirect to the canonical URL. FastAPI serves the initial HTML with report-specific Open Graph and Twitter Card metadata, and `/api/v1/reports/:id/og.png` generates the branded preview image. Set backend `PUBLIC_APP_URL` to the HTTPS public origin. In production, route `/report/*`, `/reports/*`, and `/api/*` to FastAPI, and serve the Vite build's `/assets/*` files from the same public origin. Configure the production web server to forward unknown `/report/*` paths to FastAPI so social crawlers receive the server-rendered metadata. The report API and preview image use report data only; contact details remain in the separate lead store.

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

Copy each `.env.example` to `.env` for local overrides. Backend settings stay server-side. Saving or opening reports requires a configured Postgres connection. Plain-English intake additionally requires an OpenAI key and rate-limit secret; without these, manual workload entry remains available. Database credentials and provider keys must never be added to frontend environment variables.
