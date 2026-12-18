"""Structured logging and validation check evaluation."""

import logging
from pathlib import Path
from typing import Dict, List

import duckdb


def setup_logger(log_dir: Path, log_level: str = "INFO") -> logging.Logger:
    """Configure console and file logging for the ETL pipeline."""
    log_dir.mkdir(parents=True, exist_ok=True)
    logger = logging.getLogger("job_market_dw")
    logger.setLevel(getattr(logging, log_level.upper(), logging.INFO))

    if logger.handlers:
        return logger

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    file_handler = logging.FileHandler(log_dir / "pipeline.log", encoding="utf-8")
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    return logger


def evaluate_validation_checks(
    conn: duckdb.DuckDBPyConnection, logger: logging.Logger
) -> List[Dict[str, object]]:
    """Read validation.pipeline_checks and raise RuntimeError if any check fails."""
    rows = conn.execute(
        "SELECT check_name, status, metric_value, details FROM validation.pipeline_checks"
    ).fetchall()

    results: List[Dict[str, object]] = []
    failed: List[str] = []

    for check_name, status, metric_value, details in rows:
        results.append(
            {
                "check_name": check_name,
                "status": status,
                "metric_value": metric_value,
                "details": details,
            }
        )
        log_fn = logger.info if status == "PASS" else logger.error
        log_fn("Validation [%s] %s (metric=%s) - %s", status, check_name, metric_value, details)
        if status != "PASS":
            failed.append(check_name)

    if failed:
        raise RuntimeError(f"Data quality validation failed for checks: {', '.join(failed)}")

    return results
