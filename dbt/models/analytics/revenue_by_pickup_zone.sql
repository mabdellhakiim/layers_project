select f.source_month, z.borough, z.zone_name,
       count(*) as trips, sum(f.total_amount) as revenue
from {{ ref('fact_trips') }} f
join {{ ref('dim_zone') }} z on z.location_id = f.pickup_location_id
group by f.source_month, z.location_id, z.borough, z.zone_name
order by f.source_month, revenue desc