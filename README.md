# City Mobility Platform
Monthly NYC Yellow Taxi pipeline: Airflow, dbt, PostgreSQL, Docker Compose.

## Pipeline
`extract → validate → load → dbt run → dbt test → dbt docs`

![Airflow DAG](docs/airflow_dag.png)

## Lineage
![dbt lineage](docs/lineage.png)

## Architecture
```mermaid
flowchart LR
  TLC[TLC files] --> E[extract] --> V[validate] --> L[load]
  L --> R[(raw)] --> S[(staging)]
  S --> M[(marts)] --> A[(analytics)]
  S --> X[(rejected_trips)]
  M --> T[dbt test] --> D[dbt docs]
```

## Data model
```mermaid
erDiagram
  dim_zone ||--o{ fact_trips : pickup
  dim_zone ||--o{ fact_trips : dropoff
  dim_payment_type ||--o{ fact_trips : paid_by
  dim_date ||--o{ fact_trips : on
  fact_trips {
    text trip_id PK
    int pickup_location_id FK
    int dropoff_location_id FK
    int payment_type_id FK
    date pickup_date FK
    numeric trip_distance
    numeric fare_amount
    numeric tip_amount
    numeric total_amount
  }
  dim_zone {
    int location_id PK
    text borough
    text zone_name
  }
  dim_payment_type {
    int payment_type_id PK
    text payment_type_name
  }
  dim_date {
    date date_day PK
    text day_name
    boolean is_weekend
  }
```

## Run
Requires Docker Desktop.
```bash
docker compose up -d --build
docker compose exec airflow airflow dags unpause taxi_pipeline
```
Airflow UI: http://localhost:8082. Database: localhost:5433 (taxi / taxi).

Unpausing starts one scheduled run for the latest interval. Wait for it to finish, then backfill:
```bash
docker compose exec airflow airflow backfill create --dag-id taxi_pipeline --from-date 2024-01-01 --to-date 2024-03-01 --max-active-runs 1
```
A single month can also be triggered:
```bash
docker compose exec airflow airflow dags trigger taxi_pipeline --conf '{"month":"2024-01"}'
```

## Results
```bash
docker compose exec postgres psql -U taxi -d taxi -c "select * from analytics.top_routes;"
```
Other views in `analytics`: `revenue_by_pickup_zone`, `peak_hours_by_day`, `tip_pct_by_payment_type`, `avg_fare_per_mile`.

Cash tips are not recorded by TLC, so the cash tip percentage is close to zero.

## Design choices
- Raw data is never edited.
- Reloading a month replaces it, so there are no duplicates.
- `fact_trips` is incremental by month.
- Bad rows go to `marts.rejected_trips` with a reason.
- A bad file is stopped by `validate`; bad rows are filtered by dbt.
- Runs go one at a time: parallel backfill runs failed while creating the same views.

## Limitations
- Tested with 2024 files; other years may use different column names.
- A row that breaks several rules records only the first reason.
- Local setup only (no login, simple passwords).

## Fare prediction (extra)
Live app: https://layersproject.streamlit.app

LightGBM trained in Colab on a random sample of `marts.fact_trips` (January to March 2024).

| Model | Test MAE | R2 |
|---|---|---|
| Linear (distance only) | 2.87$ | 0.897 |
| Random Forest | 2.07$ | 0.934 |
| LightGBM | 1.91$ | 0.941 |

Test results use the actual trip distance (MAE 1.91$). The app uses the typical distance per route, which gives an MAE of 2.80$ on known routes.