select * from {{ ref('fact_trips') }}
where pickup_at is null or dropoff_at is null or trip_distance is null
   or fare_amount is null or total_amount is null