FROM apache/airflow:3.3.1-python3.12

RUN pip install --no-cache-dir "apache-airflow==${AIRFLOW_VERSION}" requests pyarrow psycopg2-binary

USER root
RUN python -m venv /opt/dbt && /opt/dbt/bin/pip install --no-cache-dir "dbt-core==1.11.11" "dbt-postgres==1.10.1"
USER airflow