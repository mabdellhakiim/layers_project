SELECT
    source_month,

    COUNT(*) AS total_trips,

    COUNT(passenger_count) AS available_passenger_count,

    COUNT(*) FILTER (
        WHERE passenger_count IS NULL
    ) AS missing_passenger_count,

    ROUND(
        100.0 * COUNT(passenger_count) / NULLIF(COUNT(*), 0),
        2
    ) AS passenger_data_completeness_pct

FROM {{ ref('stg_trips') }}

GROUP BY source_month