select * from {{ ref('fact_trips') }}
where fare_amount < 0 or tip_amount < 0
