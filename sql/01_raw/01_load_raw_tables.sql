-- Layer 1: Raw Schema & Tables
-- Loads raw CSV files into the `raw` schema with minimal transformation.

CREATE SCHEMA IF NOT EXISTS raw;

CREATE OR REPLACE TABLE raw.company_dim AS
SELECT *
FROM read_csv_auto('{{DATA_SOURCE_DIR}}/company_dim.csv', header = true);

CREATE OR REPLACE TABLE raw.skills_dim AS
SELECT *
FROM read_csv_auto('{{DATA_SOURCE_DIR}}/skills_dim.csv', header = true);

CREATE OR REPLACE TABLE raw.job_postings_fact AS
SELECT *
FROM read_csv_auto('{{DATA_SOURCE_DIR}}/job_postings_fact.csv', header = true);

CREATE OR REPLACE TABLE raw.skills_job_dim AS
SELECT *
FROM read_csv_auto('{{DATA_SOURCE_DIR}}/skills_job_dim.csv', header = true);
