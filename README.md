# TokenWise

TokenWise is a preview application for estimating monthly LLM workload spend and comparing supported cost scenarios. Users enter workload volume, token averages, provider/model, task and quality preference, then receive deterministic cost estimates based on the backend model registry. Optional AI intake turns a plain-English description into editable workload drafts. It does not connect to provider accounts or execute model traffic. Lower-cost routing recommendations use provisional task-quality tiers based on provider positioning; these are engineering judgments, not benchmark results.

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

| Variable                              | Location                  | Purpose / default                                                                                                                |
| ------------------------------------- | ------------------------- | -------------------------------------------------------------------------------------------------------------------------------- |
| `APP_ENV`                             | Backend                   | `development`; set `production` on Render.                                                                                       |
| `API_PREFIX`                          | Backend                   | API prefix, default `/api`.                                                                                                      |
| `DATABASE_URL`                        | Backend                   | PostgreSQL TLS connection; needed for reports, leads, persistent rate limits and AI budget. Blank for manual, unsaved local use. |
| `OPENAI_API_KEY`                      | Backend                   | Enables explicit plain-English extraction.                                                                                       |
| `INTAKE_MODEL`                        | Backend                   | `gpt-6-luna`; must have verified availability and input/output prices in the registry.                                           |
| `INTAKE_RATE_LIMIT_SECRET`            | Backend                   | HMAC key for hashed-IP extraction limiter.                                                                                       |
| `INTAKE_MAX_DESCRIPTION_CHARS`        | Backend                   | Maximum description length, default `12000`.                                                                                     |
| `INTAKE_MAX_OUTPUT_TOKENS`            | Backend                   | Extraction response cap, default `2048`.                                                                                         |
| `INTAKE_RATE_LIMIT_PER_HOUR`          | Backend                   | Per-IP hourly extraction cap, default `10`.                                                                                      |
| `LEAD_RATE_LIMIT_SECRET`              | Backend                   | Separate HMAC key for lead limiter.                                                                                              |
| `LEAD_RATE_LIMIT_PER_HOUR`            | Backend                   | Per-IP hourly lead cap, default `5`.                                                                                             |
| `RESEND_API_KEY`, `RESEND_FROM_EMAIL` | Backend                   | Optional report-link email; sender domain must be verified.                                                                      |
| `PUBLIC_APP_URL`                      | Backend                   | Public HTTPS origin used in canonical report/email links and metadata.                                                           |
| `VITE_API_BASE_URL`                   | Frontend                  | Public API path, default `/api`; not a secret.                                                                                   |
| `API_PROXY_TARGET`                    | Frontend development only | Vite proxy target, default `http://127.0.0.1:8000`.                                                                              |

For Postgres features, apply `backend/migrations/001_intake_budget.sql`, `002_reports_and_leads.sql`, then `003_lead_capture.sql`. Production uses a dedicated Supabase runtime login with required least-privilege grants, RLS enabled, and verified TLS. Setup details are in [backend/RENDER.md](backend/RENDER.md).

## Deploy

The production frontend is [https://llm-cost-optimizer-roan.vercel.app](https://llm-cost-optimizer-roan.vercel.app), and the backend is [https://tokenwise-api-tvrk.onrender.com](https://tokenwise-api-tvrk.onrender.com). `frontend/vercel.json` rewrites API, health, and public report requests to Render and preserves SPA fallback for frontend routes. Set `PUBLIC_APP_URL` to `https://llm-cost-optimizer-roan.vercel.app`. The user confirmed production Supabase report storage/retrieval, OpenAI extraction, Resend test email delivery, and public sharing on 2026-12-20. See [TESTS.md](TESTS.md) for provenance and results.

## Five engineering decisions and trade-offs

1. **Deterministic estimates:** money calculations use backend registry data and `Decimal`, so identical validated inputs produce repeatable results. The trade-off is that incomplete or stale prices are blocked or flagged instead of guessed.
2. **Quality-gated routing:** recommendations use task-specific provisional engineering-judgment tiers based on provider positioning. These are not benchmark-validated quality claims; customers should evaluate alternatives against their workloads before changing production traffic.
3. **Conservative savings assumptions:** caching is excluded without hit/lifetime/write inputs; batch is limited to eligible traffic; the requested 20% commitment scenario applies only to non-batch traffic and is explicitly an assumption. This reduces double counting but may understate savings.
4. **AI only for draft extraction:** descriptions are sent to the configured OpenAI model only after user submission; structured output is validated and remains editable. A shared `$5 USD per UTC day` reservation ledger and hourly limiter bound AI spend/volume, while database/provider dependencies make this path unavailable when they fail.
5. **Public shareable reports with separated leads:** report URLs are public and UUID-addressed, while contact data is stored separately and omitted from report/OG output. This makes sharing simple but means anyone with a report URL can view its workload and estimate; do not put sensitive workload text in a report.

## Screenshots and demo

Five supplied screenshots are in `docs/`. These are historical captures of the earlier deployed UI: the optimizer images show quality tiers as unassigned and the saved report shows catalogue version `2026-12-15`. They do not document the current provisional routing state and should be refreshed before final submission.

![TokenWise landing page](<docs/Screenshot (512).png>)

![TokenWise optimizer workload entry](<docs/Screenshot (514).png>)

![TokenWise saved optimization report](<docs/Screenshot (516).png>)

Demo video: [user-supplied Google Drive link](https://drive.google.com/file/d/1nPH5WDy8pXmDOC2jV-630w_XeIqTOU7P/view?usp=sharing). Link access could not be verified from this environment. A local MP4 copy is present at `TokenWise_Demo_Azra_Zarreen.mp4` (410 MB); no Git LFS filter is configured for it.

## Checks

Run from `frontend/`: `npm run lint`, `npm run typecheck`, `npm test`, `npm run build`.

Run from `backend/`: `python -m ruff check .`, `python -m mypy app`, `python -m pytest`.

The latest local results and CI scope are recorded in [TESTS.md](TESTS.md). GitHub Actions runs frontend lint, typecheck, Vitest and the production build plus backend Ruff, mypy and pytest on pushes to `main`.

## Documentation

[Architecture](ARCHITECTURE.md) · [Build log](BUILD_LOG.md) · [Test results](TESTS.md) · [Pricing sources](PRICING_SOURCES.md) · [Model tiers](MODEL_TIERS.md) · [Prompts](PROMPTS.md) · [Retrospective](RETRO.md)
