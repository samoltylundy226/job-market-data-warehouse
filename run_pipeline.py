"""CLI entrypoint for running the Job Market Data Warehouse ETL pipeline."""

import argparse
from pathlib import Path

from src.orchestration.pipeline import run_pipeline


def parse_args() -> argparse.Namespace:
    """Parse command-line arguments for the pipeline runner."""
    parser = argparse.ArgumentParser(
        description="Run the Job Market Data Warehouse & ETL Pipeline."
    )
    parser.add_argument(
        "--db-path",
        type=Path,
        default=None,
        help="Path to the DuckDB database file (or ':memory:').",
    )
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=None,
        help="Directory containing the raw CSV files.",
    )
    parser.add_argument(
        "--min-demand",
        type=int,
        default=None,
        help="Minimum skill demand threshold for priority_mart.optimal_skills.",
    )
    return parser.parse_args()


def main() -> None:
    """Execute the ETL pipeline from CLI arguments."""
    args = parse_args()
    db_path = Path(":memory:") if str(args.db_path) == ":memory:" else args.db_path
    run_pipeline(
        db_path=db_path,
        data_source_dir=args.data_dir,
        priority_min_demand=args.min_demand,
    )


if __name__ == "__main__":
    main()
