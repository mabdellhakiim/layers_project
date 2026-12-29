with numbered as (
    select *,
        row_number() over (
            partition by source_month, vendorid, tpep_pickup_datetime,
                         tpep_dropoff_datetime, pulocationid, dolocationid, total_amount
        ) as copy_number
    from {{ source('raw', 'yellow_trips') }}
)

select
    source_month,
    vendorid              as vendor_id,
    tpep_pickup_datetime  as pickup_at,
    tpep_dropoff_datetime as dropoff_at,
    pulocationid          as pickup_location_id,
    dolocationid          as dropoff_location_id,
    passenger_count,
    trip_distance,
    payment_type,
    fare_amount,
    tip_amount,
    total_amount,
    case
        when tpep_dropoff_datetime <= tpep_pickup_datetime then 'bad_duration'
        when trip_distance <= 0 then 'zero_distance'
        when total_amount < 0 then 'negative_amount'
        when to_char(tpep_pickup_datetime, 'YYYY-MM') <> source_month then 'wrong_month'
        when copy_number > 1 then 'duplicate'
        when fare_amount < 0 or tip_amount < 0 then 'negative_fare_or_tip'
        when trip_distance > 500 then 'unrealistic_distance'
        when tpep_dropoff_datetime - tpep_pickup_datetime > interval '24 hours' then 'duration_over_24h'
    end as reject_reason
from numbered