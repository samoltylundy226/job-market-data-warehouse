-- Layer 3: Warehouse - Upsert fact_job_postings
-- Supports incremental loading by filtering only new or updated postings when enabled.

INSERT INTO warehouse.fact_job_postings (
    job_id,
    company_id,
    job_title_short,
    job_title,
    job_location,
    job_via,
    job_schedule_type,
    is_remote,
    search_location,
    posted_at,
    posted_date,
    no_degree_required,
    has_health_insurance,
    job_country,
    salary_rate,
    salary_year_avg,
    salary_hour_avg,
    annualized_salary_avg,
    updated_at
)
SELECT
    s.job_id,
    s.company_id,
    s.job_title_short,
    s.job_title,
    s.job_location,
    s.job_via,
    s.job_schedule_type,
    s.is_remote,
    s.search_location,
    s.posted_at,
    s.posted_date,
    s.no_degree_required,
    s.has_health_insurance,
    s.job_country,
    s.salary_rate,
    s.salary_year_avg,
    s.salary_hour_avg,
    s.annualized_salary_avg,
    CURRENT_TIMESTAMP
FROM staging.stg_job_postings AS s
INNER JOIN warehouse.dim_company AS c
    ON s.company_id = c.company_id
ON CONFLICT (job_id) DO UPDATE SET
    company_id = EXCLUDED.company_id,
    job_title_short = EXCLUDED.job_title_short,
    job_title = EXCLUDED.job_title,
    job_location = EXCLUDED.job_location,
    job_via = EXCLUDED.job_via,
    job_schedule_type = EXCLUDED.job_schedule_type,
    is_remote = EXCLUDED.is_remote,
    search_location = EXCLUDED.search_location,
    posted_at = EXCLUDED.posted_at,
    posted_date = EXCLUDED.posted_date,
    no_degree_required = EXCLUDED.no_degree_required,
    has_health_insurance = EXCLUDED.has_health_insurance,
    job_country = EXCLUDED.job_country,
    salary_rate = EXCLUDED.salary_rate,
    salary_year_avg = EXCLUDED.salary_year_avg,
    salary_hour_avg = EXCLUDED.salary_hour_avg,
    annualized_salary_avg = EXCLUDED.annualized_salary_avg,
    updated_at = EXCLUDED.updated_at;
