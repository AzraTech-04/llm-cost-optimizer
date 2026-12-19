# Testing Strategy and Results

## Test files and coverage map

| File | Main coverage |
| --- | --- |
| `backend/tests/test_cost_engine.py` | Decimal cost math, validation, savings levers and quality/price gates. |
| `backend/tests/test_health.py` | Health route. |
| `backend/tests/test_models.py` | Catalogue shape and verification states. |
| `backend/tests/test_intake.py` | Structured extraction, schema/catalogue matching, limits, fallbacks, rate limit and budget behavior with mocked provider/store. |
| `backend/tests/test_reports.py` | Report validation, server-side recalculation, persistence/read behavior and database query safeguards. |
| `backend/tests/test_public_reports.py` | Public report HTML/metadata, OG image, no-index errors, privacy, and legacy redirect. |
| `backend/tests/test_leads.py` | Lead validation, idempotency, privacy, rate limit and mocked Resend/database outcomes. |
| `backend/tests/test_user_journey.py` | Mocked API journey across catalogue, optimize, report, lead, email and public report. |
| `frontend/src/features/optimizer/workload-form.test.ts` | Workload form validation and transformation. |
| `frontend/src/lib/api.test.ts` | API client behavior. |
| `frontend/src/App.test.tsx` | Route resolution and app-level behavior. |
| `frontend/src/features/optimizer/OptimizerPage.test.tsx` | Optimizer interaction states. |
| `frontend/src/features/optimizer/ResultsDashboard.test.tsx` | Results, report sharing, and dashboard rendering. |

These are unit/component/API tests. Database, OpenAI, Resend, and deployment behavior is mocked or source-reviewed unless explicitly marked live below.

## Test strategy

The backend has independent tests for route behavior, input validation, source-data safeguards, and deterministic cost-engine outcomes. Engine tests use the in-repository model registry and exact `Decimal` expectations; they make no provider or database calls.

Cost-engine coverage includes:

1. Monthly input/output token cost calculation.
2. The explicitly assumed 20% committed-capacity discount.
3. Batch and commitment discounts on disjoint traffic shares (double-counting prevention).
4. Meterline's additional discount is returned separately from provider optimization savings.
5. Caching withheld when hit-rate/lifetime/write-cadence inputs are absent.
6. Batch withheld without verified model eligibility and prices.
7. No downgrade/routing recommendation without verified task quality evidence.
8. Zero-volume/zero-savings behavior.
9. Rejection of a model whose pricing is marked manual review.
10. Rejection of unknown models instead of inferring prices.
11. Percentage range validation.
12. `POST /api/v1/optimize` returns a typed breakdown.
13. API returns 422 for an unknown catalogue model.

Existing backend tests also check `/health` and the model catalogue's six providers, review statuses, and null unavailable pricing. Intake coverage checks valid extraction and catalogue matching, inferred-field markers, unknown-model review, invalid structured output and manual fallback, missing keys, timeout handling, per-IP rate limiting, concurrent budget reservations, budget denial, OpenAI structured JSON request/response handling, and request size validation. Report coverage verifies server-side recalculation, rejection of client-supplied savings, report creation and retrieval, not-found behavior, parameterized JSONB persistence, TLS verification, and unchanged persistent intake control queries. Lead coverage includes validation and normalization, distinct intents, rate-limit denial, duplicate idempotency, report linking, private responses, Resend success/failure/unconfigured outcomes, and TLS-protected database queries.

Public report coverage checks report-specific server-rendered Open Graph and Twitter tags, absolute canonical and image URLs, production bundle references, no-index invalid/missing reports, database unavailability, legacy URL redirection, a valid dynamic 1200×630 PNG response, image variation with savings, and that report HTML/image output excludes contact data. Frontend tests check public/legacy route resolution and the Copy Link, LinkedIn, and X sharing controls.

## Automated checks

Run from the backend directory:

```powershell
python -m ruff check .
python -m mypy app
python -m pytest
```

Run from the frontend directory:

```powershell
npm run lint
npm run typecheck
npm test
npm run build
```

