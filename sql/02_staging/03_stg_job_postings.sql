-- Layer 2: Staging - Job Postings
-- Cleans types, normalizes timestamps, and computes annualized salary.

CREATE SCHEMA IF NOT EXISTS staging;

CREATE OR REPLACE TABLE staging.stg_job_postings AS
SELECT
    CAST(job_id AS BIGINT) AS job_id,
    CAST(company_id AS BIGINT) AS company_id,
    TRIM(job_title_short) AS job_title_short,
    TRIM(job_title) AS job_title,
    COALESCE(NULLIF(TRIM(job_location), ''), 'Unknown') AS job_location,
    TRIM(job_via) AS job_via,
    COALESCE(NULLIF(TRIM(job_schedule_type), ''), 'Unknown') AS job_schedule_type,
    CAST(job_work_from_home AS BOOLEAN) AS is_remote,
    TRIM(search_location) AS search_location,
    CAST(job_posted_date AS TIMESTAMP) AS posted_at,
    CAST(job_posted_date AS DATE) AS posted_date,
    CAST(job_no_degree_mention AS BOOLEAN) AS no_degree_required,
    CAST(job_health_insurance AS BOOLEAN) AS has_health_insurance,
    TRIM(job_country) AS job_country,
    LOWER(TRIM(salary_rate)) AS salary_rate,
    CAST(salary_year_avg AS DOUBLE) AS salary_year_avg,
    CAST(salary_hour_avg AS DOUBLE) AS salary_hour_avg,
    COALESCE(
        CAST(salary_year_avg AS DOUBLE),
        CAST(salary_hour_avg AS DOUBLE) * 2080.0
    ) AS annualized_salary_avg,
    CURRENT_TIMESTAMP AS staged_at
FROM raw.job_postings_fact
WHERE job_id IS NOT NULL
  AND company_id IS NOT NULL
QUALIFY ROW_NUMBER() OVER (PARTITION BY job_id ORDER BY job_posted_date DESC) = 1;
