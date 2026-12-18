# Job Market Data Warehouse & ETL Pipeline

A production-structured **Data Warehouse & ETL Pipeline** built with **DuckDB**, **SQL**, and **Python** (inspired by Luke Barousse's *SQL for Data Engineering — Project #2*).

It ingests raw job posting CSVs, cleans and standardizes them in a staging layer, models them into a **Star Schema** data warehouse with idempotent upserts, and builds three analytical data marts (**Flat Table Mart**, **Skills Mart**, and **Priority Mart**) backed by automated validation checks and pytest tests.

---

## Project Structure

```text
job-market-data-warehouse/
├── data/               # Sample CSV datasets & data documentation
├── config/             # Environment config template & Settings loader
├── sql/                # Layered SQL (01_raw -> 07_validation)
├── src/                # Python ingestion, SQL runner, orchestration & monitoring
├── tests/              # Pytest suite (ingestion, warehouse, marts, incremental)
├── docs/               # Architecture, ERD, data dictionary & workflow docs
├── powerbi/            # Power BI connection & mart usage notes
├── logs/               # Pipeline execution logs
├── build_dw_marts.sql  # DuckDB CLI SQL entrypoint
├── run_pipeline.py     # Python CLI entrypoint
└── requirements.txt    # Python dependencies
```

---

## Quick Start

1. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure environment (optional)**
   Copy `config/config.example.env` to `.env` if you want to customize paths or thresholds.

3. **Run the ETL pipeline**
   ```bash
   python run_pipeline.py
   ```
   Or override defaults via CLI flags:
   ```bash
   python run_pipeline.py --db-path data/job_market_dw.duckdb --data-dir data/sample --min-demand 2
   ```

4. **Run the test suite**
   ```bash
   pytest -v
   ```

---

## Data Marts Built

| Mart | Table(s) | Purpose |
|---|---|---|
| **Flat Table Mart** | `flat_mart.job_postings_flat` | Denormalized wide table with nested `required_skills` struct arrays for zero-join BI queries. |
| **Skills Demand Mart** | `skills_mart.dim_skills`, `skills_mart.dim_date_month`, `skills_mart.fact_skill_demand_monthly` | Monthly star schema with additive posting counts across remote, health insurance, and degree flags. |
| **Priority Snapshot Mart** | `priority_mart.priority_roles`, `priority_mart.priority_jobs_snapshot` | Target role tracking via incremental `MERGE INTO` upserts, inserts, and deletes. |
