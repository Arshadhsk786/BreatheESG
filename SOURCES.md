# Enterprise Data Sources Context

This document outlines the reasoning behind the sample data structures generated for this MVP, based on real-world ESG data ingestion challenges.

## 1. SAP Fuel / Procurement Export (`sample_sap_data.csv`)
**Context:** Many manufacturing and logistics enterprises use SAP for ERP. Data exported from SAP GUI or automated jobs often has quirks.
- **Quirks modelled:** 
  - German column headers (e.g., `Menge` for Quantity, `Einheit` for Unit) are extremely common in older or global SAP instances.
  - Inconsistent units (Liters, Gallons, m3 mixed together).
  - Negative quantities (representing reversals or corrections in the procurement system). Our `AnomalyDetectionService` explicitly flags negative fuel quantities for review.

## 2. Utility Electricity Data (`sample_utility_data.csv`)
**Context:** Corporate real estate teams often pull CSVs from utility portals (e.g., ConEdison, PG&E) to track Scope 2 emissions.
- **Quirks modelled:**
  - Extremely high spikes (e.g., millions of kWh). In reality, this often happens when a utility portal aggregates a year's worth of data into a single line item, or if a meter rolls over. Our anomaly engine flags usage > 1M.
  - String errors in numeric fields (e.g., "error" or "N/A" instead of a reading).

## 3. Corporate Travel Data (`sample_travel_data.json`)
**Context:** Companies use platforms like Concur or Navan (formerly TripActions) for travel. APIs return JSON payloads for Scope 3 (Category 6) business travel emissions.
- **Quirks modelled:**
  - Missing distance or zero distance flights (often caused by booking cancellations that remain in the API payload).
  - Missing origin/destination airport codes. Since CO2e models for flights depend heavily on short-haul vs long-haul distances between specific IATA codes, missing codes represent a severe data quality issue requiring analyst review.
