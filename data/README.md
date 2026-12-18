# Data Directory

## `sample/`
Contains lightweight sample CSV files matching the Job Market Data Warehouse schema so you can run and test the entire ETL pipeline out of the box without downloading large external datasets:

- `company_dim.csv` — Company metadata (`company_id`, `name`, `link`, `link_google`, `thumbnail`)
- `skills_dim.csv` — Technical skills catalog (`skill_id`, `skills`, `type`)
- `job_postings_fact.csv` — Job posting facts (`job_id`, `company_id`, `job_title_short`, salaries, remote flag, posted date, etc.)
- `skills_job_dim.csv` — Many-to-many bridge between `job_id` and `skill_id`

To use your own full dataset (e.g. from Luke Barousse's SQL for Data Engineering course), place the CSVs in `data/raw/` and update `DATA_SOURCE_DIR=data/raw` in `.env` (or pass `--data-dir data/raw` to `run_pipeline.py`).
