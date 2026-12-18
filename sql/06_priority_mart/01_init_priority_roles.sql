-- Layer 6: Priority Snapshot Mart - Initialization
-- Creates priority_roles and priority_jobs_snapshot tables.

CREATE SCHEMA IF NOT EXISTS priority_mart;

CREATE TABLE IF NOT EXISTS priority_mart.priority_roles (
    role_id INTEGER PRIMARY KEY,
    role_name VARCHAR NOT NULL UNIQUE,
    priority_lvl INTEGER NOT NULL,
    updated_at TIMESTAMP
);

INSERT INTO priority_mart.priority_roles (role_id, role_name, priority_lvl, updated_at)
SELECT *
FROM (
    VALUES
        (1, 'Data Engineer', 1, CURRENT_TIMESTAMP),
        (2, 'Analytics Engineer', 2, CURRENT_TIMESTAMP),
        (3, 'Data Scientist', 2, CURRENT_TIMESTAMP),
        (4, 'Data Analyst', 3, CURRENT_TIMESTAMP)
) AS seed(role_id, role_name, priority_lvl, updated_at)
WHERE NOT EXISTS (SELECT 1 FROM priority_mart.priority_roles);

CREATE TABLE IF NOT EXISTS priority_mart.priority_jobs_snapshot (
    job_id BIGINT PRIMARY KEY,
    job_title_short VARCHAR NOT NULL,
    job_title VARCHAR,
    company_name VARCHAR,
    priority_lvl INTEGER NOT NULL,
    is_remote BOOLEAN,
    annualized_salary_avg DOUBLE,
    posted_date DATE,
    snapshot_updated_at TIMESTAMP
);
