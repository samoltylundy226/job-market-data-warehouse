"""Tests for staging and Star Schema warehouse layers."""

from pathlib import Path

import duckdb

from src.orchestration.pipeline import run_pipeline


def test_warehouse_star_schema_integrity(tmp_path: Path) -> None:
    db_file = tmp_path / "test_dw.duckdb"
    summary = run_pipeline(db_path=db_file)

    assert summary["fact_job_postings"] == 10

    with duckdb.connect(str(db_file)) as conn:
        orphan_companies = conn.execute(
            """
            SELECT COUNT(*)
            FROM warehouse.fact_job_postings f
            LEFT JOIN warehouse.dim_company c ON f.company_id = c.company_id
            WHERE c.company_id IS NULL
            """
        ).fetchone()[0]
        assert orphan_companies == 0

        hourly_annualized = conn.execute(
            """
            SELECT annualized_salary_avg
            FROM warehouse.fact_job_postings
            WHERE job_id = 110
            """
        ).fetchone()[0]
        assert hourly_annualized == 55.0 * 2080.0
