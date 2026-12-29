select * from {{ ref('fact_trips') }}
where to_char(pickup_at, 'YYYY-MM') <> source_month