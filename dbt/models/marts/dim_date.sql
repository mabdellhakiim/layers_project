with bounds as (
    select min(pickup_at)::date as first_day, max(pickup_at)::date as last_day
    from {{ ref('stg_trips') }}
)
select
    d::date as date_day,
    extract(year from d)::int as year,
    extract(month from d)::int as month,
    extract(isodow from d)::int as day_of_week,  
    trim(to_char(d, 'Day')) as day_name,
    extract(isodow from d) in (6, 7) as is_weekend
from bounds, generate_series(first_day, last_day, interval '1 day') as d