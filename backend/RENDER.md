# Deploy the TokenWise API to Render

This configuration deploys only the FastAPI backend. It does not build or deploy the frontend. The current API and report pages assume a same-origin edge/proxy arrangement for browser calls and public report URLs; plan the public routing before production launch.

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
| Plan | Starter or larger; avoid a sleeping instance for production API traffic |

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

The FastAPI app intentionally has no permissive CORS middleware. Serve the browser frontend and API from the same public origin, or add a narrowly scoped origin allowlist at the trusted edge after defining the production frontend origin. The frontend is not part of this deployment task. For public reports, route `/report/*`, `/reports/*`, and `/api/*` to this API; serve frontend static assets from the same HTTPS origin. Set `PUBLIC_APP_URL` to that origin. Configure a trusted proxy to preserve client IPs correctly; the API does not trust arbitrary forwarded headers for rate limiting.

## Pre-launch blockers to clear

- The checked-in local environment file currently has `LEAD_RATE_LIMIT_SECRET`, `RESEND_API_KEY`, `RESEND_FROM_EMAIL`, and `PUBLIC_APP_URL` empty. This status check did not display their values. Configure these in Render for lead throttling, email, and canonical links.
- Migrations have not been verified against a live database, and their revocations mean the runtime database role needs explicit least-privilege access plus a deliberate RLS strategy.
- No production public site origin is available yet. The frontend is intentionally not deployed in this task; set `PUBLIC_APP_URL` and establish same-origin routing when that site is ready.
- Confirm the selected Supabase endpoint is reachable from Render and accepted by the driver's full certificate verification before launch.

Automated tests can verify application behavior and migration text but cannot prove live Supabase grants, TLS connectivity, provider credentials, or Resend delivery. Perform those checks in a staging environment before production traffic.
