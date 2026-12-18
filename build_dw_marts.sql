-- Master SQL Entrypoint for DuckDB / MotherDuck CLI
-- Usage (from project root): duckdb data/job_market_dw.duckdb < build_dw_marts.sql

.read sql/02_staging/01_stg_companies.sql
.read sql/02_staging/02_stg_skills.sql
.read sql/02_staging/03_stg_job_postings.sql
.read sql/02_staging/04_stg_skills_job.sql

.read sql/03_warehouse/01_create_warehouse_tables.sql
.read sql/03_warehouse/02_upsert_dim_company.sql
.read sql/03_warehouse/03_upsert_dim_skill.sql
.read sql/03_warehouse/04_upsert_fact_job_postings.sql
.read sql/03_warehouse/05_upsert_bridge_job_skills.sql

.read sql/04_flat_mart/01_build_flat_mart.sql

.read sql/05_skills_mart/01_build_skills_mart.sql

.read sql/06_priority_mart/01_init_priority_roles.sql
.read sql/06_priority_mart/02_merge_priority_snapshot.sql

.read sql/07_validation/01_validate_pipeline.sql
