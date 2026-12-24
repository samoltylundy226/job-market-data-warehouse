# Job Market Data Warehouse & ETL Pipeline

End-to-end SQL Data Warehouse & Data Marts ETL pipeline built with **DuckDB**, **MotherDuck**, **Docker**, and **Apache Airflow** (following Luke Barousse's *SQL for Data Engineering — Project #2*).

## Project Structure

```text
job-market-data-warehouse/
├── 01_create_tables_dw.sql        # Star schema DDL (company_dim, skills_dim, job_postings_fact, skills_job_dim)
├── 02_load_schema_dw.sql          # Extract & load CSVs from GCS (or local data/raw/)
├── 03_create_flat_mart.sql        # flat_mart.job_postings (nested skills_and_types structs)
├── 04_create_skills_mart.sql      # skills_mart (dim_skill, dim_date_month, fact_skill_demand_monthly)
├── 05_create_priority_mart.sql    # priority_mart (priority_roles, priority_jobs_snapshot)
├── 06_update_priority_mart.sql    # priority_mart incremental MERGE INTO update
├── build_dw_marts.sql             # Master DuckDB CLI build script
├── run_pipeline.py                # Python runner for Docker / MotherDuck
├── airflow/dags/
│   └── job_market_dw_dag.py       # Apache Airflow DAG (01 -> 06)
├── data/raw/                      # Downloaded GCS CSVs (gitignored)
├── Dockerfile                     # ETL container
├── Dockerfile.airflow             # Apache Airflow container
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## How to Run

### 1. Docker + MotherDuck (Recommended)
Make sure `.env` has `DUCKDB_PATH=md:job_market_dw` and `MOTHERDUCK_TOKEN=...`, then run:
```bash
docker compose up --build --exit-code-from etl
```

### 2. Apache Airflow UI (`http://localhost:8080`)
```bash
docker compose --profile airflow up --build
```

### 3. Local DuckDB CLI (Same as YouTube Video)
```bash
duckdb data/job_market_dw.duckdb -c ".read build_dw_marts.sql"
```
