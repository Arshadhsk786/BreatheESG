# Tradeoffs and Exclusions

To meet the 4-day MVP timeframe while keeping the code production-oriented, several features were intentionally simplified or omitted.

## 1. Asynchronous Task Processing (Excluded)
**What:** Offloading CSV/JSON parsing and normalization to a Celery worker pool using Redis/RabbitMQ.
**Why:** Adds significant DevOps overhead (requires running a worker container and a message broker container). 
**Risk:** If a user uploads a massive 100MB CSV, the HTTP request will timeout and crash the web server thread.

## 2. Dynamic Emission Factors (Simplified)
**What:** A robust ESG system pulls emission factors from databases like EPA, DEFRA, or Ecoinvent, which change by year, region, and specific activity code.
**Why:** Implementing a full emission factor matching engine is a multi-month project. We simplified this to a static `EmissionFactor` model matched loosely by `source_type` and `unit`.
**Risk:** CO2e calculations in this MVP are estimations and lack the rigorous traceability required for actual regulatory compliance reporting.

## 3. Row-Level Multi-Tenancy Middleware (Excluded)
**What:** Automatically appending `WHERE organization_id = X` to every database query using a custom Django DB Manager or Middleware, similar to `django-tenant-schemas`.
**Why:** Overengineering for a small MVP. We currently handle multi-tenancy manually by filtering in the DRF `get_queryset()` methods.
**Risk:** A developer could accidentally forget to add `.filter(organization=request.user.organization)` in a new view, causing a data leak across tenants.
