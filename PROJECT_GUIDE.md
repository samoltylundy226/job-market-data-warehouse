# Job Market Data Warehouse & ETL Pipeline — Complete Project Guide

> **Subject:** Data Engineering — Cambodia Academy of Digital Technology (CADT / IDT)  
> **Processing Mode:** Scheduled Daily **Batch ETL** with Incremental `MERGE INTO` Updates  
> **Inspired By:** Luke Barousse — *SQL for Data Engineering (Project #2: Data Warehouse & Mart Build)* + Docker & Apache Airflow

---

## 1. Project Overview & Problem Statement

### Why This Project Exists
Raw tech job-posting records live in four large, separate CSV files (`~369 MB` total):
- `job_postings_fact.csv` (`256.09 MB`)
- `skills_job_dim.csv` (`70.92 MB`)
- `company_dim.csv` (`41.92 MB`)
- `skills_dim.csv` (`0.01 MB`)

Querying raw CSV files directly causes major analytical problems:
1. **Slow, repetitive joins:** Analysts must join four raw files on every query.
2. **Row duplication:** Joining job postings directly to skills multiplies each job row by its number of skills, distorting job counts and average salaries.
3. **Hard-to-track priorities:** When business hiring priorities change, rebuilding the entire database from scratch is inefficient and error-prone.

### What We Built
An automated, containerized **SQL + Python Batch ETL Pipeline** that loads raw job-posting CSVs into a **Star Schema Data Warehouse** in **DuckDB / MotherDuck**, transforms them into **three specialized Data Marts** (`flat_mart`, `skills_mart`, `priority_mart`), and schedules daily runs with **Apache Airflow** and **Docker** for **Power BI** reporting.

---

## 2. Project Objectives & Research Questions

### Objectives
- **Build a Star Schema Data Warehouse (`main`)** with primary and foreign key constraints (`company_dim`, `skills_dim`, `job_postings_fact`, `skills_job_dim`) and row-count audit queries.
- **Eliminate duplicate job rows (`flat_mart`)** by packing each job's required skills into a nested array of structs (`skills_and_types`).
- **Pre-calculate monthly skill trends (`skills_mart`)** in a monthly star schema with additive counts across remote work, health insurance, and degree requirements.
- **Update priority roles incrementally (`priority_mart`)** using SQL `MERGE INTO` (inserts, updates, and deletes in one atomic statement).
- **Automate & containerize** the entire workflow using **Docker**, **Apache Airflow**, and **MotherDuck** so all teammates can run it identically and connect **Power BI**.

### Research Questions
1. Which technical skills are most in demand for Data Engineers, Analysts, and Data Scientists?
2. Which roles and skills offer the highest average salaries?
3. How do job postings differ by **remote work**, **health insurance**, and **no degree mention**?
4. How does monthly demand for specific skills change over time?
5. Which companies are hiring most for high-priority roles as priorities shift?

---

## 3. Tech Stack — Every Tool & Why We Use It

| Tool | What It Does in This Project | Why We Chose It |
|---|---|---|
| **Google Cloud Storage (GCS)** | Hosts the 4 public raw CSV datasets (`https://storage.googleapis.com/sql_de/...`) | Reliable cloud object storage for raw source data; DuckDB can read directly from GCS or from locally cached `data/raw/` CSVs for speed. |
| **DuckDB** | Embedded analytical (OLAP) SQL database | Columnar engine that queries millions of rows on a laptop in seconds, needs zero server setup, and supports advanced SQL (`ARRAY_AGG(STRUCT_PACK(...))`, `GROUP BY ALL`, `MERGE INTO`). |
| **MotherDuck** | Cloud Data Warehouse (`md:job_market_dw`) | Serverless cloud backend for DuckDB—provides a shared cloud database so teammates and BI tools can query the exact same live schemas without managing infrastructure. |
| **SQL** | Core ETL language (`01_create_tables_dw.sql` → `06_update_priority_mart.sql`) | Declarative, readable, industry-standard language for schema DDL, dimensional modeling, additive aggregations, and `MERGE INTO` incremental updates. |
| **Python (`duckdb`, `python-dotenv`)** | Pipeline runner (`run_pipeline.py`) | Loads `.env` credentials securely, auto-creates the MotherDuck database (`CREATE DATABASE IF NOT EXISTS`), automatically uses local `data/raw/` CSVs when downloaded, and exposes `run_step()` for Airflow. |
| **Apache Airflow** | Workflow scheduler & DAG orchestrator (`airflow/dags/job_market_dw_dag.py`) | Schedules daily batch runs (`@daily`), visualizes task dependencies (`01` → `06`), retries failed tasks automatically, and captures per-step execution logs in a web UI (`http://localhost:8080`). |
| **Docker & Docker Compose** | Containerization (`Dockerfile`, `Dockerfile.airflow`, `docker-compose.yml`) | Packages the exact Linux + Python + DuckDB + Airflow environment so all 6 teammates get identical results—and bypasses Windows Application Control blocking the MotherDuck extension. |
| **Git & GitHub** | Version control & team collaboration (`main` & `develop` branches) | Tracks every SQL and code change safely while keeping secrets (`.env`) and large raw CSVs/databases excluded via `.gitignore`. |
| **Power BI** | Analytics & interactive dashboards | Connects to DuckDB/MotherDuck marts (`flat_mart`, `skills_mart`, `priority_mart`) for fast, zero-join visual reporting. |

### Why Batch Processing Instead of Real-Time Streaming?
Job postings and monthly hiring trends do not need millisecond updates like fraud detection or stock trading. **Daily batch ETL** with incremental `MERGE INTO` updates is simpler, cheaper, and ideal for analytical BI dashboards.

---

## 4. End-to-End Architecture & Workflow

```mermaid
flowchart LR
    CSV["Raw CSVs (GCS / data/raw)"] --> DW["01-02: Central Warehouse (main Star Schema)"]
    DW --> FLAT["03: flat_mart.job_postings (Nested Structs)"]
    DW --> SKILLS["04: skills_mart (Monthly Star Schema)"]
    DW --> PRIO["05-06: priority_mart (MERGE INTO Snapshot)"]
    FLAT --> BI["MotherDuck Cloud & Power BI"]
    SKILLS --> BI
    PRIO --> BI
```

```text
job_postings_fact.csv (256 MB) ┐
company_dim.csv       (42 MB)  ├─► Docker + Airflow (@daily) ─► 01_create_tables_dw.sql
skills_job_dim.csv    (71 MB)  │   (Python + DuckDB)            02_load_schema_dw.sql
skills_dim.csv        (0.01 MB)┘                                (Central Star Schema: main)
                                                                            │
                       ┌────────────────────────────────────────────────────┘
                       ▼
┌────────────────────────────────────────────────────────────────────────────┐
│ 03_create_flat_mart.sql      -> flat_mart.job_postings (nested structs)    │
│ 04_create_skills_mart.sql    -> skills_mart (monthly demand star schema)   │
│ 05_create_priority_mart.sql  -> priority_mart (initial role snapshot)      │
│ 06_update_priority_mart.sql  -> priority_mart (incremental MERGE INTO)     │
└─────────────────────────────────────┬──────────────────────────────────────┘
                                      ▼
                     MotherDuck (md:job_market_dw) -> Power BI
```

---

## 5. Step-by-Step Pipeline Walkthrough (Beginning to End)

### Step 1 — Create Warehouse Star Schema (`01_create_tables_dw.sql`)
Drops existing tables in safe foreign-key order and creates the four normalized core tables in the `main` schema:

```mermaid
erDiagram
    company_dim ||--o{ job_postings_fact : "posts"
    job_postings_fact ||--o{ skills_job_dim : "requires"
    skills_dim ||--o{ skills_job_dim : "mapped_to"

    company_dim {
        INTEGER company_id PK
        VARCHAR name
        VARCHAR link
        VARCHAR link_google
        VARCHAR thumbnail
    }
    skills_dim {
        INTEGER skill_id PK
        VARCHAR skills
        VARCHAR type
    }
    job_postings_fact {
        INTEGER job_id PK
        INTEGER company_id FK
        VARCHAR job_title_short
        VARCHAR job_title
        VARCHAR job_location
        BOOLEAN job_work_from_home
        TIMESTAMP job_posted_date
        BOOLEAN job_no_degree_mention
        BOOLEAN job_health_insurance
        DOUBLE salary_year_avg
        DOUBLE salary_hour_avg
    }
    skills_job_dim {
        INTEGER skill_id PK,FK
        INTEGER job_id PK,FK
    }
```

### Step 2 — Extract & Load Raw Data (`02_load_schema_dw.sql`)
- Loads dimensions first (`company_dim`, `skills_dim` with `WHERE skills IS NOT NULL`), then `job_postings_fact`, and finally the bridge table `skills_job_dim` so all foreign keys are satisfied.
- Uses DuckDB's `read_csv(..., AUTO_DETECT=true, HEADER=true)` pointing to `https://storage.googleapis.com/sql_de/...`.
- When executed through `run_pipeline.py`, if `data/raw/job_postings_fact.csv` already exists locally, it automatically swaps the GCS URL to `data/raw/` for faster runs.
- Ends with a **row-count audit query** across all 4 tables.

### Step 3 — Build Flat Table Mart (`03_create_flat_mart.sql`)
- Creates `flat_mart.job_postings` — a single denormalized reporting table joining `job_postings_fact`, `company_dim`, `skills_job_dim`, and `skills_dim`.
- Packs each posting's skills into a nested array column:
  ```sql
  ARRAY_AGG(
      STRUCT_PACK(type := sd.type, name := sd.skills)
  ) AS skills_and_types
  ```
- **Benefit:** Zero joins required for BI queries and **zero duplicate job rows** (1-to-1 grain with `job_postings_fact`).

### Step 4 — Build Skills Demand Mart (`04_create_skills_mart.sql`)
Creates a monthly analytical star schema inside `skills_mart`:
- **`skills_mart.dim_skill`**: Copy of `skills_dim`.
- **`skills_mart.dim_date_month`**: Distinct months extracted from `job_posted_date` (`month_start_date`, `year`, `month`, `quarter`, `quarter_name`, `year_quarter`).
- **`skills_mart.fact_skill_demand_monthly`**: Aggregated at grain `(skill_id, month_start_date, job_title_short)` with **additive counts** safe for re-aggregation in Power BI:
  - `postings_count`
  - `remote_postings_count`
  - `health_insurance_postings_count`
  - `no_degree_mention_count`

### Step 5 — Initialize Priority Snapshot Mart (`05_create_priority_mart.sql`)
- Creates `priority_mart.priority_roles` seeded with initial business target roles:
  - `(1, 'Data Engineer', 2)`
  - `(2, 'Senior Data Engineer', 1)`
  - `(3, 'Software Engineer', 3)`
- Populates the initial `priority_mart.priority_jobs_snapshot` by joining `job_postings_fact`, `company_dim`, and `priority_roles`.

### Step 6 — Incremental Batch Update via `MERGE INTO` (`06_update_priority_mart.sql`)
Demonstrates how business role priority changes are applied incrementally without rebuilding the warehouse:
1. Updates `'Data Engineer'` from priority `2` → `1`.
2. Upserts `(4, 'Data Scientist', 2)` into `priority_mart.priority_roles` via `ON CONFLICT (role_id) DO UPDATE`.
3. Builds a temporary source table `src_priority_jobs` and runs **`MERGE INTO priority_mart.priority_jobs_snapshot`**:
   - **`WHEN MATCHED AND tgt.priority_lvl IS DISTINCT FROM src.priority_lvl`** → `UPDATE` priority level and `updated_at`
   - **`WHEN NOT MATCHED`** → `INSERT` newly prioritized jobs (`Data Scientist`)
   - **`WHEN NOT MATCHED BY SOURCE`** → `DELETE` jobs whose roles were removed from `priority_roles`

---

## 6. Orchestration & Containerization

### Master SQL Script (`build_dw_marts.sql`)
Chains steps `01` through `06` sequentially using DuckDB's `.read` directive for direct DuckDB CLI execution.

### Python Runner (`run_pipeline.py`)
- Reads `DUCKDB_PATH` and `MOTHERDUCK_TOKEN` from `.env`.
- `connect_db()` handles local DuckDB paths, `:memory:`, and MotherDuck (`md:job_market_dw`), automatically executing `CREATE DATABASE IF NOT EXISTS` and `USE` on MotherDuck.
- `run_step(sql_filename)` executes any single SQL file cleanly (reused by both the CLI `main()` and Apache Airflow).

### Apache Airflow DAG (`airflow/dags/job_market_dw_dag.py`)
Defines the `@daily` batch DAG **`job_market_dw_marts`** with 6 sequential `PythonOperator` tasks (with `retries=1`, `retry_delay=2 minutes`):
```text
01_create_tables_dw >> 02_load_schema_dw >> 03_create_flat_mart >> 04_create_skills_mart >> 05_create_priority_mart >> 06_update_priority_mart
```

### Docker Setup (`Dockerfile`, `Dockerfile.airflow`, `docker-compose.yml`)
- **`etl` service (`Dockerfile`):** `python:3.12-slim` image running `python run_pipeline.py` with `./data` mounted and `.env` injected at runtime.
- **`airflow` service (`Dockerfile.airflow`, profile `airflow`):** `apache/airflow:2.10.4-python3.12` running `airflow standalone` on port `8080`, mounting `./airflow/dags` and the project directory.

---

## 7. Project Folder Structure

```text
job-market-data-warehouse/
├── 01_create_tables_dw.sql        # Step 1: Star Schema DDL (main)
├── 02_load_schema_dw.sql          # Step 2: Load CSVs from GCS/local + row-count audit
├── 03_create_flat_mart.sql        # Step 3: Flat reporting table with nested skill structs
├── 04_create_skills_mart.sql      # Step 4: Monthly skill demand star schema
├── 05_create_priority_mart.sql    # Step 5: Initial priority roles & jobs snapshot
├── 06_update_priority_mart.sql    # Step 6: Incremental MERGE INTO batch update
├── build_dw_marts.sql             # Master DuckDB CLI SQL script
├── run_pipeline.py                # Python pipeline & MotherDuck runner
├── airflow/
│   └── dags/
│       └── job_market_dw_dag.py   # Apache Airflow daily DAG (job_market_dw_marts)
├── data/
│   ├── raw/                       # Cached full CSVs (~369 MB, gitignored)
│   └── job_market_dw.duckdb       # Local DuckDB file (gitignored)
├── Dockerfile                     # ETL container image
├── Dockerfile.airflow             # Apache Airflow container image
├── docker-compose.yml             # ETL + Airflow container orchestration
├── requirements.txt               # duckdb, python-dotenv
├── .env                           # Local config & MOTHERDUCK_TOKEN (gitignored)
├── .dockerignore
├── .gitignore
├── PROJECT_GUIDE.md               # This complete project guide
└── README.md
```

---

## 8. How to Run & Demo

### 1. Configure `.env`
Create `.env` in the project root:
```env
DUCKDB_PATH=md:job_market_dw
MOTHERDUCK_TOKEN=your_motherduck_token_here
```
*(To run offline locally instead of MotherDuck, set `DUCKDB_PATH=data/job_market_dw.duckdb`.)*

### 2. Run the Full ETL Pipeline in Docker
```powershell
docker compose up --build --exit-code-from etl
```

### 3. Start Apache Airflow Web UI (`http://localhost:8080`)
```powershell
docker compose --profile airflow up --build
```
Open `http://localhost:8080`, select **`job_market_dw_marts`**, view the 6-task DAG graph, and trigger a batch run.

### 4. Verify Live Results in MotherDuck Studio
```sql
-- Check core warehouse row counts
SELECT 'company_dim' AS tbl, COUNT(*) AS rows FROM company_dim
UNION ALL SELECT 'skills_dim', COUNT(*) FROM skills_dim
UNION ALL SELECT 'job_postings_fact', COUNT(*) FROM job_postings_fact
UNION ALL SELECT 'skills_job_dim', COUNT(*) FROM skills_job_dim;

-- Inspect nested skills in flat_mart (zero duplicate job rows)
SELECT job_id, job_title_short, company_name, salary_year_avg, skills_and_types
FROM flat_mart.job_postings
LIMIT 5;

-- Top 10 most in-demand skills from skills_mart
SELECT s.skills, SUM(f.postings_count) AS total_postings, SUM(f.remote_postings_count) AS remote_jobs
FROM skills_mart.fact_skill_demand_monthly AS f
JOIN skills_mart.dim_skill AS s ON f.skill_id = s.skill_id
GROUP BY s.skills
ORDER BY total_postings DESC
LIMIT 10;

-- Verify MERGE INTO priority snapshot
SELECT job_title_short, priority_lvl, COUNT(*) AS job_count
FROM priority_mart.priority_jobs_snapshot
GROUP BY 1, 2
ORDER BY priority_lvl, job_count DESC;
```

---

## 9. Conclusion

This project turns ~369 MB of raw cloud CSV job postings into a structured **Star Schema Data Warehouse** and three production-style **Data Marts** in **DuckDB / MotherDuck**, automated with **Docker** and **Apache Airflow**. By combining dimensional modeling, nested structs, additive monthly metrics, and incremental `MERGE INTO` batch updates, it delivers fast, accurate, BI-ready analytics for **Power BI** dashboards.
