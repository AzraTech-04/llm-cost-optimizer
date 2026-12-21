# Architecture

## Current architecture

The repository contains independently runnable applications:

- `frontend/` is the React + TypeScript client built with Vite and styled with Tailwind CSS. It requests backend endpoints through the Vite `/api` proxy in development.
- `backend/` is the Python API, using FastAPI and Pydantic. The source-attributed model registry supplies model, price, feature, and quality-review metadata. A pure deterministic cost engine consumes validated workload requests and this registry.
- Supabase PostgreSQL stores the shared per-IP intake rate-limit counters and atomic daily LLM budget ledger. Workload drafts remain browser-local until API submission; there is no user/workload persistence or authentication.
- `POST /api/v1/reports` recalculates submitted workload inputs on the server and persists both inputs and the deterministic result with the source catalogue's verification date. `GET /api/v1/reports/{id}` returns that public report; lead information has a separate restricted table.
- `POST /api/v1/leads` stores private contact details linked to a report, deduplicates by report/email/intent, and uses a separate persistent per-IP hourly limiter. Resend emails the report URL best-effort after the lead is stored.
- `POST /api/v1/intake` sends an explicitly submitted description to the backend-configured OpenAI model, validates structured JSON with Pydantic, and matches stated models against verified registry entries. It returns editable drafts only; it does not calculate costs or recommend models.

## Architecture diagram

```mermaid
flowchart LR
    Browser[React + TypeScript frontend]
    Vite[Vite dev server and /api proxy]
    PublicHTML[FastAPI public report HTML]
    OGImage[Dynamic branded PNG]
    API[FastAPI application]
    Models[GET /api/v1/models]
    Optimize[POST /api/v1/optimize]
    Intake[POST /api/v1/intake]
    CreateReport[POST /api/v1/reports]
    ReadReport[GET /api/v1/reports/id]
    Leads[POST /api/v1/leads]
    Schemas[Pydantic request and response schemas]
    Registry[Source-attributed model registry]
    Engine[Decimal deterministic cost engine]
    Extractor[Backend structured LLM extraction]
    Budget[Postgres atomic rate limit and daily budget]
    Reports[(RLS protected reports and leads)]
    Resend[Resend email API]
    LLM[Configured OpenAI model]
    Health[GET /health]

    Browser -->|catalogue request| Vite
    Browser -->|POST /api/v1/optimize| Vite
    Browser -->|explicitly submitted description| Vite
    Social[Social crawlers] -->|GET /report/id| PublicHTML
    PublicHTML -->|initial OG and Twitter metadata| Social
    Social -->|GET /api/v1/reports/id/og.png| OGImage
    Vite -->|proxy| API
    API --> Models
    API --> Optimize
    API --> Intake
    API --> CreateReport
    API --> ReadReport
    API --> Leads
    API --> Health
    Models --> Registry
    Optimize --> Schemas
    Schemas --> Engine
    Engine --> Registry
    Engine --> Schemas
    Schemas --> API
    Intake --> Budget
    Budget --> Extractor
    Extractor -->|structured JSON draft| LLM
    LLM --> Extractor
    Extractor --> Registry
    Extractor -->|Pydantic-validated editable drafts| API
    API -->|drafts and inferred markers| Browser
    CreateReport --> Schemas
    CreateReport --> Engine
    CreateReport -->|workload inputs and catalogue version| Reports
    Engine -->|server-calculated result| Reports
    ReadReport --> Reports
    Reports -->|workloads, result, catalogue version| Browser
    PublicHTML --> ReadReport
    OGImage --> ReadReport
    Leads --> Reports
    Leads --> Resend
```

## AI intake data flow and controls

1. The user explicitly submits a description from `/optimizer`; the request is limited to 12,000 characters and extraction is limited to 10 workloads and 2,048 output tokens.
2. The backend hashes the peer IP with an HMAC secret and atomically checks the hourly request counter in Postgres. It computes a conservative maximum request cost from the configured model's verified input/output rates, then atomically reserves that amount against the shared $5 USD UTC-day budget before making the provider request.
3. OpenAI Structured Outputs is requested with a schema generated from Pydantic. The response is parsed and validated again by Pydantic. Exact normalized provider/model matches are accepted only from verified catalogue models; unmatched names remain blank with a review note.
4. The reservation is settled against reported token usage after a valid or invalid response when usage is known. If usage is uncertain, the reservation remains held for that day. Rate-limit and budget database errors fail closed to manual entry, and no provider call is made before both checks pass.
5. The client receives a draft with inferred field markers and review notes. The user edits the fields before submitting them to the report endpoint, which runs the separate deterministic cost engine. AI does not calculate costs or make recommendations.

## Report persistence and access

