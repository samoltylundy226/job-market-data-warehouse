-- Layer 2: Staging - Job-Skill Bridge
-- Deduplicates job_id + skill_id pairs.

CREATE SCHEMA IF NOT EXISTS staging;

CREATE OR REPLACE TABLE staging.stg_skills_job AS
SELECT DISTINCT
    CAST(job_id AS BIGINT) AS job_id,
    CAST(skill_id AS BIGINT) AS skill_id,
    CURRENT_TIMESTAMP AS staged_at
FROM raw.skills_job_dim
WHERE job_id IS NOT NULL
  AND skill_id IS NOT NULL;
