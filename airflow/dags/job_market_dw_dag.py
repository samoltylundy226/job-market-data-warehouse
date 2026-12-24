"""Apache Airflow DAG running the Job Market Data Warehouse & Mart SQL scripts."""

from datetime import datetime, timedelta
from pathlib import Path
import sys

from airflow import DAG
try:
    from airflow.providers.standard.operators.python import PythonOperator
except ImportError:
    from airflow.operators.python import PythonOperator

PROJECT_ROOT = Path("/opt/airflow/project")
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from run_pipeline import export_powerbi, run_step  # noqa: E402


default_args = {
    "owner": "cadt-data-engineering-team",
    "depends_on_past": False,
    "retries": 1,
    "retry_delay": timedelta(minutes=2),
}

with DAG(
    dag_id="job_market_dw_marts",
    description="YouTube Project #2 ETL: 01_create_tables_dw -> 06_update_priority_mart",
    default_args=default_args,
    start_date=datetime(2026, 1, 1),
    schedule="@daily",
    catchup=False,
    tags=["duckdb", "motherduck", "sql", "etl"],
) as dag:
    t1 = PythonOperator(
        task_id="01_create_tables_dw",
        python_callable=run_step,
        op_kwargs={"sql_filename": "01_create_tables_dw.sql"},
    )
    t2 = PythonOperator(
        task_id="02_load_schema_dw",
        python_callable=run_step,
        op_kwargs={"sql_filename": "02_load_schema_dw.sql"},
    )
    t3 = PythonOperator(
        task_id="03_create_flat_mart",
        python_callable=run_step,
        op_kwargs={"sql_filename": "03_create_flat_mart.sql"},
    )
    t4 = PythonOperator(
        task_id="04_create_skills_mart",
        python_callable=run_step,
        op_kwargs={"sql_filename": "04_create_skills_mart.sql"},
    )
    t5 = PythonOperator(
        task_id="05_create_priority_mart",
        python_callable=run_step,
        op_kwargs={"sql_filename": "05_create_priority_mart.sql"},
    )
    t6 = PythonOperator(
        task_id="06_update_priority_mart",
        python_callable=run_step,
        op_kwargs={"sql_filename": "06_update_priority_mart.sql"},
    )
    t7 = PythonOperator(
        task_id="07_export_powerbi_parquet",
        python_callable=export_powerbi,
    )

    t1 >> t2 >> t3 >> t4 >> t5 >> t6 >> t7
