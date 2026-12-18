-- Layer 3: Warehouse Schema & Star Schema DDL
-- Creates dimension, fact, and bridge tables with primary keys for incremental upserts.

CREATE SCHEMA IF NOT EXISTS warehouse;

CREATE TABLE IF NOT EXISTS warehouse.dim_company (
    company_id BIGINT PRIMARY KEY,
    company_name VARCHAR NOT NULL,
    company_url VARCHAR,
    google_search_url VARCHAR,
    thumbnail_url VARCHAR,
    updated_at TIMESTAMP
);

CREATE TABLE IF NOT EXISTS warehouse.dim_skill (
    skill_id BIGINT PRIMARY KEY,
    skill_name VARCHAR NOT NULL,
    skill_type VARCHAR,
    updated_at TIMESTAMP
);

CREATE TABLE IF NOT EXISTS warehouse.fact_job_postings (
    job_id BIGINT PRIMARY KEY,
    company_id BIGINT NOT NULL,
    job_title_short VARCHAR,
    job_title VARCHAR,
    job_location VARCHAR,
    job_via VARCHAR,
    job_schedule_type VARCHAR,
    is_remote BOOLEAN,
    search_location VARCHAR,
    posted_at TIMESTAMP,
    posted_date DATE,
    no_degree_required BOOLEAN,
    has_health_insurance BOOLEAN,
    job_country VARCHAR,
    salary_rate VARCHAR,
    salary_year_avg DOUBLE,
    salary_hour_avg DOUBLE,
    annualized_salary_avg DOUBLE,
    updated_at TIMESTAMP
);

CREATE TABLE IF NOT EXISTS warehouse.bridge_job_skills (
    job_id BIGINT NOT NULL,
    skill_id BIGINT NOT NULL,
    updated_at TIMESTAMP,
    PRIMARY KEY (job_id, skill_id)
);
