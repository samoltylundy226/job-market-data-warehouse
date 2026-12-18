"""Tests for raw CSV ingestion and source file validation."""

from pathlib import Path
import logging

import duckdb
import pytest

from config.settings import get_settings
from src.ingestion.loader import ingest_raw_data, validate_source_files


def test_validate_source_files_passes_with_sample_data() -> None:
    settings = get_settings()
    validate_source_files(settings.data_source_dir)


def test_validate_source_files_raises_when_missing(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError, match="Missing required source CSV files"):
        validate_source_files(tmp_path)


def test_ingest_raw_data_loads_all_tables() -> None:
    settings = get_settings()
    logger = logging.getLogger("test_ingestion")

    with duckdb.connect(":memory:") as conn:
        ingest_raw_data(
            conn=conn,
            sql_raw_dir=settings.sql_dir / "01_raw",
            data_source_dir=settings.data_source_dir,
            logger=logger,
        )
        assert conn.execute("SELECT COUNT(*) FROM raw.company_dim").fetchone()[0] == 5
        assert conn.execute("SELECT COUNT(*) FROM raw.skills_dim").fetchone()[0] == 10
        assert conn.execute("SELECT COUNT(*) FROM raw.job_postings_fact").fetchone()[0] == 10
        assert conn.execute("SELECT COUNT(*) FROM raw.skills_job_dim").fetchone()[0] > 0
