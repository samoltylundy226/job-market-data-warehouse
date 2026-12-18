-- Layer 3: Warehouse - Upsert dim_skill

INSERT INTO warehouse.dim_skill (
    skill_id,
    skill_name,
    skill_type,
    updated_at
)
SELECT
    skill_id,
    skill_name,
    skill_type,
    CURRENT_TIMESTAMP
FROM staging.stg_skills
ON CONFLICT (skill_id) DO UPDATE SET
    skill_name = EXCLUDED.skill_name,
    skill_type = EXCLUDED.skill_type,
    updated_at = EXCLUDED.updated_at;
