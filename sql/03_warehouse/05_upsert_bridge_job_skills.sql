-- Layer 3: Warehouse - Upsert bridge_job_skills

INSERT INTO warehouse.bridge_job_skills (
    job_id,
    skill_id,
    updated_at
)
SELECT
    b.job_id,
    b.skill_id,
    CURRENT_TIMESTAMP
FROM staging.stg_skills_job AS b
INNER JOIN warehouse.fact_job_postings AS f
    ON b.job_id = f.job_id
INNER JOIN warehouse.dim_skill AS s
    ON b.skill_id = s.skill_id
ON CONFLICT (job_id, skill_id) DO UPDATE SET
    updated_at = EXCLUDED.updated_at;
