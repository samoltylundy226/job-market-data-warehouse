-- Layer 2: Staging - Skills
-- Normalizes skill names and categories, deduplicating by skill_id.

CREATE SCHEMA IF NOT EXISTS staging;

CREATE OR REPLACE TABLE staging.stg_skills AS
SELECT DISTINCT
    CAST(skill_id AS BIGINT) AS skill_id,
    LOWER(TRIM(skills)) AS skill_name,
    LOWER(TRIM(type)) AS skill_type,
    CURRENT_TIMESTAMP AS staged_at
FROM raw.skills_dim
WHERE skill_id IS NOT NULL
QUALIFY ROW_NUMBER() OVER (PARTITION BY skill_id ORDER BY skills) = 1;
