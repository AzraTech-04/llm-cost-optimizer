# Build Log

Daily entries use the same fields: hours worked, shipped, learned, blockers, and next plan. “Not recorded” means the source notes did not contain that information; no retrospective estimate has been added.

## Day 1 — 2026-12-15

**Hours worked:** Not recorded

**Shipped today:** Initialized the React + TypeScript + Vite + Tailwind frontend and FastAPI backend; added `/health` and verified frontend proxy communication. Added architecture documentation, ESLint, TypeScript checks, Vitest, Ruff, mypy, pytest health coverage, and GitHub Actions CI. Built the responsive landing page and `/optimizer` workload form with validation and localStorage persistence; kept model options provisional and omitted pricing/calculations. Recorded frontend checks passed, including 17 tests and production build.

**Learned:** Not recorded.

**Stuck on:** Initial package downloads and esbuild launches were blocked by the sandbox; approved access resolved this.

**Tomorrow:** Not recorded.

## Day 2 — 2026-12-16

**Hours worked:** Under 2 hours

**Shipped today:** Connected workload submission to `POST /api/v1/optimize`; added the results dashboard, model comparison, savings chart, assumptions, edit flow, and Meterline/price-alert request paths. Added the separate Meterline 20% scenario. Implemented structured workload extraction, catalogue matching, inferred-field markers, manual fallback, persistent Postgres rate limits and atomic `$5/day` budget reservations. Added TLS-protected report storage and server-side recalculation, public report retrieval, separate lead storage, lead rate limiting, and best-effort Resend report emails. Added canonical report URLs, server-rendered social metadata, a dynamic OG PNG endpoint, and sharing controls. Recorded Ruff, format check, mypy and 65 backend tests passed; frontend ESLint and TypeScript passed. Vitest/build could not start esbuild (`spawn EPERM`); the elevated retry did not run because the approval service reported insufficient disk space.

**Learned:** The original notes say the work connected AI-based input processing, database integration, email services, and public sharing, with privacy and integration as the main challenges. They also record the lesson to test features as they are added.

**Stuck on:** Frontend Vitest and build were blocked by Windows esbuild `spawn EPERM`; the elevated retry did not run.

**Tomorrow:** Test frontend/backend behavior, review security and UX, and prepare for deployment.

## Day 3 — 2026-12-17

**Hours worked:** Under 4 hours

**Shipped today:** Completed MVP, security/privacy, and API-journey review for Tasks 3.1–3.3. Enforced the configured intake description limit and replaced client-supplied workload IDs with opaque labels on public report reads. Added prompt-injection, configured-limit, PII-masking, and mocked API-journey regression tests. Improved keyboard focus visibility, selected-text contrast, common action target height, and narrow-screen headline sizing. Recorded backend Ruff, format check, mypy, and 70 pytest tests passed; frontend lint and typecheck passed. Vitest/build remained blocked by Windows esbuild `spawn EPERM`.

**Learned:** The original notes record that testing, security, reliability, data privacy, and accessibility matter alongside implementation, and that mocked automated tests differ from live integration checks.

**Stuck on:** Frontend Vitest/build remained blocked; viewport/Lighthouse and live Supabase, OpenAI, and Resend checks were not completed.

**Tomorrow:** Deploy the backend on Render and frontend on Vercel, configure production environment values, and verify the live application.

## Day 4 — 2026-12-18

**Hours worked:** 1–2 hours

**Shipped today:** Used GitHub Copilot to prepare Render and Vercel deployment configuration and dashboard instructions. This was deployment preparation only; a manual deployment was not completed. Checked the expected public URLs: Render returned HTTP 503, while `tokenwise.vercel.app` served an unrelated cryptocurrency dashboard. The public GitHub deployments list was empty. No production lead, email, or database writes were made, and no deployment was triggered. No frontend test/build result is attributed to this day because the earlier notes conflict about those results.

