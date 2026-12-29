select source_month,
       round(sum(fare_amount) / nullif(sum(trip_distance), 0), 2) as fare_per_mile
from {{ ref('fact_trips') }}
group by source_month