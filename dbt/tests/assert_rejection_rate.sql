select source_month
from {{ ref('stg_trips_flagged') }}
group by source_month
having count(reject_reason) > {{ var('max_rejection_rate', 0.10) }} * count(*)
    