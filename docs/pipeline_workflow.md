# Pipeline Workflow

```mermaid
flowchart TD
    A["run_pipeline.py / run_pipeline()"] --> B["Load Settings & Setup Logger"]
    B --> C["Validate Source CSVs (src/ingestion/loader.py)"]
    C --> D["01_raw: Load CSVs into raw.*"]
    D --> E["02_staging: Clean, Deduplicate, Annualize Salaries"]
    E --> F["03_warehouse: Upsert Star Schema (ON CONFLICT DO UPDATE)"]
    F --> G["04_flat_mart: Build Denormalized Reporting Table"]
    G --> H["05_skills_mart: Build Skill Demand & Salary Aggregations"]
    H --> I["06_priority_mart: Score & Rank Optimal Skills"]
    I --> J["07_validation: Run Automated Data Quality Checks"]
    J --> K["Evaluate Checks & Log Summary"]
```
