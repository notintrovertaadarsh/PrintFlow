# Contributing to PrintFlow

## Workflow

1. Branch from `develop` using `feature/<short-description>` or `fix/<short-description>`.
2. Keep pull requests focused and include tests for behavior changes.
3. Do not push directly to `main` or bypass required checks.
4. Update documentation and API contracts when interfaces change.
5. Request review before merging.

## Local checks

- Web: `pnpm --filter @printflow/web lint`, `typecheck`, and `build`.
- Backend: from `backend`, run `ruff check .`, `ruff format --check .`, and `pytest`.
- Desktop agent: run `dotnet format --verify-no-changes`, `dotnet build`, and `dotnet test` when the agent project is introduced.

## Database changes

Use Alembic migrations. Never edit a migration already applied to a shared environment. Review both upgrade and downgrade behavior and test against PostgreSQL.

## Security

Never commit credentials, customer documents, production data, or populated environment files. Report vulnerabilities privately using the process in `SECURITY.md`.
