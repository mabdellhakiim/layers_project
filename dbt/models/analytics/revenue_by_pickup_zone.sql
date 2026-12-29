select z.borough, z.zone_name, count(*) as trips, sum(f.total_amount) as revenue
from {{ ref('fact_trips') }} f
join {{ ref('dim_zone') }} z on z.location_id = f.pickup_location_id
group by z.location_id, z.borough, z.zone_name
order by revenue desc