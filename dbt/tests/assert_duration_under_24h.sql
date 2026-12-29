select * from {{ ref('fact_trips') }}
where duration_minutes > 24 * 60