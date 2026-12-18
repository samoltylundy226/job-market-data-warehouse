"""Pipeline orchestrator for the Job Market Data Warehouse."""

from pathlib import Path
import re
from typing import Dict, Optional

import duckdb

from config.settings import Settings, get_settings
from src.ingestion.loader import ingest_raw_data
from src.monitoring.logger import evaluate_validation_checks, setup_logger
from src.transformation.sql_runner import run_sql_folder


TRANSFORMATION_LAYERS = (
    "02_staging",
    "03_warehouse",
    "04_flat_mart",
    "05_skills_mart",
    "06_priority_mart",
    "07_validation",
)


def _connect_duckdb(db_str: str) -> duckdb.DuckDBPyConnection:
    """Connect to local DuckDB or MotherDuck, creating the MotherDuck DB if needed."""
    if not db_str.startswith("md:"):
        return duckdb.connect(db_str)

    raw_target, _, query = db_str[3:].partition("?")
    db_name = raw_target.strip()
    if not db_name:
        return duckdb.connect(db_str)

    if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", db_name):
        raise ValueError(f"Invalid MotherDuck database name: {db_name!r}")

    root_uri = f"md:?{query}" if query else "md:"
    conn = duckdb.connect(root_uri)
    conn.execute(f'CREATE DATABASE IF NOT EXISTS "{db_name}"')
    conn.execute(f'USE "{db_name}"')
    return conn


def run_pipeline(
    db_path: Optional[Path] = None,
    data_source_dir: Optional[Path] = None,
    priority_min_demand: Optional[int] = None,
    settings: Optional[Settings] = None,
) -> Dict[str, object]:
    """Execute the full ETL pipeline from raw CSVs to validated data marts."""
    cfg = settings or get_settings()
    target_db = db_path or cfg.duckdb_path
    source_dir = data_source_dir or cfg.data_source_dir
    min_demand = priority_min_demand if priority_min_demand is not None else cfg.priority_min_demand

    logger = setup_logger(cfg.log_dir, cfg.log_level)
    logger.info("Starting Job Market Data Warehouse pipeline (db=%s)", target_db)

    db_str = str(target_db)
    if db_str != ":memory:" and not db_str.startswith("md:"):
        Path(target_db).parent.mkdir(parents=True, exist_ok=True)

    replacements = {
        "{{PRIORITY_MIN_DEMAND}}": str(min_demand),
    }

    with _connect_duckdb(db_str) as conn:
        ingest_raw_data(
            conn=conn,
            sql_raw_dir=cfg.sql_dir / "01_raw",
            data_source_dir=source_dir,
            logger=logger,
        )

        for layer in TRANSFORMATION_LAYERS:
            run_sql_folder(
                conn=conn,
                folder_path=cfg.sql_dir / layer,
                replacements=replacements,
                logger=logger,
            )

        validation_results = evaluate_validation_checks(conn, logger)

        summary = {
            "db_path": str(target_db),
            "fact_job_postings": conn.execute(
                "SELECT COUNT(*) FROM warehouse.fact_job_postings"
            ).fetchone()[0],
            "flat_mart_rows": conn.execute(
                "SELECT COUNT(*) FROM flat_mart.job_postings_flat"
            ).fetchone()[0],
            "skills_mart_rows": conn.execute(
                "SELECT COUNT(*) FROM skills_mart.fact_skill_demand_monthly"
            ).fetchone()[0],
            "priority_mart_rows": conn.execute(
                "SELECT COUNT(*) FROM priority_mart.priority_jobs_snapshot"
            ).fetchone()[0],
            "validation_checks": validation_results,
        }

    logger.info("Pipeline completed successfully: %s", summary)
    return summary
