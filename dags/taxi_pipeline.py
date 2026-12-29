from datetime import timedelta

import pendulum
from airflow.providers.standard.operators.bash import BashOperator
from airflow.sdk import Param, dag, get_current_context, task
from airflow.timetables.interval import CronDataIntervalTimetable

from ingestion.download import extract as extract_month
from ingestion.load import load as load_month
from ingestion.validate import validate as validate_month

DBT = "cd /opt/airflow/dbt && /opt/dbt/bin/dbt"


@dag(
    dag_id="taxi_pipeline",
    schedule=CronDataIntervalTimetable("0 0 1 * *", timezone="UTC"),  # كل أول شهر
    start_date=pendulum.datetime(2024, 1, 1, tz="UTC"),
    catchup=False,
    max_active_runs=1,          # run واحد بس في المرة
    default_args={"retries": 2, "retry_delay": timedelta(minutes=2)},
    params={"month": Param("", type="string")},
)
def taxi_pipeline():

    @task
    def extract():
        context = get_current_context()
        month = context["params"]["month"]
        if not month:
            start = context["data_interval_start"]
            if context["dag_run"].run_type == "scheduled":
                start = start.subtract(months=2)   # TLC بتنشر متأخر شهرين
            month = start.strftime("%Y-%m")
        extract_month(month)
        return month

    @task(retries=0)            # الملف البايظ مش هيتصلح بالإعادة
    def validate(month):
        validate_month(month)
        return month

    @task
    def load(month):
        load_month(month)

    dbt_run = BashOperator(
        task_id="dbt_run",
        bash_command=DBT + """ run --profiles-dir . --vars 'month: "{{ ti.xcom_pull(task_ids="extract") }}"'""",
    )
    dbt_test = BashOperator(
        task_id="dbt_test",
        bash_command=DBT + " test --profiles-dir .",
        retries=0,
    )
    
    dbt_docs = BashOperator(
        task_id="dbt_docs",
        bash_command=DBT + " docs generate --static --profiles-dir . --target-path /opt/airflow/dbt/target",
    )
    load(validate(extract())) >> dbt_run >> dbt_test >> dbt_docs


taxi_pipeline()