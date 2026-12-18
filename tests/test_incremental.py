"""Tests for idempotent warehouse upserts and priority_mart MERGE INTO updates."""

from pathlib import Path
import shutil

import duckdb

from config.settings import get_settings
from src.orchestration.pipeline import run_pipeline


def test_incremental_upsert_and_priority_merge(tmp_path: Path) -> None:
    settings = get_settings()
    data_dir = tmp_path / "data"
    shutil.copytree(settings.data_source_dir, data_dir)

    db_file = tmp_path / "incremental_dw.duckdb"

    # First run
    first_summary = run_pipeline(db_path=db_file, data_source_dir=data_dir)
    assert first_summary["fact_job_postings"] == 10
    assert first_summary["priority_mart_rows"] == 10

    # Re-run with identical data: row counts must remain identical
    second_summary = run_pipeline(db_path=db_file, data_source_dir=data_dir)
    assert second_summary["fact_job_postings"] == 10
    assert second_summary["priority_mart_rows"] == 10

    # Append a new job posting
    postings_csv = data_dir / "job_postings_fact.csv"
    with postings_csv.open("a", encoding="utf-8") as f:
        f.write(
            "111,1,Data Engineer,Principal Data Engineer,Anywhere,via LinkedIn,"
            "Full-time,True,United States,2025-02-10 10:00:00,False,True,"
            "United States,year,190000.0,\n"
        )

    third_summary = run_pipeline(db_path=db_file, data_source_dir=data_dir)
    assert third_summary["fact_job_postings"] == 11
    assert third_summary["priority_mart_rows"] == 11

    # Simulate business priority change: remove 'Data Analyst' from priority_roles
    # and verify MERGE INTO deletes those rows from priority_jobs_snapshot.
    with duckdb.connect(str(db_file)) as conn:
        conn.execute(
            "DELETE FROM priority_mart.priority_roles WHERE role_name = 'Data Analyst'"
        )

    fourth_summary = run_pipeline(db_path=db_file, data_source_dir=data_dir)
    assert fourth_summary["priority_mart_rows"] == 8
