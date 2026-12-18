"""Ingestion module for loading raw CSV files into DuckDB."""

from pathlib import Path
import logging

import duckdb

from src.transformation.sql_runner import run_sql_folder


REQUIRED_FILES = (
    "company_dim.csv",
    "skills_dim.csv",
    "job_postings_fact.csv",
    "skills_job_dim.csv",
)


def validate_source_files(data_source_dir: Path) -> None:
    """Ensure all required source CSV files exist before ingestion."""
    missing = [f for f in REQUIRED_FILES if not (data_source_dir / f).is_file()]
    if missing:
        raise FileNotFoundError(
            f"Missing required source CSV files in {data_source_dir}: {', '.join(missing)}"
        )


def ingest_raw_data(
    conn: duckdb.DuckDBPyConnection,
    sql_raw_dir: Path,
    data_source_dir: Path,
    logger: logging.Logger,
) -> None:
    """Validate source CSVs and execute the raw ingestion SQL scripts."""
    validate_source_files(data_source_dir)
    logger.info("Ingesting raw CSV files from %s", data_source_dir)

    replacements = {
        "{{DATA_SOURCE_DIR}}": data_source_dir.as_posix(),
    }
    run_sql_folder(conn, sql_raw_dir, replacements=replacements, logger=logger)
