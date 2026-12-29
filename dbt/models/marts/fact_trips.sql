{{ config(
    materialized='incremental',
    incremental_strategy='delete+insert',
    unique_key='source_month'
) }}

select
    md5(concat_ws('|', source_month, vendor_id, pickup_at, dropoff_at,
                  pickup_location_id, dropoff_location_id, total_amount)) as trip_id,
    source_month,
    vendor_id,
    pickup_at,
    dropoff_at,
    pickup_at::date as pickup_date,
    pickup_location_id,
    dropoff_location_id,
    payment_type as payment_type_id,
    passenger_count,
    trip_distance,
    extract(epoch from dropoff_at - pickup_at) / 60 as duration_minutes,
    fare_amount,
    tip_amount,
    total_amount
from {{ ref('stg_trips') }}

{% if is_incremental() and var('month', none) %}
where source_month = '{{ var("month") }}'
{% endif %}