Task 2.8 verification: Ruff and Ruff format checks passed; mypy passed with no issues in 31 source files; pytest passed **59 tests**. Frontend ESLint and TypeScript checks passed; Vitest passed **33 tests**; Vite production build passed. The results dashboard remains code-split; the main JavaScript bundle is 180.00 kB (56.99 kB gzip) and the Recharts dashboard chunk is 446.35 kB (129.22 kB gzip) on this build.

Task 2.9 backend verification: Ruff check and format check passed; mypy passed with no issues in 33 source files; pytest passed **65 tests**, including six public-report and OG-image tests. Frontend ESLint and TypeScript passed. Vitest and Vite build were attempted but could not start esbuild because Windows returned `spawn EPERM`; an elevated retry was blocked before execution because the approval service could not initialize with a disk-space error. Those two frontend checks remain unverified for Task 2.9.

## Task 3.1 complete MVP audit (2026-12-17)

Current run from the repository checkout:

- Backend Ruff check passed; Ruff format check passed (40 files); mypy passed (33 source files); pytest passed **65 tests**.
- Frontend ESLint passed; TypeScript typecheck passed.
- Frontend Vitest was blocked before test discovery/execution: esbuild config startup failed with Windows `spawn EPERM`. Frontend production build was blocked at the same Vite/esbuild startup. Frontend test count from this run is **0 executed** (the test files exist but did not run).
- Test inventory contains 13 cost-engine test functions and 13 intake test functions. The intake suite includes mocked OpenAI structured-response/schema validation and failure/manual fallback coverage. Automated backend suite total is 65, exceeding the 8-test minimum; at least five engine scenarios and two LLM validation scenarios are covered.
- These are automated unit/API tests with fake stores and mocked provider/email/DB transports. No live OpenAI, Supabase/Postgres migration or DB, Resend delivery, browser visual review, or production social crawler was used.

### Feature audit

| Feature | Result | Evidence / gap |
| --- | --- | --- |
| Workload inputs, validation, persistence | PASS | Multi-workload form, integer/percentage and catalogue validation; localStorage persistence with invalid-data fallback. Persistence is browser-local until a report is saved. |
| Model catalogue, pricing, quality tiers | PASS | Six-provider registry, source URLs and review states; unverified/missing prices are excluded. Quality assessments remain unassigned, so quality-based routing is intentionally unavailable. Pricing freshness/accuracy is not live-verified in this audit. |
| AI extraction, schema validation, manual fallback | PASS (automated only) | Structured OpenAI JSON request, Pydantic validation, timeout/missing-key/invalid-output tests and editable manual entry. No live provider call. |
| Cost engine, optimization, double-counting | PASS (with disclosed assumptions) | Decimal calculations, verified-price gating, batch only on eligible share, commitment only on remaining share, caching withheld without assumptions. Commitment discount is an explicit unverified 20% assumption. |
| Results dashboard, recommendations, savings chart | BLOCKED (build) | Dashboard, recommendation rendering and chart source are present with frontend tests, but Vitest and production bundle could not run because of `spawn EPERM`; browser visual behavior is unverified. |
| Supabase connectivity, migrations, lead capture, email | BLOCKED (live integration) | Three SQL migrations and Postgres stores, TLS, lead capture, and Resend sender are implemented; automated tests use mocked/fake integrations. No live DB/migrations/email was verified. Environment files exist locally, but this audit did not inspect their values. |
| Public reports, privacy, OG images, social sharing | PASS (automated only) | Server-rendered report metadata, dynamic OG PNG, no-index unavailable reports, report output excludes contact fields; frontend share controls tested in source but Vitest blocked. Live crawler/social preview not checked. |

### Prioritized fixes / blockers

1. Unblock Windows esbuild child-process startup, then rerun Vitest and the production build; neither frontend suite nor bundle has a current result.
2. Apply migrations to a configured Supabase/Postgres instance and verify create/read/report/lead flows over TLS.
3. Perform a controlled live OpenAI extraction and Resend delivery check with valid deployment configuration; do not use secrets in logs.
4. Independently refresh/review model prices, eligibility, and quality evidence before presenting recommendations as production-verified. Quality tiers are currently unassigned and 20% commitment savings are assumptions.
5. Verify report URLs and OG previews against deployed app URL using external social crawlers.

