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

## Day 3 — 2026-12-17

**Hours worked:** Under 4 hours\
**Shipped today:** Completed the MVP audit, security/privacy audit, and end-to-end/API journey review for Tasks 3.1–3.3. Enforced the configured intake description limit and masked client-supplied workload IDs on new and existing public report reads. Added prompt-injection, configured-limit, PII-masking, and mocked full API journey regression tests. Improved keyboard focus visibility, selected text contrast/readability, common action target height, and the landing headline sizing for narrow screens. Final backend verification passed: Ruff, format check, mypy, and 70 pytest tests. Frontend lint and typecheck passed. Frontend Vitest and Vite production build remained blocked by Windows esbuild `spawn EPERM`; no Lighthouse scores were obtained.\
**Learned:** Today, I learned that building a functional application is not enough; testing, security and reliability are equally important. I gained a better understanding of rate limiting, API security, data privacy and end-to-end testing. I also understood how accessibility and responsive design contribute to a better user experience.\
**Stuck on:** The challenging part was understanding the security checks and verifying that all the frontend and backend features worked together correctly. I also had to understand the difference between passing automated tests and verifying actual external service integrations. Frontend Vitest/build remained blocked by esbuild `spawn EPERM`; browser viewport and Lighthouse verification, plus live Supabase, OpenAI and Resend checks, remain outstanding.\
**Tomorrow:** Deploy the backend on Render and the frontend on Vercel, configure the production environment variables, and verify the complete application in a live environment.

## Day 4 - 2026-12-18

**Hours worked:** 1-2 hours\
**Shipped today:** Reviewed Tasks 4.1-4.3 and today's Git history; no commits were recorded on 2026-12-18, and today's changes remain uncommitted. Prepared Render and Vercel deployment configuration and documented dashboard settings. Checked the expected Render and Vercel URLs: the Render health endpoint returned HTTP 503, while `tokenwise.vercel.app` serves an unrelated cryptocurrency dashboard. Confirmed the public GitHub deployments list is empty. Local frontend lint, typecheck, 33 tests, and production build passed; backend Ruff, mypy, and 70 tests passed. Updated README.md and TESTS.md with observed results and blockers. No production lead, email, or database writes were made; no deployment was triggered.\
**Learned:** Today, I learned how to deploy a full-stack application using Render and Vercel, configure production environment variables, and verify live integrations.\
**Stuck on:** The challenging part was understanding production configurations and ensuring the frontend, backend and external services worked together correctly. The actual deployment URLs remain unconfirmed; the probed Render service returned 503 and the probed Vercel site is unrelated. This blocked live integrations and Lighthouse.\
**Tomorrow:** I plan to complete the technical and entrepreneurial documentation, review customer feedback, and prepare the project for final submission.
