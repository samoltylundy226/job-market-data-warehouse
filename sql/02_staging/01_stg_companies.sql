-- Layer 2: Staging - Companies
-- Standardizes company names and deduplicates by company_id.

CREATE SCHEMA IF NOT EXISTS staging;

CREATE OR REPLACE TABLE staging.stg_companies AS
SELECT DISTINCT
    CAST(company_id AS BIGINT) AS company_id,
    TRIM(name) AS company_name,
    NULLIF(TRIM(link), '') AS company_url,
    NULLIF(TRIM(link_google), '') AS google_search_url,
    NULLIF(TRIM(thumbnail), '') AS thumbnail_url,
    CURRENT_TIMESTAMP AS staged_at
FROM raw.company_dim
WHERE company_id IS NOT NULL
QUALIFY ROW_NUMBER() OVER (PARTITION BY company_id ORDER BY name) = 1;