Day 2 closing audit (2026-12-16): repeated backend Ruff check, Ruff format check, mypy, and pytest; all passed (65 tests). Frontend ESLint and TypeScript passed. Vitest and production build again failed before test/build execution because esbuild child-process startup returned `spawn EPERM`; the frontend test suite and production bundle therefore remain unverified. A repository scan found no live credential patterns; its only credential-shaped match is a synthetic URL in a test. The database URL in `backend/.env.example` is now blank, `.env` files are ignored, and `.env.example` files remain tracked intentionally.

## Manual verification

- Backend API tests exercised `POST /api/v1/optimize` success and unknown-model 422 behavior through FastAPI's test client.
- No live provider request, Resend email, Supabase/Postgres migration or database operation, or browser-based visual review was performed for this task. Lead/report endpoints and Postgres query behavior were tested through the FastAPI client and mocked provider/database transports. Apply all three SQL migrations in order and verify a sender domain before deployment.
- Prices, quality tiers, cache assumptions, and committed-capacity terms remain subject to the verification/manual-review states described in [PRICING_SOURCES.md](PRICING_SOURCES.md) and [MODEL_TIERS.md](MODEL_TIERS.md).

## Task 3.2 security and privacy audit (2026-12-17)

- Fixed enforcement of `INTAKE_MAX_DESCRIPTION_CHARS`, which was configured but unused; added a route-level regression test.
- Public report creation and reads now replace client-supplied workload IDs with opaque labels, preventing PII accidentally placed in an ID from appearing in new or legacy public output; added regression coverage.
- Added a mocked prompt-injection regression test verifying hostile text remains only in the user message while the system prompt treats it as untrusted and output stays strict-schema constrained.
- Backend Ruff check and format check passed; mypy passed (33 source files); pytest passed **69 tests**; `pip check` passed. Frontend ESLint, TypeScript, and `npm audit --audit-level=moderate` passed (0 reported vulnerabilities).
- Vitest and Vite production build remain blocked before execution by Windows `spawn EPERM` from esbuild. `pip-audit` is not installed, so Python dependency vulnerability scanning is **BLOCKED**; pip consistency check passed but is not a vulnerability scan.
- `.env` and `.env.*` are ignored, local backend/frontend `.env` files are ignored, and no environment/PEM/key files appear in tracked paths or repository commit path names. Do not infer deployed secret safety from this local scan; rotate any previously exposed credentials.
- RLS, privilege revocations, TLS requirements, parameterized SQL, and public report field separation were inspected and covered by static/mock tests. Live Supabase grants/RLS, TLS connectivity, trusted proxy IP behavior, LLM prompt-injection resistance, and email delivery were not verified.
- See [SECURITY.md](SECURITY.md) for deployment guidance and remaining verification limits.

## Task 3.3 end-to-end testing and UI polish (2026-12-17)

- Added a mocked FastAPI journey regression covering health/catalogue, manual workload calculation, report creation, lead submission, mocked email delivery, and public report retrieval/privacy. This tests connected API behavior; browser clicks and live integrations remain separate.
- Improved keyboard focus visibility for interactive controls, increased small secondary text contrast/readability in selected form and result areas, set a 44px minimum target for common action controls, and made the landing headline fluid down to 320px.
- Backend Ruff/format checks passed; mypy passed (33 source files); pytest passed **70 tests**. Frontend ESLint and TypeScript passed.
- Frontend Vitest and Vite production build remain **BLOCKED** before execution by esbuild Windows `spawn EPERM`. As a result, existing frontend tests, responsive rendering, keyboard walkthrough, and visual regressions could not be run in a browser.
- Responsive behavior was reviewed in source at CSS breakpoints (<=900px, <=680px, <=370px) and the page minimum is 320px, but it was not rendered at 320px, 390px, 768px, or 1440px. Those viewport results are **BLOCKED**, not passed.
- Mobile Lighthouse is **BLOCKED**: no build could be produced and no Lighthouse runner is installed. No Performance, Accessibility, or Best Practices scores are available; targets (85/90/90) are unverified.
- Email, Supabase/Postgres, OpenAI extraction, and external public report sharing remain mock/source-only in the journey test. No live email or DB calls were made.

