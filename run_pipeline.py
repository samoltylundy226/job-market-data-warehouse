"""Simple runner to execute the YouTube Project #2 SQL scripts in DuckDB or MotherDuck."""

import os
from pathlib import Path
import re
import sys

import duckdb
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

SQL_STEPS = [
    "01_create_tables_dw.sql",
    "02_load_schema_dw.sql",
    "03_create_flat_mart.sql",
    "04_create_skills_mart.sql",
    "05_create_priority_mart.sql",
    "06_update_priority_mart.sql",
]


def connect_db(db_path: str) -> duckdb.DuckDBPyConnection:
    if not db_path.startswith("md:"):
        if db_path != ":memory:":
            Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        return duckdb.connect(db_path)

    raw_target, _, query = db_path[3:].partition("?")
    db_name = raw_target.strip()
    if not db_name:
        return duckdb.connect(db_path)
    if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", db_name):
        raise ValueError(f"Invalid MotherDuck database name: {db_name!r}")

    conn = duckdb.connect(f"md:?{query}" if query else "md:")
    conn.execute(f'CREATE DATABASE IF NOT EXISTS "{db_name}"')
    conn.execute(f'USE "{db_name}"')
    return conn


def run_step(sql_filename: str, db_path: str | None = None) -> None:
    target = db_path or os.getenv("DUCKDB_PATH", "data/job_market_dw.duckdb")
    sql_path = BASE_DIR / sql_filename
    sql_text = sql_path.read_text(encoding="utf-8")

    # Use local data/raw/ CSVs automatically if already downloaded for speed
    local_raw = BASE_DIR / "data" / "raw"
    if sql_filename == "02_load_schema_dw.sql" and (local_raw / "job_postings_fact.csv").is_file():
        sql_text = sql_text.replace(
            "https://storage.googleapis.com/sql_de",
            local_raw.as_posix(),
        )

    print(f"Running {sql_filename} on {target} ...")
    with connect_db(target) as conn:
        conn.execute(sql_text)
    print(f"Completed {sql_filename}")


def export_powerbi(db_path: str | None = None) -> None:
    """Export BI-ready Parquet tables from the marts into data/powerbi/ for Power BI Desktop."""
    target = db_path or os.getenv("DUCKDB_PATH", "data/job_market_dw.duckdb")
    out_dir = BASE_DIR / "data" / "powerbi"
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir.as_posix()

    exports = {
        "flat_mart_job_postings.parquet": """
            SELECT
                job_id,
                job_title_short,
                job_title,
                company_id,
                company_name,
                job_location,
                job_country,
                search_location,
                job_via,
                job_schedule_type,
                job_work_from_home,
                job_posted_date,
                CAST(job_posted_date AS DATE) AS posted_date,
                job_no_degree_mention,
                job_health_insurance,
                salary_rate,
                salary_year_avg,
                salary_hour_avg,
                LEN(list_filter(skills_and_types, x -> x.name IS NOT NULL)) AS skill_count,
                array_to_string(
                    list_transform(
                        list_filter(skills_and_types, x -> x.name IS NOT NULL),
                        x -> x.name
                    ),
                    ', '
                ) AS skills_list
            FROM flat_mart.job_postings
        """,
        "skills_mart_dim_skill.parquet": "SELECT * FROM skills_mart.dim_skill",
        "skills_mart_dim_date_month.parquet": "SELECT * FROM skills_mart.dim_date_month",
        "skills_mart_fact_skill_demand_monthly.parquet": "SELECT * FROM skills_mart.fact_skill_demand_monthly",
        "priority_mart_roles.parquet": "SELECT * FROM priority_mart.priority_roles",
        "priority_mart_jobs_snapshot.parquet": "SELECT * FROM priority_mart.priority_jobs_snapshot",
    }

    print(f"Exporting Power BI Parquet files from {target} into {out_dir} ...")
    with connect_db(target) as conn:
        for filename, query in exports.items():
            conn.execute(f"COPY ({query}) TO '{out}/{filename}' (FORMAT PARQUET)")
            print(f"  Exported {filename}")
    print("Power BI export complete.")


def main() -> None:
    if len(sys.argv) > 1 and sys.argv[1] == "--export-powerbi-only":
        db_path = sys.argv[2] if len(sys.argv) > 2 else None
        export_powerbi(db_path=db_path)
        return

    db_path = sys.argv[1] if len(sys.argv) > 1 else None
    for step in SQL_STEPS:
        run_step(step, db_path=db_path)
    export_powerbi(db_path=db_path)
    print("All warehouse tables, data marts, and Power BI files built successfully.")


if __name__ == "__main__":
    main()
