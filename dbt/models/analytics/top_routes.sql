with routes as (
    select f.source_month,
           pu.zone_name as pickup_zone,
           dr.zone_name as dropoff_zone,
           count(*) as trips,
           row_number() over (
               partition by f.source_month
               order by count(*) desc, f.pickup_location_id, f.dropoff_location_id
           ) as route_rank
    from {{ ref('fact_trips') }} f
    join {{ ref('dim_zone') }} pu on pu.location_id = f.pickup_location_id
    join {{ ref('dim_zone') }} dr on dr.location_id = f.dropoff_location_id
    group by f.source_month, f.pickup_location_id, f.dropoff_location_id,
             pu.zone_name, dr.zone_name
)
select *
from routes
where route_rank <= 10
order by source_month, route_rank
