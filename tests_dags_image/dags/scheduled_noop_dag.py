import datetime

from airflow.models import DAG
from airflow.providers.standard.operators.python import PythonOperator

args = {
    "owner": "airflow",
    "start_date": datetime.datetime(2025, 1, 1),
}

# Periodic DAG so the scheduler creates scheduled runs and emits the
# airflow_dagrun_schedule_delay metric used by the Airflow Schedule Delay panel.
dag = DAG(
    dag_id="scheduled_noop_dag",
    default_args=args,
    schedule="* * * * *",
    catchup=False,
    tags=["noop", "monitoring"],
    is_paused_upon_creation=False,
)


def noop():
    print("Running scheduled no-op task")


task = PythonOperator(
    task_id="noop",
    python_callable=noop,
    dag=dag,
)
