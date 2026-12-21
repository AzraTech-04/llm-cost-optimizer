# Deploy the TokenWise API to Render

This configuration deploys only the FastAPI backend; Vercel deploys the frontend separately. Production frontend: `https://llm-cost-optimizer-roan.vercel.app`. Production API: `https://tokenwise-api-tvrk.onrender.com`. Vercel rewrites browser API and report requests to Render so the browser uses same-origin paths.

## Render service settings

Create a Blueprint from the repository root and select `render.yaml`, or create a Web Service with these values:

| Setting | Value |
| --- | --- |
| Name | `tokenwise-api` |
| Runtime | Python 3 |
| Branch | Your release branch |
| Root Directory | `backend` |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `uvicorn app.main:app --host 0.0.0.0 --port $PORT` |
| Health Check Path | `/health` |
| Plan | `render.yaml` declares `free`; confirm the desired uptime/billing plan in Render |

`backend/.python-version` selects Python 3.10, matching the project's declared type-check target and minimum runtime. Render supplies `PORT` (normally 10000); the start command binds Uvicorn to that port and to all interfaces. Dependencies are in `backend/requirements.txt`; test and lint tools are intentionally in `requirements-dev.txt`, not production requirements.

The endpoint `GET /health` returns `{"status":"ok"}` and does not require database or provider credentials. Render can use it during deploys and while the service is live.

## Environment variables

Set these in the Render service Environment page. Never commit actual values to `render.yaml` or expose them through frontend `VITE_*` variables.

| Name | Required use | Production value |
| --- | --- | --- |
| `APP_ENV` | Required | `production` |
| `API_PREFIX` | Required | `/api` |
| `DATABASE_URL` | Required for reports, leads, shared rate limits, and budget | Supabase PostgreSQL URI for the server-only database role; keep TLS certificate verification enabled. Use the provider's supported connection endpoint and confirm Render network compatibility. |
| `DATABASE_SSL_ROOT_CERT` | Required when the Supabase CA is not in the runtime trust store | Absolute path to the Supabase root CA certificate file. On Render, upload the CA as a Secret File and set this to its `/etc/secrets/<filename>` path. |
| `OPENAI_API_KEY` | Required for AI intake | Server-side OpenAI key with appropriate project restrictions/limits |
| `INTAKE_RATE_LIMIT_SECRET` | Required for AI intake | Long, independently generated random secret |
| `INTAKE_RATE_LIMIT_PER_HOUR` | Optional | Defaults to `10`; set an intentional production value if it differs |
| `INTAKE_MODEL` | Optional | Defaults to `gpt-6-luna`; confirm this model is enabled for the OpenAI project |
| `LEAD_RATE_LIMIT_SECRET` | Required for lead capture | Different long, independently generated random secret |
| `LEAD_RATE_LIMIT_PER_HOUR` | Optional | Defaults to `5`; set an intentional production value if it differs |
| `RESEND_API_KEY` | Required to send report emails | Server-side Resend key |
| `RESEND_FROM_EMAIL` | Required to send report emails | Address using a verified Resend sending domain |
| `PUBLIC_APP_URL` | Required for canonical report/email links | HTTPS public site origin, with no trailing path; point to the origin that serves report routes |

The Blueprint marks secret and deployment-specific values `sync: false`, so enter them in the dashboard after creating the service. Render's `PORT` is provided by Render and should not be manually overridden.

## Database setup and security

The app does not run migrations at startup. Before enabling report, lead, or AI-intake routes, apply these files in order using a controlled administrative connection to the intended Supabase/Postgres database:

1. `backend/migrations/001_intake_budget.sql`
2. `backend/migrations/002_reports_and_leads.sql`
3. `backend/migrations/003_lead_capture.sql`

The scripts create/alter tables, enable RLS, and revoke table access from `PUBLIC`, `anon`, `authenticated`, and `service_role`. Consequently, applying the migrations alone does **not** make the runtime `DATABASE_URL` role able to use the tables. Before launch, provision a dedicated server login and explicitly grant only the operations and tables the API requires; account for RLS policies/ownership deliberately. Do not use the Supabase browser/anon key or assume `service_role` works. Verify report CRUD, lead inserts, hourly counters, and budget reservation/settlement with that exact role over verified TLS. The application connects with `ssl="verify-full"`; when `DATABASE_SSL_ROOT_CERT` is set it builds an SSL context from that CA file with certificate and hostname verification enabled. Supabase's CA file is available in the project's Database Settings under SSL Configuration. Add it to Render as a Secret File (for example, `supabase-root.crt`) and set `DATABASE_SSL_ROOT_CERT=/etc/secrets/supabase-root.crt`. Locally, set the variable in `backend/.env` to the downloaded file's absolute path.

The shared daily LLM intake budget is enforced atomically in Postgres at `$5.00 USD` per UTC date. Intake also requires the shared Postgres hourly rate limiter. These controls fail closed when their database checks fail. Do not use an ephemeral in-memory replacement or run without the migrations and database access configured.

## Network routing, CORS, and public URLs

The FastAPI app has no permissive CORS middleware. The current browser uses same-origin Vercel rewrites for `/api/*`, `/report/*`, and `/reports/*`, so a broad CORS allowlist is not required. The explicit Vercel health rewrite maps `/api/health` to backend `/health`; the final rewrite preserves SPA routing. Set Render `PUBLIC_APP_URL` to `https://llm-cost-optimizer-roan.vercel.app`. Rate limiting uses the request peer IP; the API does not trust arbitrary forwarded headers.

## Production verification and remaining checks

- The user confirmed production report storage/retrieval with a dedicated Supabase runtime login, RLS, and verified TLS; live OpenAI extraction; Resend test email delivery with a working report link; and public report sharing. These are user-confirmed production checks, not independently repeated by this local audit.
- `render.yaml` declares the service's environment variable names. Dashboard secret values are not stored in this repository; do not put them in `.env.example`, `render.yaml`, or `VITE_*` variables.
- Keep rate-limit secrets distinct and maintain the atomic `$5.00 USD` daily AI budget. Keep Resend delivery best-effort; a database-stored lead remains stored if email fails.
- The selected provider model catalogue and prices have documented scope limits; review `MODEL_TIERS.md` and `PRICING_SOURCES.md` before relying on recommendations or estimates.

The latest local regression, lint, typecheck, and frontend build results are recorded in `TESTS.md`. Python dependency vulnerability scanning remains unverified because `pip-audit` is not installed in this environment.
