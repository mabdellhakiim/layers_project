select * from {{ ref('stg_trips_flagged') }}
where reject_reason is null