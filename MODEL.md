# Data Model Architecture

The BreatheESG ingestion platform uses a structured relational database model designed for multi-tenancy, auditability, and traceability.

## Core Entities

### Organization & User (`organizations` app)
- **Organization:** The root tenant. All ESG data is scoped to an organization.
- **User:** Extended Django user model tied to an Organization. Supports roles (`ADMIN`, `ANALYST`).

### Data Ingestion (`ingestion` app)
- **DataSource:** Represents a specific configuration for incoming data (e.g., SAP Global Fuel Export, ConEd Utility Data). Contains `source_type` which drives the parsing logic.
- **RawUpload:** Represents a single upload event (file or API payload). Tracks the status (`PENDING`, `PROCESSED`, `FAILED`), who uploaded it, and when.

### Emissions Core (`emissions` app)
- **EmissionFactor:** A reference table used for converting raw operational data (e.g., liters of diesel, kWh of electricity) into CO2 equivalent (CO2e) values.
- **NormalizedEmissionRecord:** The central table of the application. 
  - *Traceability:* Links back to the `RawUpload` and stores the `source_reference` (e.g., original row ID or meter number).
  - *Normalization:* Stores both the `original_value`/`original_unit` and the mathematically converted `normalized_value`/`normalized_unit` (e.g., gallons to liters).
  - *Calculated Value:* Stores the final computed `co2e_value`.
  - *Review State:* Contains `approval_status` (PENDING, APPROVED, REJECTED) and anomaly flags (`suspicious_flag`, `suspicious_reason`).

### Review & Audit (`reviews` & `audit` apps)
- **ReviewDecision:** Explicitly tracks when an analyst makes a decision on a record. Allows capturing notes and rationale.
- **AuditLog:** A generic log attached to `NormalizedEmissionRecord`. It stores a JSON snapshot of the `before` and `after` states of a record whenever it changes.

## Normalization Flow
1. **Raw Data** comes in via `RawUpload`.
2. **IngestionService** reads the file and delegates to the appropriate parser (e.g., `_parse_sap_csv`).
3. **NormalizationService** standardizes units (e.g., converting 'gallons' to 'liters' for fuel).
4. **AnomalyDetectionService** runs business rules on the row to flag it if it's suspicious (e.g., negative values).
5. The final sanitized record is saved as a `NormalizedEmissionRecord` ready for human review.
