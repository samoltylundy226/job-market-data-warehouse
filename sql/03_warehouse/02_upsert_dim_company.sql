-- Layer 3: Warehouse - Upsert dim_company

INSERT INTO warehouse.dim_company (
    company_id,
    company_name,
    company_url,
    google_search_url,
    thumbnail_url,
    updated_at
)
SELECT
    company_id,
    company_name,
    company_url,
    google_search_url,
    thumbnail_url,
    CURRENT_TIMESTAMP
FROM staging.stg_companies
ON CONFLICT (company_id) DO UPDATE SET
    company_name = EXCLUDED.company_name,
    company_url = EXCLUDED.company_url,
    google_search_url = EXCLUDED.google_search_url,
    thumbnail_url = EXCLUDED.thumbnail_url,
    updated_at = EXCLUDED.updated_at;
