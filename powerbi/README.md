# Power BI Integration

Connect Power BI Desktop to the DuckDB / MotherDuck database (`data/job_market_dw.duckdb`) via the **DuckDB ODBC driver** and import the three analytical mart schemas:

1. **`flat_mart.job_postings_flat`** — Wide, zero-join reporting table with nested `required_skills` structs.
2. **`skills_mart` (`dim_skills`, `dim_date_month`, `fact_skill_demand_monthly`)** — Monthly star schema with additive posting counts across remote work, health insurance, and degree requirements.
3. **`priority_mart` (`priority_roles`, `priority_jobs_snapshot`)** — Incrementally updated snapshot of high-priority job roles (`MERGE INTO`).
