with hourly as (
    select f.source_month, d.day_of_week, d.day_name,
           extract(hour from f.pickup_at)::int as pickup_hour,
           count(*) as trips
    from {{ ref('fact_trips') }} f
    join {{ ref('dim_date') }} d on d.date_day = f.pickup_date
    group by 1, 2, 3, 4
)
select *,
       rank() over (partition by source_month, day_of_week order by trips desc) as hour_rank
from hourly
order by source_month, day_of_week, hour_rank