# Architecture

## Current architecture

The repository contains two independently runnable applications. The React + TypeScript client is served by Vite and styled with Tailwind CSS. The Python API uses FastAPI and Pydantic Settings. The only implemented API behavior is `GET /health`; the frontend requests it through Vite's `/api` proxy. The proxy removes the `/api` prefix and forwards to the backend on port 8000.

Backend packages reserve separate locations for API routes, schemas, services, AI extraction, a deterministic cost engine, and database integration. Those domains are scaffolding only. No AI provider, cost calculation, or database connection is implemented.

## Architecture diagram

```mermaid
flowchart LR
    Browser[React + TypeScript frontend]
    Vite[Vite dev server and /api proxy]
    API[FastAPI application]
    Health[GET /health]
    Browser -->|GET /api/health| Vite
    Vite -->|rewrites to GET /health| API
    API --> Health
```

## Proposed data flow

This describes a future direction, not implemented behavior:

1. A user submits model usage data in the browser.
2. The frontend sends a typed request to a FastAPI route. In production, the frontend would use the deployed API origin; Vite's proxy is for local development.
3. Pydantic schemas validate and normalize the request at the API boundary.
4. A service coordinates any extraction and deterministic cost-engine operations. AI extraction, if added, should produce structured data for validation; deterministic code should own arithmetic and reproducible results.
5. The service reads or writes Supabase PostgreSQL through a server-side data access layer when persistence is added.
6. The API returns a typed response for the frontend to render.

No user-submission route, extraction, calculation, persistence, or authentication exists today.

## Stack justification

- **React, TypeScript, and Vite** provide a small browser application with typed client code and a quick development/build loop.
- **Tailwind CSS** provides utility-based styling without introducing a component framework.
- **Python, FastAPI, and Pydantic** provide typed API handlers, request/response validation, and generated API documentation.
- **Supabase PostgreSQL** is the selected future relational store. Database access is intentionally not configured yet.
- **Vitest and pytest** keep the frontend and backend checks close to each application and run independently.

## Open decisions

- Product requirements, data model, authentication, deployment topology, and production CORS/API origin are not specified yet.
- No interviews, pricing research, benchmarks, or usage assumptions have been collected for this repository.
