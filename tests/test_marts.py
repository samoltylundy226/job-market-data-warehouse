"""Tests for flat_mart, skills_mart, and priority_mart."""

from pathlib import Path

import duckdb

from src.orchestration.pipeline import run_pipeline


def test_marts_populated_and_consistent(tmp_path: Path) -> None:
    db_file = tmp_path / "test_marts.duckdb"
    summary = run_pipeline(db_path=db_file)

    assert summary["flat_mart_rows"] == 10
    assert summary["skills_mart_rows"] > 0
    assert summary["priority_mart_rows"] == 10

    with duckdb.connect(str(db_file)) as conn:
        # Flat mart should pack skills into nested structs without duplicating job rows
        flat_row = conn.execute(
            """
            SELECT company_name, skill_count, required_skills
            FROM flat_mart.job_postings_flat
            WHERE job_id = 101
            """
        ).fetchone()
        assert flat_row[0] == "Acme Data Corp"
        assert flat_row[1] == 4
        assert len(flat_row[2]) == 4
        assert any(s["skill_name"] == "sql" for s in flat_row[2])

        # Skills mart should expose monthly star schema tables with additive counts
        sql_total_postings = conn.execute(
            """
            SELECT SUM(f.postings_count)
            FROM skills_mart.fact_skill_demand_monthly AS f
            INNER JOIN skills_mart.dim_skills AS s ON f.skill_id = s.skill_id
            WHERE s.skill_name = 'sql'
            """
        ).fetchone()[0]
        assert sql_total_postings == 10

        month_count = conn.execute(
            "SELECT COUNT(*) FROM skills_mart.dim_date_month"
        ).fetchone()[0]
        assert month_count == 2

        # Priority mart snapshot should reflect seeded priority_roles
        de_priority = conn.execute(
            """
            SELECT DISTINCT priority_lvl
            FROM priority_mart.priority_jobs_snapshot
            WHERE job_title_short = 'Data Engineer'
            """
        ).fetchone()[0]
        assert de_priority == 1
