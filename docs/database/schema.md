# Phase 0 Database Schema

## Initial migration

Revision `0001_initial` creates:

- `users`: global login identities.
- `tenants`: merchant organizations and regional defaults.
- `memberships`: user-to-tenant roles.
- `branches`: physical shop locations.
- `storefronts`: public QR entry points.
- `agents`: registered desktop installations.
- `printers`: printer queues registered by an agent.
- `audit_logs`: security and administrative event metadata.

UUID primary keys are used throughout. Tenant and branch relationships use composite foreign keys where necessary to prevent cross-tenant references.

## Row-Level Security

PostgreSQL RLS is enabled and forced for tenant-owned tables. The request transaction must set `app.tenant_id` using a tenant identifier derived from a verified server-side membership.

Use `set_tenant_context(session, tenant_id)` only after authenticating the user and validating that the membership is active. The value is transaction-local and does not persist on pooled connections.

The runtime database role must not own protected tables and must not have `BYPASSRLS`. Schema migrations should run with a separate migration role. Production super-admin access requires a separately controlled and audited database pathway.

## Migration policy

- Never modify an applied revision.
- Add a new Alembic revision for every schema change.
- Test upgrade and downgrade against PostgreSQL.
- Use expand-and-contract migrations for changes to live data.
- Keep audit metadata free of passwords, tokens, signed URLs, and document contents.
