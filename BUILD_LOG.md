# Build Log — TokenWise

## Day 1 — 2026-12-15

**Hours worked:** Under 3 hours

**Shipped today:** Started by understanding the assignment and planning how to build TokenWise. I decided to use React, TypeScript and Tailwind CSS for the frontend and Python with FastAPI for the backend. Set up the project structure, connected the frontend and backend, and configured GitHub Actions. Built the landing page and workload input form with validation and local storage so that users do not lose their entered data after refreshing the page. Ran the initial frontend checks, and all 17 tests passed along with the production build.

**Learned:** Having a clear project structure from the beginning makes development easier. Breaking the project into smaller tasks also helps me focus on one feature at a time instead of trying to build everything together.

**Stuck on:** Faced some issues while installing dependencies and running esbuild because of environment restrictions. Resolved them after getting the required permissions.

**Tomorrow:** Work on the cost calculation engine, results dashboard, model pricing and AI-powered workload input.

---

## Day 2 — 2026-12-16

**Hours worked:** Under 2 hours

**Shipped today:** Worked on the main functionality of TokenWise. Connected the workload form to the backend cost calculation API and built the results dashboard to display monthly costs, potential savings, model comparisons and charts. Added the separate Meterline discount calculation. Implemented AI-powered workload extraction with editable fields and a manual input option. Added rate limiting and a daily AI spending limit of $5. Also implemented report storage, lead capture, email delivery through Resend and public report sharing. Completed 65 backend tests successfully.

**Learned:** Connecting different services is more challenging than building individual features. I understood why AI-generated data needs to be validated before using it in calculations. I also learned the importance of testing each feature immediately after implementing it instead of leaving all testing until the end.

**Stuck on:** Frontend tests and the production build failed because of an esbuild `spawn EPERM` error. Insufficient disk space also prevented another attempt at running the checks.

**Tomorrow:** Review the completed features, improve security, test the application flow and fix any UI or functionality issues.

---

## Day 3 — 2026-12-17

**Hours worked:** Under 4 hours

**Shipped today:** Focused mainly on testing, security and improving the user experience. Added input limits, improved privacy protection for public reports and tested how the application handles invalid inputs and prompt injection. Improved keyboard navigation, text contrast, button accessibility and responsiveness on smaller screens. Ran backend tests, linting and type checks. All 70 backend tests passed, and frontend linting and TypeScript checks were successful.

**Learned:** Building a working feature is only one part of development. It is equally important to check how the application behaves when something goes wrong. I also understood the difference between testing with mocked services and testing actual integrations in a live environment.

**Stuck on:** The esbuild error was still preventing frontend tests and production builds. Live integration testing and Lighthouse checks were also pending.

**Tomorrow:** Prepare the frontend and backend for deployment using Vercel and Render and configure the required environment variables.

---

## Day 4 — 2026-12-18

**Hours worked:** 1–2 hours

**Shipped today:** Prepared the deployment configuration for the frontend and backend. Used GitHub Copilot to help configure Render and Vercel and understand the deployment process. Reviewed the environment variables and production settings required for the application. Tried checking the expected deployment URLs, but the backend returned a 503 error, and the expected frontend URL belonged to another application. The actual deployment was not completed today.

**Learned:** I understood that running an application locally and deploying it are two different things. Even when the code works locally, incorrect environment variables, service configuration or deployment URLs can prevent it from working online.

**Stuck on:** Could not confirm the production URLs or complete the deployment. This also delayed live database, email and AI integration testing.

**Tomorrow:** Work on the remaining project documentation, review the assignment requirements and continue resolving deployment issues.

---

## Day 5 — 2026-12-19

**Hours worked:** 1 hour

**Shipped today:** Focused on the documentation and business side of TokenWise. Reviewed the architecture, pricing sources, testing documentation, go-to-market strategy, unit economics, landing page content and product metrics. Prepared questions and templates for customer interviews. Also checked the Git history, GitHub Actions configuration and whether sensitive environment files were excluded from the repository. Backend checks passed with 70 tests, along with frontend linting and type checking.

**Learned:** While working on the business documents, I understood that building a product is not just about writing code. It is also important to understand who will use it, what problem it solves and whether people would actually find it useful. Financial estimates and assumptions need to be validated with real customer feedback.

**Stuck on:** Customer interviews, final deployment, screenshots and the demo video were still pending. The frontend testing issue was also unresolved.

**Tomorrow:** Complete the deployment, verify the live application, resolve the remaining testing issues and prepare the final submission materials.

---

## Day 6 — 2026-12-20

**Hours worked:** Under 2 hours

**Shipped today:** Completed the production deployment of TokenWise using Vercel for the frontend and Render for the backend. Configured Supabase and resolved a database connection issue related to SSL certificate verification. Successfully tested report generation, database storage, AI workload extraction, email delivery and public report sharing on the live application.

Reviewed model pricing and added provisional task-specific quality tiers to enable model downgrade and routing recommendations. Resolved the frontend testing issue by running the checks outside the restricted environment.

The final verification included:

- 74 backend tests passed.
- 33 frontend tests passed.
- Frontend production build completed successfully.
- No npm vulnerabilities were reported.
- Mobile Lighthouse performance scores were 91 for the landing page and 90 for the optimizer.
- Both pages met the required accessibility and best practices scores.

Also reviewed the project documentation and identified the remaining submission requirements.

**Learned:** The database connection issue helped me understand how SSL certificates and secure database connections work in a production environment. I also learned that passing automated tests does not necessarily mean every feature will work after deployment. Testing the complete application with real services is important before considering a project ready for release.

**Stuck on:** The database connection initially failed because of the SSL certificate configuration, but it was resolved. Customer interviews, screenshots and the demo video are still pending. Model quality recommendations are based on engineering judgment and provider information rather than independently measured benchmark results.

**Tomorrow:** Complete the remaining submission materials, review all documentation, verify the latest production deployment, check GitHub Actions and submit the assignment.