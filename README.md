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

## Production deployment (Render API + Vercel frontend)

The repository includes a Render Blueprint in `render.yaml` and Vercel routing rules in `frontend/vercel.json`. Deploy the API to Render first, then deploy `frontend/` as a Vercel project. The Vercel rewrites send `/api/*`, `/report/*`, and `/reports/*` to the Render API while the final SPA rewrite sends other page paths to `index.html`. Report pages therefore keep FastAPI's server-generated social metadata, while their JavaScript and CSS assets load from Vercel. The browser calls the same-origin `/api` path through Vercel, so this arrangement does not require permissive cross-origin access.

### Vercel dashboard settings

- **Framework Preset:** Vite
- **Root Directory:** `frontend`
- **Build Command:** `npm run build`
- **Output Directory:** `dist`
- **Install Command:** `npm install`
- **Production Environment Variable:** `VITE_API_BASE_URL=/api`

No secret belongs in a Vercel `VITE_*` variable. `VITE_API_BASE_URL` is a public path only. The Vercel rewrites currently target `https://tokenwise-api.onrender.com`, matching the Render service name in `render.yaml`; if Render assigns a different public hostname, update all four Render destinations in `vercel.json` before deploying Vercel.

After Vercel assigns the production domain, set Render's `PUBLIC_APP_URL` to that HTTPS origin (for example, `https://your-project.vercel.app`, or your verified custom domain). This is required for canonical report URLs, social metadata, and asset links in the server-rendered HTML. Add any production custom domain in Vercel and keep Render's `PUBLIC_APP_URL` aligned with the canonical domain. The browser and crawlers should use HTTPS; Vercel provides HTTPS for its domains and custom domains after DNS/TLS setup.

### Production verification status (2026-12-18)

The expected Render URL `https://tokenwise-api.onrender.com/health` returned HTTP 503 twice during public checks (Render's application-loading page, not the FastAPI health JSON). `https://tokenwise.vercel.app/` returned HTTP 200 but serves an unrelated cryptocurrency dashboard, not this repository's frontend. The repository has no GitHub deployment records, so neither URL is confirmed as a deployment of this project. Do not publish or use `tokenwise.vercel.app` as the TokenWise production URL. Production verification is blocked pending the actual Vercel and Render URLs and healthy services. Detailed results are recorded in `TESTS.md`.

### Local frontend development

Copy `frontend/.env.example` to `frontend/.env`. `VITE_API_BASE_URL` stays `/api`; set `API_PROXY_TARGET` to the backend URL used by the Vite development proxy. This proxy setting is development-only and is not embedded in the production browser bundle.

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