## Day 3 closing audit (2026-12-17)

- Reviewed Tasks 3.1–3.3 and Git history. Latest commit is `5d662f0` from 2026-12-16; there are no commits dated 2026-12-17. Day 3 changes are present in the working tree and remain uncommitted.
- Final backend run: Ruff check passed; Ruff format check passed (41 files); mypy passed (33 source files); pytest passed **70 tests**; `pip check` passed.
- Final frontend run: ESLint passed and TypeScript typecheck passed. Vitest executed **0 tests** because Vite config startup failed at esbuild with Windows `spawn EPERM`. Production build is **BLOCKED** by the same process-start failure.
- npm audit previously reported **0 vulnerabilities** in Task 3.2. Python `pip-audit` remains unavailable in the environment, so Python CVE scanning is unverified.
- Security fixes in this working tree: enforce configured intake text length; replace client workload IDs with opaque identifiers on public report creation and reads (including legacy stored reports). Tests cover both fixes. Repository current contents and all available Git history were scanned for common OpenAI, Supabase, Resend, and credentialed Postgres URL patterns; **0 matches**. No actual `.env` secrets file (excluding `.env.example` templates), PEM, key, or credentials file appears in tracked paths/history path names. Local ignored `.env` values were not inspected; keep those files private.
- Lighthouse: **no results**. Performance, Accessibility, and Best Practices scores are unavailable, so the requested thresholds remain unverified. No browser rendering was performed at 320px, 390px, 768px, or 1440px.
- Remaining deployment blockers: resolve esbuild `spawn EPERM` and rerun frontend tests/build; run browser viewport/accessibility checks and mobile Lighthouse; apply and verify all database migrations and least-privilege/RLS grants over TLS; configure and verify production server-side environment secrets; perform controlled live OpenAI extraction and Resend delivery checks; verify deployed report links and social previews. Do not treat mocked database/email/provider tests as live integration evidence.
- Day 3 working hours and personal reflection are recorded in [BUILD_LOG.md](BUILD_LOG.md) from user-provided input.

## Task 4.3 production verification (2026-12-18)

### Production endpoints

- **Render health: FAIL.** `https://tokenwise-api.onrender.com/health` returned HTTP 503 with Render's application-loading page on two checks; it did not return the app's `{"status":"ok"}` response.
- **Vercel frontend: FAIL / wrong site.** `https://tokenwise.vercel.app/` returned HTTP 200 but served a cryptocurrency dashboard titled “TokenWise Dashboard,” with a Vite default title/favicon. It is not this repository's LLM cost optimizer. Do not present that hostname as the deployed frontend.
- **Deployment ownership/status: BLOCKED.** The public GitHub deployments API returned an empty deployment list. No confirmed deployment URL for this repository is available in the workspace. These hostnames were deployment assumptions from Task 4.2, not verified production URLs.

### Live flow and security checks

| Check | Result | Evidence / limitation |
| --- | --- | --- |
| AI extraction with OpenAI | BLOCKED | Render health is unavailable; no provider request was made. |
| Manual workload input and optimization | BLOCKED (live) | The available Vercel hostname is an unrelated app. Local API tests pass. |
| Lead persistence and actual Resend delivery | BLOCKED | No lead or email was submitted because no healthy, confirmed TokenWise deployment was available. No email was sent. |
| Public report persistence/privacy, dynamic OG image and social metadata | BLOCKED (live) | No confirmed backend/database is reachable to create and retrieve a report. Automated route/privacy tests pass. |
| Supabase migrations, TLS connection, RLS/grants, shared rate limits, `$5/day` ledger | BLOCKED (live) | No database operation was run. These still require a live integration check with the intended least-privilege role. |
| HTTPS | PARTIAL | Both probed hostnames were fetched over HTTPS, but the frontend hostname is the wrong app and the backend returned 503. This does not verify the production app, database TLS, or end-to-end browser traffic. |
| CORS, SPA refresh, report page routing | BLOCKED (live) | No valid deployed frontend/API pairing exists to exercise. The checked-in Vercel configuration routes same-origin API/report paths to Render. |
| Mobile Lighthouse | BLOCKED | No confirmed production TokenWise URL was available. No scores were collected; Performance ≥85, Accessibility ≥90, and Best Practices ≥90 remain unverified. |

