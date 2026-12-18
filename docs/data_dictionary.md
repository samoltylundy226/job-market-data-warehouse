# Data Dictionary

## Central Data Warehouse (`warehouse.*`)

| Table | Column | Type | Description |
|---|---|---|---|
| `dim_company` | `company_id` | `BIGINT` (PK) | Unique company identifier |
| `dim_company` | `company_name` | `VARCHAR` | Standardized company name |
| `dim_skill` | `skill_id` | `BIGINT` (PK) | Unique skill identifier |
| `dim_skill` | `skill_name` | `VARCHAR` | Lowercased skill name |
| `dim_skill` | `skill_type` | `VARCHAR` | Skill category (`programming`, `databases`, `cloud`, etc.) |
| `fact_job_postings` | `job_id` | `BIGINT` (PK) | Unique job posting identifier |
| `fact_job_postings` | `company_id` | `BIGINT` (FK) | References `dim_company.company_id` |
| `fact_job_postings` | `annualized_salary_avg` | `DOUBLE` | `salary_year_avg` or `salary_hour_avg * 2080` |
| `bridge_job_skills` | `job_id`, `skill_id` | `BIGINT` (PK) | Many-to-many bridge between postings and skills |

## Data Marts

- **`flat_mart.job_postings_flat`**: Denormalized wide table combining job postings, company names, `skill_count`, and nested `required_skills` (`STRUCT(skill_id, skill_name, skill_type)[]`) to prevent duplicate job rows.
- **`skills_mart.dim_skills`**: Skill dimension for the monthly skills mart.
- **`skills_mart.dim_date_month`**: Monthly calendar dimension (`month_key`, `month_start_date`, `year_num`, `month_num`, `month_name`, `quarter_num`).
- **`skills_mart.fact_skill_demand_monthly`**: Monthly additive posting counts (`postings_count`, `salaried_postings_count`) and salary metrics grouped by month, skill, role, `is_remote`, `has_health_insurance`, and `no_degree_required`.
- **`priority_mart.priority_roles`**: Business-configured target roles and `priority_lvl`.
- **`priority_mart.priority_jobs_snapshot`**: Incrementally synchronized snapshot (`MERGE INTO`) of prioritized job postings (upserts, inserts, and deletes).