1. The browser posts validated workload inputs to `POST /api/v1/reports`; it cannot submit calculated results. The FastAPI endpoint invokes the deterministic cost engine using the backend catalogue, then stores the inputs, computed output, and catalogue verification date.
2. The report store uses parameterized SQL over `asyncpg` with TLS `verify-full`. `GET /api/v1/reports/{id}` reads only the report row and returns no lead data. UUIDs are used for report identifiers.
3. The results view shows the saved report identifier and catalogue version. Its canonical `/report/{uuid}` route reloads report data through the GET endpoint; legacy `/reports/{uuid}` URLs redirect.
4. `reports` and `leads` are separate tables. Row Level Security is enabled with no client policies, and Supabase `anon`, `authenticated`, and `service_role` API roles are revoked from reports, leads, and intake-control tables. The backend connects with a dedicated `tokenwise_runtime` login granted only the required table operations. TLS uses certificate and hostname verification (`verify-full`). Backend credentials remain server-only. The user confirmed production report storage and retrieval on 2026-12-20.
5. Apply `001_intake_budget.sql` before `002_reports_and_leads.sql`; the latter also enables RLS on the existing intake budget and rate-limit tables. The existing budget store retains atomic UPSERT reservations and hourly counters over the same TLS-only connection.

## Public report and social metadata flow

