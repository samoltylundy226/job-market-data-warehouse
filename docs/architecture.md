# Architecture

This project implements a layered **Medallion-style Data Warehouse & ETL Pipeline** in **DuckDB** orchestrated by Python.

```mermaid
flowchart LR
    CSV["Raw CSVs (data/sample)"] --> RAW["01_raw (raw.*)"]
    RAW --> STG["02_staging (staging.*)"]
    STG --> WH["03_warehouse (Star Schema)"]
    WH --> FLAT["04_flat_mart (flat_mart.*)"]
    WH --> SKILLS["05_skills_mart (skills_mart.*)"]
    SKILLS --> PRIO["06_priority_mart (priority_mart.*)"]
    WH --> VAL["07_validation (validation.*)"]
    FLAT --> VAL
    PRIO --> VAL
```

## Layers
1. **Raw (`raw.*`)**: Direct CSV ingestion via `read_csv_auto`.
2. **Staging (`staging.*`)**: Type casting, whitespace trimming, deduplication (`QUALIFY ROW_NUMBER()`), and annualized salary normalization (`hourly * 2080`).
3. **Warehouse (`warehouse.*`)**: Star Schema (`dim_company`, `dim_skill`, `fact_job_postings`, `bridge_job_skills`) with primary keys and idempotent `ON CONFLICT DO UPDATE` upserts.
4. **Data Marts (`flat_mart.*`, `skills_mart.*`, `priority_mart.*`)**: Purpose-built analytical tables for BI reporting and skill prioritization.
5. **Validation (`validation.*`)**: Automated integrity checks (row counts, referential integrity, non-negative salaries).
