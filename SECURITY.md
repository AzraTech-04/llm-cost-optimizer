# Security and privacy notes

## Secrets and deployment configuration

- Keep credentials in server-side environment variables or a deployment secret manager. Never put provider, database, rate-limit, or email credentials in `VITE_*` variables; Vite embeds those values in browser bundles.
- `.env` and `.env.*` are ignored by Git; `.env.example` files are templates and must contain no real credentials. Rotate any credential that was ever committed or shared.
- The API uses `DATABASE_URL` only on the server. The SQL migrations enable RLS and revoke table privileges from `PUBLIC`, `anon`, `authenticated`, and `service_role`; configure a dedicated server database role with only the required table permissions. Do not use a browser key for server database access.

## Intake controls

- Intake and lead requests use atomic, shared Postgres hourly IP counters. The intake budget ledger atomically reserves estimated provider cost against a UTC $5/day cap before making a request, then settles known usage. Reservations are retained after ambiguous provider failures to avoid overspend.
- Apply `001_intake_budget.sql`, `002_reports_and_leads.sql`, and `003_lead_capture.sql` before enabling persisted intake, reports, or lead capture. All database connections require `ssl="verify-full"`.
- If a reverse proxy is used, configure it to preserve a trustworthy client address at the application boundary. Do not trust arbitrary client-supplied forwarding headers for rate limiting.
- Intake descriptions are limited by both the configured `INTAKE_MAX_DESCRIPTION_CHARS` and the schema ceiling. They are sent as user content to the configured provider; prompt instructions and strict structured-output validation reduce injection impact, but do not make an LLM a trusted authority.

## Public reports and personal data

- Public reports intentionally contain workload inputs and recalculated estimates only. Lead details are stored separately and are never selected by report endpoints.
- Report creation replaces client-controlled workload IDs with opaque labels before public persistence. Do not add contact fields to report schemas, OG images, or public metadata.
- SQL uses parameterized values; HTML metadata is escaped. The app currently has no permissive CORS middleware and is intended to be served same-origin or behind an explicitly configured edge proxy.

## Verification limits

Automated tests use fake database stores and mocked provider/email transports. They do not prove deployed Supabase grants/RLS behavior, proxy IP handling, provider-side prompt-injection resistance, or live delivery. Review database role grants and perform controlled integration checks in a non-production environment before deployment.
