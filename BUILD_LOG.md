## Day 1 — 2026-12-15

**Hours worked:** Not recorded\
**Shipped today:** Initialized the React + TypeScript + Vite + Tailwind frontend and FastAPI backend; added `/health` and verified frontend proxy communication. Added architecture documentation, ESLint, TypeScript checks, Vitest, Ruff, mypy, pytest health coverage, and GitHub Actions CI. Built the responsive TokenWise landing page and `/optimizer` workload form with validation and localStorage persistence; kept model options provisional and omitted pricing/calculations. All frontend checks passed, including 17 tests and production build.\
**Learned:** No learning notes were recorded.\
**Stuck on:** Initial package downloads and esbuild launches were blocked by the sandbox; approved access resolved this.\
**Tomorrow:** No plan recorded.

## Day 2 — 2026-12-16

**Hours worked:** Under 2 hours\
**Shipped today:** Connected the workload form to `POST /api/v1/optimize`; added a responsive TokenWise results dashboard with backend cost summaries, model comparison, Recharts savings contributions, assumptions, edit flow, and Meterline/price-alert request paths. Added Meterline's additional 20% scenario to the backend response. Implemented server-side structured workload extraction, catalogue matching, inferred-field review markers, manual fallback, persistent Postgres rate limits and atomic $5/day budget reservations. Added TLS-protected Postgres report storage, server-side recalculation, public report retrieval by UUID, separate leads storage with RLS and browser-role access restrictions, and frontend saved-report loading. Added private lead capture with required email, optional company/role/spend band, intent-specific deduplication and rate limiting, and best-effort Resend report emails. For Task 2.9, added canonical public report URLs with server-rendered social metadata, a dynamic branded OG PNG endpoint, and report sharing controls. Ruff, format check, mypy and 65 backend tests passed; frontend ESLint and TypeScript passed. Vitest and the production build could not start esbuild (`spawn EPERM`); the elevated retry could not initialize because the approval service reported insufficient disk space.\
**Learned:** Today, I learned how different parts of a full-stack application work together, especially AI-based input processing, database integration, email services, and public report sharing. The most challenging part was understanding how to connect these features while maintaining data privacy and ensuring everything works correctly. I also realized the importance of testing each feature before moving to the next task.\
**Stuck on:** Frontend Vitest and build could not start esbuild (`spawn EPERM`). The elevated retry did not run because the approval service could not initialize with insufficient disk space.\
**Tomorrow:** Focus on frontend and backend testing, security checks, fixing potential bugs, and improving the overall user experience before deployment.
