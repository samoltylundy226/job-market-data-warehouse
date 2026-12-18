-- Layer 7: Data Quality & Pipeline Validation
-- Runs automated row-count audit and referential integrity checks across all layers.

CREATE SCHEMA IF NOT EXISTS validation;

CREATE OR REPLACE TABLE validation.pipeline_checks AS
SELECT
    'warehouse_fact_non_empty' AS check_name,
    CASE WHEN COUNT(*) > 0 THEN 'PASS' ELSE 'FAIL' END AS status,
    COUNT(*) AS metric_value,
    'Expected > 0 rows in warehouse.fact_job_postings' AS details
FROM warehouse.fact_job_postings

UNION ALL

SELECT
    'warehouse_no_orphan_companies' AS check_name,
    CASE WHEN COUNT(*) = 0 THEN 'PASS' ELSE 'FAIL' END AS status,
    COUNT(*) AS metric_value,
    'Expected 0 job postings without matching dim_company' AS details
FROM warehouse.fact_job_postings AS f
LEFT JOIN warehouse.dim_company AS c
    ON f.company_id = c.company_id
WHERE c.company_id IS NULL

UNION ALL

SELECT
    'warehouse_no_negative_salaries' AS check_name,
    CASE WHEN COUNT(*) = 0 THEN 'PASS' ELSE 'FAIL' END AS status,
    COUNT(*) AS metric_value,
    'Expected 0 postings with negative annualized_salary_avg' AS details
FROM warehouse.fact_job_postings
WHERE annualized_salary_avg < 0

UNION ALL

SELECT
    'flat_mart_row_count_matches_fact' AS check_name,
    CASE
        WHEN (SELECT COUNT(*) FROM flat_mart.job_postings_flat) = (SELECT COUNT(*) FROM warehouse.fact_job_postings)
        THEN 'PASS'
        ELSE 'FAIL'
    END AS status,
    (SELECT COUNT(*) FROM flat_mart.job_postings_flat) AS metric_value,
    'Expected flat_mart.job_postings_flat count to match warehouse.fact_job_postings' AS details

UNION ALL

SELECT
    'skills_mart_monthly_fact_non_empty' AS check_name,
    CASE WHEN COUNT(*) > 0 THEN 'PASS' ELSE 'FAIL' END AS status,
    COUNT(*) AS metric_value,
    'Expected > 0 rows in skills_mart.fact_skill_demand_monthly' AS details
FROM skills_mart.fact_skill_demand_monthly

UNION ALL

SELECT
    'priority_mart_snapshot_non_empty' AS check_name,
    CASE WHEN COUNT(*) > 0 THEN 'PASS' ELSE 'FAIL' END AS status,
    COUNT(*) AS metric_value,
    'Expected > 0 rows in priority_mart.priority_jobs_snapshot' AS details
FROM priority_mart.priority_jobs_snapshot;