1. The canonical public route is `/report/{uuid}`. FastAPI reads the saved report and returns initial HTML containing absolute canonical, Open Graph, and Twitter Card metadata generated from `PUBLIC_APP_URL`; social crawlers do not need to execute React to obtain report-specific title, description, or image URL.
2. React hydrates the same page and uses the public report API to display saved workload inputs, model comparisons, result, assumptions, and savings. The page offers Copy Link, LinkedIn, and X share links. The legacy `/reports/{uuid}` path redirects to the canonical singular path.
3. `/api/v1/reports/{uuid}/og.png` retrieves the public report and generates a 1200×630 PNG using only TokenWise branding and aggregate savings values. It is generated with Python's standard library and cached for one day. No workload text, contact detail, email, or company value is included in page metadata or the generated graphic.
4. Invalid and missing UUIDs return a no-index 404 shell; storage/configuration failures return a no-index 503 shell. The production frontend is [https://llm-cost-optimizer-roan.vercel.app](https://llm-cost-optimizer-roan.vercel.app); the backend is [https://tokenwise-api-tvrk.onrender.com](https://tokenwise-api-tvrk.onrender.com). Vercel routes `/api/*`, `/api/health`, `/report/*`, and legacy `/reports/*` to FastAPI and preserves SPA fallback. Configure `PUBLIC_APP_URL` as the HTTPS frontend origin.

## Lead capture and email

1. The report page collects a required email and optional company, role, and monthly LLM spend band. Its intent is one of `save_report`, `meterline_call`, or `price_drop_alert`; the API ignores any client-computed report data and requires an existing report UUID.
2. A separate HMAC-keyed Postgres counter limits lead submissions by peer IP per hour. The report/email/intent unique constraint and `ON CONFLICT DO NOTHING` prevent duplicate records under concurrency. Email addresses are normalized before storage.
3. The API inserts the private lead before sending email. Resend receives the lead's address and a report URL derived from server-configured `PUBLIC_APP_URL`; it does not receive company, role, or spend-band fields. A delivery failure does not discard a stored lead and is returned as an explicit status.
4. `LEAD_RATE_LIMIT_SECRET`, `RESEND_API_KEY`, `RESEND_FROM_EMAIL`, and `PUBLIC_APP_URL` are backend-only settings. No call booking URL is configured; a call CTA records a request only. Price-drop capture records interest and does not claim an alert subscription is active.

## Optimization data flow

1. `POST /api/v1/optimize` validates a non-empty list of uniquely identified workloads. Counts must be non-negative integers; percentages must be between 0 and 100. Unknown fields are rejected.
2. The service matches each selected provider/model ID against the backend registry. The current price must be marked verified and provide complete rates; otherwise the endpoint returns HTTP 422 rather than substituting a price.
3. Baseline monthly usage is request count times the supplied average input/output tokens. It uses registry rates per one million tokens. DeepSeek uses its published peak rate; no off-peak schedule is assumed. OpenAI requests above the configured context-price threshold are rejected because long-context rates are not represented.
4. Routing/downgrade candidates are restricted to cheaper, available models with verified prices and an acceptable task tier for the selected quality preference. The registry tiers are provisional engineering judgments based on provider positioning, not benchmark results. Up to three lowest-priced eligible candidates are returned; the chosen first candidate drives the routing estimate.
5. Cache savings are not applied. The form reports repeated-prefix share but does not provide cache hit rate, cache lifetime, or write cadence. Applying cached-read prices without these values would overstate savings.
6. Batch rates are applied only where both feature eligibility and exact input/output batch prices are verified. The declared eligible-request share is assumed to have the same average tokens per request as the remaining traffic.
7. The requested 20% committed-capacity assumption is applied to the routed model's non-batch traffic only. This avoids stacking commitment and batch discounts on the same requests. It is an explicit scenario assumption, not a provider offer.
8. The response includes per-workload monthly and annual savings, lever contributions, assumptions, and up to three eligible alternatives. A separate Meterline scenario applies the requested additional 20% to optimized cost; it is reported independently and is excluded from provider optimization savings. Monetary arithmetic uses `Decimal` and output amounts are rounded to USD cents.

## Optimization order and limitations

The fixed order is **baseline → quality-qualified routing/downgrade → cache eligibility review → batch on the declared batch share → 20% commitment assumption on non-batch traffic**. Only positive, supported savings are included. Contributions operate on disjoint request portions where discounts could otherwise overlap.

Unsupported or restricted combinations:

- Caching cannot be priced until hit rate, cache retention/lifetime, and write cadence are available; a cached-input rate alone is insufficient.
- Batch is not applied when model eligibility or exact batch rates are missing, even if a general batch discount is documented.
- Routing is not applied when the task-specific tier is missing or outside the requested quality preference. Engineering-judgment tiers are eligible but remain provisional and require workload-specific validation.
- Any selected model with manual-review or incomplete price data is rejected for baseline calculation. No rate is inferred from another model or provider.
- Committed capacity is not verified for any provider/model or contract. The 20% is the requested assumption and is kept separate from batch traffic.
- Provider-specific cache and batch stacking has not been verified; the engine avoids stacking these mechanisms.

## Stack justification

- **React, TypeScript, and Vite** provide the browser UI, typed API boundary, and a fast local development/build loop.
- **Tailwind CSS** provides utility-based styling without another component framework.
- **Python, FastAPI, and Pydantic** provide typed endpoints and request/response validation.
- **Decimal arithmetic** keeps cost calculations deterministic and avoids binary floating-point arithmetic for money.
- **Supabase PostgreSQL** provides shared atomic budget reservations and per-IP counters, plus public report storage and a separately restricted leads table.
- **Vitest and pytest** provide independent frontend/backend checks; the cost engine is exercised with deterministic unit and API tests.

## Open decisions

- Quality benchmark results and task-tier assignments require matched evaluation evidence before routing can recommend a model.
- Cache hit/lifetime/write cadence inputs, provider contract eligibility, deployment topology, authentication, and production API origin remain open.
- Price data changes over time; registry source verification dates must be revisited before estimates are used operationally.

## Cost, latency bounds, and 10,000 reports/day

### Enforced bounds in the current implementation

- AI extraction accepts at most 12,000 description characters and requests at most 2,048 output tokens by default. The configured client timeout is 15 seconds for the OpenAI HTTP request.
- The shared Postgres ledger caps reserved plus spent extraction charges at **$5.00 USD per UTC date**; per-IP extraction defaults to 10 requests per hour. These are application limits, not a bound on hosting, database, email, or user workload costs. Unknown usage can leave a reservation held until the budget date rolls over.
- Postgres connection establishment uses a 3-second timeout and TLS certificate verification. This is a connect timeout, not a total database-operation or end-to-end request deadline.
- A saved report is calculated locally by the deterministic cost engine; it does not make an LLM request. The current engine has no reported performance benchmark or API latency SLA. Resend and the aggregate route latency have no end-to-end deadline established in this repository.

Do not infer a guaranteed response time from the 15-second provider timeout. Sequential database checks/settlement, network delays, API hosting, and response handling add time; total latency has not been measured under load.

### Capacity plan for 10,000 saved reports per day

10,000 reports/day averages about **0.116 report writes/second** over 24 hours. That average is not a burst-capacity result. The application is stateless at the API tier, but each report create/read and related controls use PostgreSQL, and current database stores open connections per operation rather than maintaining a configured pool. No 10,000/day load test, database sizing exercise, or availability target has been completed, so this is a scaling plan rather than a capacity claim.

Before promising that volume:

1. Run a load test with a stated peak-to-average burst factor, realistic report reads/shares, lead traffic, and migrations; record p50/p95/p99 latency, errors, database CPU/connections, and storage growth.
2. Add bounded async connection pooling with explicit pool sizes, queue timeouts, statement/transaction deadlines, and a total API deadline. Set aggregate pool capacity across all API replicas below the database's connection limit.
3. Scale stateless FastAPI replicas horizontally behind the Render service/edge, with health checks and request/concurrency limits. Keep shared idempotency, budget, and rate-limit state in Postgres; do not rely on per-process memory.
4. Confirm required indexes, cleanup/retention for reports and limiter rows, backup/restore, and the server database role's grants/RLS behavior at the target volume.
5. Track API latency/error rate, DB saturation, daily budget reservations/spend, and provider timeouts. Reassess the plan from measured peaks rather than the daily average alone.

The deterministic report path has no per-report LLM charge. The AI-intake path has the separate shared `$5/day` ceiling described above. Hosting, Postgres, email, and any future traffic-dependent services remain outside that cap.