### CI and local verification

- Earlier project notes report that GitHub Actions **CI run #5 passed** on commit `4eb1642c813be1dfc820f2ecb53fa62a78a9bfe6` and give the run date as 2026-12-16: [run details](https://github.com/AzraTech-04/llm-cost-optimizer/actions/runs/49888754486). This audit could not independently open the run page (GitHub CLI is unavailable). Git records the commit as 2026-12-17 01:17 +05:30, which is 2026-12-16 UTC, so the noted date is timezone-compatible. The reported pass remains unconfirmed until the run record is accessible and does not cover current uncommitted documentation changes.
- Local frontend checks on the current working tree: ESLint passed, TypeScript passed, Vitest passed (**33 tests**), and production Vite build passed.
- Local backend checks on the current working tree: Ruff passed, mypy passed (**33 source files**), and pytest passed (**70 tests**).
- No production data was created and no email was sent. No deployment was triggered because no valid target deployment or owned frontend domain could be established.

### Remaining blockers

1. Provide or configure the actual Vercel production URL and Render service URL; deploy the current repository revision to those services and confirm `/health` returns HTTP 200 JSON.
2. Confirm `PUBLIC_APP_URL` and Vercel rewrite destinations use those actual URLs, then rerun page refresh, API, report metadata, and OG image checks.
3. Complete the real AI, manual, optimization, lead, email, report, privacy, Supabase, rate-limit, and budget checks against staging/production without exposing credentials.
4. Run mobile Lighthouse on the confirmed production frontend and record all three scores before marking release verification complete.


- Day 4 secret-protection check: backend/.env and frontend/.env are ignored; no non-example .env files or credential/key paths are tracked; no secret-like VITE_* variable names were found in frontend source or its env example. Values were not read or printed.

## Current working-tree verification (2026-12-20)

Commands were run from the indicated directories on the current checkout:

| Area | Command | Result |
| --- | --- | --- |
| Backend lint | `python -m ruff check .` (`backend/`) | PASS — “All checks passed!” |
| Backend format | `python -m ruff format --check .` (`backend/`) | PASS — 42 files already formatted |
| Backend types | `python -m mypy app` (`backend/`) | PASS — no issues in 33 source files |
| Backend tests | `python -m pytest` (`backend/`) | PASS — 70 passed in 3.00s |
| Frontend lint | `npm run lint` (`frontend/`) | PASS — exit 0 |
| Frontend types | `npm run typecheck` (`frontend/`) | PASS — exit 0 |
| Frontend tests | `npm test` (`frontend/`) | BLOCKED before discovery — Vite/esbuild config startup failed with Windows `spawn EPERM`; 0 tests executed |
| Frontend production build | `npm run build` (`frontend/`) | BLOCKED before Vite config load — Windows esbuild startup failed with `spawn EPERM`; no bundle produced |

The GitHub Actions workflow is `.github/workflows/ci.yml`. It runs on pushes to `main` only (no `pull_request` trigger). The frontend build step was added in Task 5.3.2; the earlier GitHub Actions run predates that change and is not current CI evidence.

Screenshots, a confirmed live demo link, a demo video, deployed end-to-end verification, Lighthouse scores, live database/migration checks, live OpenAI extraction, and actual Resend delivery are **pending/unverified**. During the 2026-12-20 final audit, requests to the configured GitHub, Render, and Vercel URLs failed with a local `WebException`, so no current HTTP response was obtained. The latest recorded endpoint response data remains the 2026-12-18 check above.

## Day 5 closing audit (2026-12-20)

