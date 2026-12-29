select pu.zone_name as pickup_zone, dr.zone_name as dropoff_zone, count(*) as trips
from {{ ref('fact_trips') }} f
join {{ ref('dim_zone') }} pu on pu.location_id = f.pickup_location_id
join {{ ref('dim_zone') }} dr on dr.location_id = f.dropoff_location_id
group by f.pickup_location_id, f.dropoff_location_id, pu.zone_name, dr.zone_name
order by trips desc
limit 10