"""Central configuration settings for the Job Market Data Warehouse pipeline."""

from dataclasses import dataclass
from pathlib import Path
import os

from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


def _resolve_db_path(raw_path: str) -> str:
    """Keep ':memory:' and MotherDuck ('md:...') URIs as-is; resolve local paths."""
    if raw_path == ":memory:" or raw_path.startswith("md:"):
        return raw_path
    return str(BASE_DIR / raw_path)


@dataclass(frozen=True)
class Settings:
    """Pipeline runtime settings loaded from environment variables."""

    base_dir: Path = BASE_DIR
    duckdb_path: str = _resolve_db_path(os.getenv("DUCKDB_PATH", "data/job_market_dw.duckdb"))
    data_source_dir: Path = BASE_DIR / os.getenv("DATA_SOURCE_DIR", "data/sample")
    sql_dir: Path = BASE_DIR / "sql"
    log_dir: Path = BASE_DIR / os.getenv("LOG_DIR", "logs")
    log_level: str = os.getenv("LOG_LEVEL", "INFO")
    enable_incremental: bool = os.getenv("ENABLE_INCREMENTAL", "true").lower() == "true"
    priority_min_demand: int = int(os.getenv("PRIORITY_MIN_DEMAND", "2"))


def get_settings() -> Settings:
    """Return a configured Settings instance."""
    return Settings()
