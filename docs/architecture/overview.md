# PrintFlow System Architecture

## Product boundary

PrintFlow is a multi-tenant SaaS platform for QR-based document printing. The initial market is India, with country, currency, timezone, and payment-provider boundaries designed for future international expansion.

## Applications

- Customer PWA: public storefront, document upload, print configuration, checkout, and order tracking.
- Merchant dashboard: branch, pricing, printer, order, staff, and subscription management.
- Super-admin: platform operations, tenant support, and audit visibility.
- Kiosk UI: locked-down touch interface reusing the customer order workflow.
- Windows Agent: authenticated local service that discovers printers and executes authorized jobs.

## Backend

Use a modular FastAPI application with domain modules and separate worker processes. Initial domains include identity, tenants, branches, storefronts, agents, printers, documents, pricing, orders, payments, subscriptions, print jobs, notifications, and administration.

## Data and asynchronous processing

PostgreSQL is the system of record. Tenant-owned rows carry tenant identity and are protected with server-derived authorization and PostgreSQL row-level security. Redis supports queue transport and ephemeral coordination; durable job state remains in PostgreSQL. Object storage is private and temporary.

## Trust boundaries

- The browser never determines authoritative prices or payment status.
- Razorpay webhooks are signature-verified and idempotently processed.
- Agents receive short-lived, narrowly scoped job authorization.
- Spooler acceptance is not represented as proof of physical paper output.
- Document deletion covers cloud objects, previews, temporary conversion files, and agent caches.

## Deployment

Deploy the Next.js application separately from the FastAPI API and worker processes. Use managed PostgreSQL, Redis, and private object storage. Maintain separate development, staging, and production environments.
