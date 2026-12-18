# Entity-Relationship Diagram (Warehouse Star Schema)

```mermaid
erDiagram
    dim_company ||--o{ fact_job_postings : "posts"
    fact_job_postings ||--o{ bridge_job_skills : "requires"
    dim_skill ||--o{ bridge_job_skills : "mapped_to"

    dim_company {
        BIGINT company_id PK
        VARCHAR company_name
        VARCHAR company_url
        VARCHAR google_search_url
        VARCHAR thumbnail_url
        TIMESTAMP updated_at
    }

    dim_skill {
        BIGINT skill_id PK
        VARCHAR skill_name
        VARCHAR skill_type
        TIMESTAMP updated_at
    }

    fact_job_postings {
        BIGINT job_id PK
        BIGINT company_id FK
        VARCHAR job_title_short
        VARCHAR job_title
        VARCHAR job_location
        BOOLEAN is_remote
        DATE posted_date
        DOUBLE annualized_salary_avg
        TIMESTAMP updated_at
    }

    bridge_job_skills {
        BIGINT job_id PK,FK
        BIGINT skill_id PK,FK
        TIMESTAMP updated_at
    }
```
