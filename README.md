# PrintFlow

PrintFlow is an India-first, global-ready SaaS platform for QR-based document printing. Customers upload and configure documents from a browser, merchants manage print operations, and a locally installed desktop agent communicates with printers.

## Repository layout

- `apps/web` — Next.js application for customer, merchant, admin and kiosk experiences.
- `apps/desktop-agent` — Windows desktop agent (introduced in a later Phase 0 milestone).
- `backend` — FastAPI modular backend and asynchronous workers.
- `packages` — Shared UI, API client, contracts and validation packages.
- `infrastructure` — Local development and deployment resources.
- `docs` — Architecture, API, database, security and operational documentation.

## Prerequisites

- Node.js 22.x and pnpm 10.x
- Python 3.12+
- .NET 10 SDK
- Docker Desktop

## Local development

### Web application

```bash
corepack enable
pnpm install
pnpm dev:web
```

### Backend API

```bash
python -m venv backend/.venv
# Activate the environment, then:
python -m pip install -e "backend[dev]"
uvicorn app.main:app --app-dir backend --reload
```

The API liveness endpoint is available at `http://localhost:8000/api/v1/health/live`; OpenAPI is at `http://localhost:8000/api/v1/openapi.json`.

## Configuration

Copy `.env.example` to a local environment file and configure development-only values. Never commit populated environment files or production credentials.

## Engineering principles

- All merchant-owned data is tenant-scoped.
- Payment authorization is server-side and webhook-verified.
- Print jobs are idempotent and recoverable.
- Document contents are temporary and subject to strict retention.
- CI checks must not be bypassed or marked successful when they fail.

## Project status

Phase 0 foundation is under active development. Features are only considered delivered after implementation and passing acceptance tests.
