select
    locationid as location_id,
    case when borough = 'N/A' then 'Unknown' else borough end as borough,
    case when zone = 'N/A' then 'Unknown' else zone end as zone_name,
    service_zone
from {{ source('raw', 'taxi_zone_lookup') }}