**Learned:** Deployment preparation and configuration checks do not establish that an application has been deployed or that its live integrations work. The URL checks did not verify a working TokenWise deployment.

**Stuck on:** Actual deployment URLs were unconfirmed; the probed Render endpoint returned 503 and the Vercel hostname was unrelated. This blocked live integration and Lighthouse checks.

**Tomorrow:** The original plan was to complete technical and entrepreneurial documentation, review customer feedback, and prepare the submission. Entrepreneurial documentation is outside this engineering-doc task.

## Day 5 — 2026-12-20

**Hours worked:** Not recorded; awaiting the author's actual total. No time estimate has been inferred.

**Shipped today:** Audited the engineering and entrepreneurial documents against the stated assignment, checked word counts and internal consistency, and updated GTM, unit-economics assumptions, pending interview templates, landing-copy proposal, product metrics, and this closing audit. Verified Git dates/status, CI workflow scope, ignored local environment paths, tracked history paths, and credential-pattern scans without reading local environment values. The current-session checks recorded earlier today: backend Ruff and mypy passed, pytest passed 70 tests, frontend lint and typecheck passed; Vitest failed during esbuild startup with `spawn EPERM` before discovery, and frontend production build was not run.

**Learned:** Keep evidence and assumptions separate. The provider registry's last full review is dated 2026-12-15 and needs a fresh audit; the financial model is illustrative until actual costs, customer willingness-to-pay, and conversion data exist.

**Stuck on:** Three customer interviews have not been conducted. There is no confirmed deployment URL, screenshot set, or demo video. Frontend Vitest startup remains blocked by `spawn EPERM`. The historical GitHub Actions pass is documented but could not be independently opened in this audit; the CLI is unavailable. Its recorded 2026-12-16 date is compatible with the referenced commit's 2026-12-16 UTC timestamp.

**Tomorrow:** Conduct genuine customer interviews, verify a real deployment and live integrations, refresh provider pricing/model data, resolve frontend test startup, and capture genuine screenshots/demo evidence. Do not begin another assignment task until this one is closed.

## Day 6 — 2026-12-20 (final audit; date confirmed by author)

**Hours worked:** Pending confirmation. The author has not confirmed the actual total; no estimate recorded.

**Shipped today:** Completed the final assignment compliance audit and diagnosed the Windows esbuild `spawn EPERM`: both installed esbuild executables run directly, but a minimal Node child-process test fails with `EPERM`. Added `npm run build` to the frontend GitHub Actions job and updated the test record with actual results and safe manual PowerShell commands. Backend Ruff, format check, mypy, and pytest passed (70 tests); frontend lint and typecheck passed; Vitest and Vite build remain blocked at child-process startup. Reviewed deployment URLs, Git history, CI, setup files, and secret paths without reading local environment values. No application code/features were changed, no security controls were bypassed, no deployment was triggered, and no commit was created.

**Learned:** Passing backend checks and frontend lint/type checks do not prove a production release. Local frontend tests/build, current public URL verification, live integrations, and mobile Lighthouse remain separate evidence requirements.

**Stuck on:** Node cannot spawn child processes in this execution environment, so Vitest and the production build cannot run here; the exact enforcement layer is not exposed. Network requests to the repository and configured production URLs failed, so visibility/live health remain unverified. Lighthouse is unavailable because its CLI is not installed and there is no confirmed reachable TokenWise URL. Customer interviews and screenshot/demo evidence remain absent. Git history has five distinct commit dates. The log has six numbered entries; Day 5 and Day 6 both carry 2026-12-20, with the Day 6 date confirmed by the author. Day 5 hours/date confirmation is still pending.

**Tomorrow:** Run the listed PowerShell checks in a normal developer environment where Node child processes are permitted; confirm the hosted CI run after the workflow update; confirm Day 5 and Day 6 working-hour totals; conduct the three genuine interviews; verify deployment and Lighthouse; capture genuine screenshots and a demo video. No security controls are to be weakened.
