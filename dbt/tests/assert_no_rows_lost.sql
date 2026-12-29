select 1
where (select count(*) from {{ source('raw', 'yellow_trips') }})
   <> (select count(*) from {{ ref('fact_trips') }})
    + (select count(*) from {{ ref('rejected_trips') }})