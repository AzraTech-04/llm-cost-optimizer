# Testing Strategy and Results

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

Day 2 closing audit (2026-12-16): repeated backend Ruff check, Ruff format check, mypy, and pytest; all passed (65 tests). Frontend ESLint and TypeScript passed. Vitest and production build again failed before test/build execution because esbuild child-process startup returned `spawn EPERM`; the frontend test suite and production bundle therefore remain unverified. A repository scan found no live credential patterns; its only credential-shaped match is a synthetic URL in a test. The database URL in `backend/.env.example` is now blank, `.env` files are ignored, and `.env.example` files remain tracked intentionally.

## Manual verification

- Backend API tests exercised `POST /api/v1/optimize` success and unknown-model 422 behavior through FastAPI's test client.
- No live provider request, Resend email, Supabase/Postgres migration or database operation, or browser-based visual review was performed for this task. Lead/report endpoints and Postgres query behavior were tested through the FastAPI client and mocked provider/database transports. Apply all three SQL migrations in order and verify a sender domain before deployment.
- Prices, quality tiers, cache assumptions, and committed-capacity terms remain subject to the verification/manual-review states described in [PRICING_SOURCES.md](PRICING_SOURCES.md) and [MODEL_TIERS.md](MODEL_TIERS.md).
