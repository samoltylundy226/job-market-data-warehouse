-- Layer 4: Flat Table Mart
-- Denormalized wide reporting table combining job postings, company names,
-- and nested arrays of structs for required skills to prevent duplicate job rows.

CREATE SCHEMA IF NOT EXISTS flat_mart;

CREATE OR REPLACE TABLE flat_mart.job_postings_flat AS
WITH packed_skills AS (
    SELECT
        b.job_id,
        COUNT(DISTINCT s.skill_id) AS skill_count,
        LIST(
            STRUCT_PACK(
                skill_id := s.skill_id,
                skill_name := s.skill_name,
                skill_type := s.skill_type
            )
            ORDER BY s.skill_name
        ) AS required_skills
    FROM warehouse.bridge_job_skills AS b
    INNER JOIN warehouse.dim_skill AS s
        ON b.skill_id = s.skill_id
    GROUP BY b.job_id
)
SELECT
    f.job_id,
    f.job_title_short,
    f.job_title,
    c.company_id,
    c.company_name,
    c.company_url,
    f.job_location,
    f.job_country,
    f.search_location,
    f.job_via,
    f.job_schedule_type,
    f.is_remote,
    f.posted_at,
    f.posted_date,
    f.no_degree_required,
    f.has_health_insurance,
    f.salary_rate,
    f.salary_year_avg,
    f.salary_hour_avg,
    f.annualized_salary_avg,
    COALESCE(ps.skill_count, 0) AS skill_count,
    COALESCE(
        ps.required_skills,
        CAST([] AS STRUCT(skill_id BIGINT, skill_name VARCHAR, skill_type VARCHAR)[])
    ) AS required_skills
FROM warehouse.fact_job_postings AS f
INNER JOIN warehouse.dim_company AS c
    ON f.company_id = c.company_id
LEFT JOIN packed_skills AS ps
    ON f.job_id = ps.job_id;
