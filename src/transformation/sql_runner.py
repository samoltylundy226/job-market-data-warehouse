"""Shared SQL execution helpers for staging, warehouse, mart, and validation layers."""

import logging
from pathlib import Path
from typing import Dict, Optional

import duckdb


def run_sql_file(
    conn: duckdb.DuckDBPyConnection,
    sql_path: Path,
    replacements: Optional[Dict[str, str]] = None,
    logger: Optional[logging.Logger] = None,
) -> None:
    """Read a SQL file, apply template replacements, and execute it in DuckDB."""
    sql_text = sql_path.read_text(encoding="utf-8")
    if replacements:
        for placeholder, value in replacements.items():
            sql_text = sql_text.replace(placeholder, value)

    if logger:
        logger.debug("Executing SQL file: %s", sql_path.name)
    conn.execute(sql_text)


def run_sql_folder(
    conn: duckdb.DuckDBPyConnection,
    folder_path: Path,
    replacements: Optional[Dict[str, str]] = None,
    logger: Optional[logging.Logger] = None,
) -> None:
    """Execute all .sql files in a folder in sorted filename order."""
    sql_files = sorted(folder_path.glob("*.sql"))
    if not sql_files:
        raise FileNotFoundError(f"No .sql files found in {folder_path}")

    if logger:
        logger.info("Running SQL layer: %s (%d scripts)", folder_path.name, len(sql_files))

    for sql_file in sql_files:
        run_sql_file(conn, sql_file, replacements=replacements, logger=logger)
