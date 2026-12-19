# TokenWise

TokenWise is a preview application for estimating monthly LLM workload spend and comparing supported cost scenarios. Users enter workload volume, token averages, provider/model, task and quality preference, then receive deterministic cost estimates based on the backend model registry. Optional AI intake turns a plain-English description into editable workload drafts. It does not connect to provider accounts, execute model traffic, or select routing candidates without verified task-quality evidence.

## Requirements

- Node.js 20.19+ or 22.12+
- Python 3.10+
- PostgreSQL/Supabase only for saved reports, lead capture, shared rate limits, and AI intake budget controls

## Run locally

Backend, in one PowerShell terminal:

```powershell
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1
Copy-Item .env.example .env
python -m pip install -r requirements-dev.txt
python -m uvicorn app.main:app --reload --port 8000
```

Frontend, in a second terminal:

```powershell
cd frontend
Copy-Item .env.example .env
npm ci
npm run dev
```

Open <http://localhost:5173>. The API is at <http://localhost:8000>, health at `/health`, and interactive API docs at `/docs`. The Vite server proxies browser `/api` and report routes to the local API.

## Environment variables

Copy the example files; keep real secrets in ignored local `.env` files or the hosting provider's secret settings. Never place credentials in `VITE_*` values.

| Variable | Location | Purpose / default |
| --- | --- | --- |
| `APP_ENV` | Backend | `development`; set `production` on Render. |
| `API_PREFIX` | Backend | API prefix, default `/api`. |
| `DATABASE_URL` | Backend | PostgreSQL TLS connection; needed for reports, leads, persistent rate limits and AI budget. Blank for manual, unsaved local use. |
| `OPENAI_API_KEY` | Backend | Enables explicit plain-English extraction. |
| `INTAKE_MODEL` | Backend | `gpt-6-luna`; must have verified availability and input/output prices in the registry. |
| `INTAKE_RATE_LIMIT_SECRET` | Backend | HMAC key for hashed-IP extraction limiter. |
| `INTAKE_MAX_DESCRIPTION_CHARS` | Backend | Maximum description length, default `12000`. |
| `INTAKE_MAX_OUTPUT_TOKENS` | Backend | Extraction response cap, default `2048`. |
| `INTAKE_RATE_LIMIT_PER_HOUR` | Backend | Per-IP hourly extraction cap, default `10`. |
| `LEAD_RATE_LIMIT_SECRET` | Backend | Separate HMAC key for lead limiter. |
| `LEAD_RATE_LIMIT_PER_HOUR` | Backend | Per-IP hourly lead cap, default `5`. |
| `RESEND_API_KEY`, `RESEND_FROM_EMAIL` | Backend | Optional report-link email; sender domain must be verified. |
| `PUBLIC_APP_URL` | Backend | Public HTTPS origin used in canonical report/email links and metadata. |
| `VITE_API_BASE_URL` | Frontend | Public API path, default `/api`; not a secret. |
| `API_PROXY_TARGET` | Frontend development only | Vite proxy target, default `http://127.0.0.1:8000`. |

For Postgres features, apply `backend/migrations/001_intake_budget.sql`, `002_reports_and_leads.sql`, then `003_lead_capture.sql`; provision the server database role and review the RLS/grants before use. Full setup is in [backend/RENDER.md](backend/RENDER.md).

## Deploy

The checked-in deployment path is a Render Blueprint for the API (`render.yaml`) and a Vercel Vite frontend (`frontend/vercel.json`). Deploy Render first, confirm its actual hostname, update every Render rewrite destination in `frontend/vercel.json` if the hostname differs, then deploy `frontend/` with Vite, `npm run build`, and `dist` as output. Configure the backend environment values above and set `PUBLIC_APP_URL` to the Vercel HTTPS origin. Vercel's configured hostname and Render's health have not been confirmed as deployments of this repository; see [TESTS.md](TESTS.md). Do not treat the example rewrite hostnames as verified production URLs.

## Five engineering decisions and trade-offs

1. **Deterministic estimates:** money calculations use backend registry data and `Decimal`, so identical validated inputs produce repeatable results. The trade-off is that incomplete or stale prices are blocked or flagged instead of guessed.
2. **Quality-gated routing:** no alternative model is recommended without task-matched quality evidence. This avoids unsupported quality claims, but current routing savings can be zero even when cheaper models exist.
3. **Conservative savings assumptions:** caching is excluded without hit/lifetime/write inputs; batch is limited to eligible traffic; the requested 20% commitment scenario applies only to non-batch traffic and is explicitly an assumption. This reduces double counting but may understate savings.
4. **AI only for draft extraction:** descriptions are sent to the configured OpenAI model only after user submission; structured output is validated and remains editable. A shared `$5 USD per UTC day` reservation ledger and hourly limiter bound AI spend/volume, while database/provider dependencies make this path unavailable when they fail.
5. **Public shareable reports with separated leads:** report URLs are public and UUID-addressed, while contact data is stored separately and omitted from report/OG output. This makes sharing simple but means anyone with a report URL can view its workload and estimate; do not put sensitive workload text in a report.

## Screenshots and demo

- Screenshots: **pending**. No reviewed screenshots are included in the repository.
- Live demo link and demo video: **pending**. No confirmed deployment URL or demo recording is available; the probed Render endpoint returned HTTP 503 and the probed Vercel URL served an unrelated application. See [production verification](TESTS.md#task-43-production-verification-2026-12-18).

## Checks

Run from `frontend/`: `npm run lint`, `npm run typecheck`, `npm test`, `npm run build`.

Run from `backend/`: `python -m ruff check .`, `python -m mypy app`, `python -m pytest`.

The latest local results and CI scope are recorded in [TESTS.md](TESTS.md). GitHub Actions runs frontend lint, typecheck and Vitest plus backend Ruff, mypy and pytest on pushes to `main`; it does not run the production frontend build.

## Documentation

[Architecture](ARCHITECTURE.md) · [Build log](BUILD_LOG.md) · [Test results](TESTS.md) · [Pricing sources](PRICING_SOURCES.md) · [Model tiers](MODEL_TIERS.md) · [Prompts](PROMPTS.md) · [Retrospective](RETRO.md)
