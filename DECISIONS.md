# Architectural Decisions

This document outlines the key architectural decisions made while building the BreatheESG ingestion platform MVP.

## 1. Monorepo Structure
We opted for a split `backend/` and `frontend/` folder structure in the same repository.
- **Why:** Simplifies development for a 4-day MVP. Allows full-stack PRs and shared understanding of data contracts without managing submodules or separate repos.

## 2. Service Layer Architecture in Django
Instead of putting business logic (parsing CSVs, converting units, detecting anomalies) inside Django Models or REST Views, we created dedicated `services.py` modules.
- **Why:** Views should only handle HTTP logic. Models should only handle database mapping. Services make the business logic easily testable, reusable, and decoupled from the web framework.

## 3. Synchronous Ingestion for MVP
The MVP processes file uploads synchronously within the HTTP request cycle.
- **Why:** Avoids the overhead of setting up Celery, Redis, and message queues. For realistic initial test sets (thousands of rows), modern Python can parse CSVs quickly enough.
- **Future:** If files scale to millions of rows (50MB+), this MUST be migrated to an async task queue (e.g. Celery).

## 4. Normalized Data Strategy
We store BOTH the original data (`original_value`, `original_unit`) and the normalized data.
- **Why:** Auditability. If an emission factor is updated or a normalization bug is found, we need the original source truth to recalculate. You should never overwrite the raw customer data.

## 5. JSON vs relational Audit Logs
The `AuditLog` table stores state changes as JSON payloads rather than mapping out specific columns.
- **Why:** Provides maximum flexibility. If we add new fields to the `NormalizedEmissionRecord`, the audit log automatically tracks them without schema migrations.
