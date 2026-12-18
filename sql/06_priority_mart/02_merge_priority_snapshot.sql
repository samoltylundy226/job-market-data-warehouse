-- Layer 6: Priority Snapshot Mart - Incremental MERGE INTO
-- Synchronizes priority_jobs_snapshot with priority_roles via upserts, inserts, and deletes.

MERGE INTO priority_mart.priority_jobs_snapshot AS target
USING (
    SELECT
        f.job_id,
        f.job_title_short,
        f.job_title,
        c.company_name,
        r.priority_lvl,
        f.is_remote,
        f.annualized_salary_avg,
        f.posted_date
    FROM warehouse.fact_job_postings AS f
    INNER JOIN warehouse.dim_company AS c
        ON f.company_id = c.company_id
    INNER JOIN priority_mart.priority_roles AS r
        ON f.job_title_short = r.role_name
) AS src
ON target.job_id = src.job_id
WHEN MATCHED AND (
    target.priority_lvl IS DISTINCT FROM src.priority_lvl
    OR target.annualized_salary_avg IS DISTINCT FROM src.annualized_salary_avg
    OR target.is_remote IS DISTINCT FROM src.is_remote
    OR target.job_title IS DISTINCT FROM src.job_title
) THEN
    UPDATE SET
        job_title_short = src.job_title_short,
        job_title = src.job_title,
        company_name = src.company_name,
        priority_lvl = src.priority_lvl,
        is_remote = src.is_remote,
        annualized_salary_avg = src.annualized_salary_avg,
        posted_date = src.posted_date,
        snapshot_updated_at = CURRENT_TIMESTAMP
WHEN NOT MATCHED THEN
    INSERT (
        job_id,
        job_title_short,
        job_title,
        company_name,
        priority_lvl,
        is_remote,
        annualized_salary_avg,
        posted_date,
        snapshot_updated_at
    )
    VALUES (
        src.job_id,
        src.job_title_short,
        src.job_title,
        src.company_name,
        src.priority_lvl,
        src.is_remote,
        src.annualized_salary_avg,
        src.posted_date,
        CURRENT_TIMESTAMP
    )
WHEN NOT MATCHED BY SOURCE THEN
    DELETE;
