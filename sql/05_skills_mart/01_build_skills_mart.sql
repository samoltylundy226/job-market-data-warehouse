-- Layer 5: Skills Demand Mart (Monthly Star Schema)
-- Builds dim_skills, dim_date_month, and fact_skill_demand_monthly
-- with additive posting counts across remote work, health insurance, and degree flags.

CREATE SCHEMA IF NOT EXISTS skills_mart;

CREATE OR REPLACE TABLE skills_mart.dim_skills (
    skill_id BIGINT PRIMARY KEY,
    skill_name VARCHAR NOT NULL,
    skill_type VARCHAR
);

INSERT INTO skills_mart.dim_skills (skill_id, skill_name, skill_type)
SELECT
    skill_id,
    skill_name,
    skill_type
FROM warehouse.dim_skill;

CREATE OR REPLACE TABLE skills_mart.dim_date_month (
    month_key INTEGER PRIMARY KEY,
    month_start_date DATE NOT NULL,
    year_num INTEGER NOT NULL,
    month_num INTEGER NOT NULL,
    month_name VARCHAR NOT NULL,
    quarter_num INTEGER NOT NULL
);

INSERT INTO skills_mart.dim_date_month (
    month_key,
    month_start_date,
    year_num,
    month_num,
    month_name,
    quarter_num
)
SELECT DISTINCT
    CAST(STRFTIME(DATE_TRUNC('month', posted_date), '%Y%m') AS INTEGER) AS month_key,
    CAST(DATE_TRUNC('month', posted_date) AS DATE) AS month_start_date,
    EXTRACT(YEAR FROM posted_date)::INTEGER AS year_num,
    EXTRACT(MONTH FROM posted_date)::INTEGER AS month_num,
    STRFTIME(posted_date, '%B') AS month_name,
    EXTRACT(QUARTER FROM posted_date)::INTEGER AS quarter_num
FROM warehouse.fact_job_postings
WHERE posted_date IS NOT NULL
ORDER BY month_key;

CREATE OR REPLACE TABLE skills_mart.fact_skill_demand_monthly AS
SELECT
    CAST(STRFTIME(DATE_TRUNC('month', f.posted_date), '%Y%m') AS INTEGER) AS month_key,
    s.skill_id,
    f.job_title_short,
    f.is_remote,
    f.has_health_insurance,
    f.no_degree_required,
    COUNT(DISTINCT f.job_id) AS postings_count,
    SUM(CASE WHEN f.annualized_salary_avg IS NOT NULL THEN 1 ELSE 0 END) AS salaried_postings_count,
    ROUND(AVG(f.annualized_salary_avg), 2) AS avg_annualized_salary,
    ROUND(MEDIAN(f.annualized_salary_avg), 2) AS median_annualized_salary
FROM warehouse.fact_job_postings AS f
INNER JOIN warehouse.bridge_job_skills AS b
    ON f.job_id = b.job_id
INNER JOIN warehouse.dim_skill AS s
    ON b.skill_id = s.skill_id
WHERE f.posted_date IS NOT NULL
GROUP BY
    CAST(STRFTIME(DATE_TRUNC('month', f.posted_date), '%Y%m') AS INTEGER),
    s.skill_id,
    f.job_title_short,
    f.is_remote,
    f.has_health_insurance,
    f.no_degree_required
ORDER BY
    month_key,
    postings_count DESC,
    s.skill_id;