- Snapshot at the time of that audit: Git history contained six commits on four distinct dates, 2026-12-15 through 2026-12-18; `c6c4274` was then HEAD and local `main` was one commit ahead of `origin/main`. Later documentation commit `992793f` (2026-12-20) added a fifth distinct commit date and synchronized `main` with its recorded origin ref. No commit was created or backdated for this audit.
- `.github/workflows/ci.yml` runs on pushes to `main`; it has no `pull_request` trigger. It runs frontend lint, typecheck and Vitest, and backend Ruff, mypy and pytest. It does not run the production frontend build. The previous CI pass remains unverified as described above.
- Setup check: `npm ci --dry-run --ignore-scripts --no-audit --no-fund` passed against the checked-in frontend lockfile. `python -m pip check` passed under Python 3.10.11. The local frontend runtime was Node 24.18.0/npm 11.16.0; CI requests Node 20. Backend requirements use version ranges and there is no Python lockfile, so this was not a clean-environment reproducibility proof. No environment values were included in this check.
- `backend/.env` is present locally and ignored; its contents were not read. `frontend/.env` is absent. Only `.env.example` files are tracked. Git history path names contain no non-example `.env`, key, PEM, PFX/P12, or credentials files. Searches of tracked Git history found zero matches for checked OpenAI, Resend, credentialed Postgres URL, AWS access-key, and private-key patterns. This scan does not establish the safety of uninspected local values or unscanned credential formats.
- No screenshot or demo-video files are present in the workspace. Live deployment remains unverified; the 2026-12-18 checks found an HTTP 503 Render endpoint and an unrelated app at the probed Vercel hostname.

## Task 5.3.2 — Windows esbuild `spawn EPERM` diagnosis

Environment inspection on Windows:

- Node: `v24.18.1`; npm: `11.16.0`.
- Installed tree contains Vite 6.4.6 with esbuild 0.25.12 and Vitest 2.1.9 with nested Vite 5.4.21/esbuild 0.21.5. Both platform executables are present and run directly: esbuild 0.25.12 (10,617,344 bytes) and esbuild 0.21.5 (9,913,856 bytes).
- File and parent-directory ACLs include execute/read permission for the current user and `Users`; the binary did not appear missing or blocked by its ACL.
- PowerShell reports `CurrentUser` execution policy `RemoteSigned`. This controls PowerShell scripts, not native executable launches; it was not changed.
- A minimal Node `child_process.spawnSync` test trying to launch both `node.exe` and `esbuild.exe` returned `EPERM` for both. Vitest and Vite build fail at the same child-process spawn before Vite config loads or tests/build execute.

**Conclusion:** This is an environment-level restriction on child processes launched by Node in this execution environment, not an application defect or absent esbuild binary. The exact enforcement layer is not exposed here. No security policy, antivirus, permissions, or application files were changed to bypass it.

After adding `npm run build` to `.github/workflows/ci.yml`, frontend checks were rerun:

| Command | Actual result |
| --- | --- |
| `npm run lint` | PASS |
| `npm run typecheck` | PASS |
| `npm test` | BLOCKED before test discovery: Node could not spawn the esbuild service (`EPERM`); 0 tests executed |
| `npm run build` | BLOCKED during Vite config load with the same `EPERM`; no production bundle produced. The preceding `tsc -b` stage completed. |

The CI workflow now runs the build after lint, typecheck, and tests. Its hosted result cannot be verified from this environment; the previous recorded CI run predates this workflow edit.

### Manual PowerShell verification

Run from a normal developer PowerShell terminal in an environment where Node child processes are permitted. Do not run as Administrator or disable endpoint/security controls:

```powershell
Set-Location E:\llm-cost-optimizer\frontend
node --version
npm --version
npm ci
& .\node_modules\@esbuild\win32-x64\esbuild.exe --version
node -e 'const { spawnSync } = require("node:child_process"); const r = spawnSync(process.execPath, ["-e", "process.exit(0)"], { encoding: "utf8" }); console.log(JSON.stringify({ status: r.status, error: r.error?.code ?? null })); if (r.error) process.exitCode = 1;'
node -e 'const { spawnSync } = require("node:child_process"); const r = spawnSync("node_modules/@esbuild/win32-x64/esbuild.exe", ["--version"], { encoding: "utf8" }); console.log(JSON.stringify({ status: r.status, error: r.error?.code ?? null, stdout: r.stdout?.trim() })); if (r.error) process.exitCode = 1;'
npm run lint
npm run typecheck
npm test
npm run build
```

Record each actual exit code/output in this file. If Node still cannot spawn either child process in that normal terminal, ask the device administrator to diagnose the applicable application-control policy; do not weaken or bypass it.
