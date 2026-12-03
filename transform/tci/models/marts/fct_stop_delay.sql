with unioned as (
    select * from {{ ref('stg_gdansk_trip_updates')}}
    union all
    select * from {{ ref('stg_gdynia_delays')}}
),

ranked as (
    select
        *,
        (fetched_at at time zone 'Europe/Warsaw')::date as service_day,
        row_number() over (partition by city, trip_id, stop_id, (fetched_at at time zone 'Europe/Warsaw')::date order by fetched_at desc) as rn
    from unioned
)

select
    city,
    trip_id,
    route_id,
    stop_id,
    stop_sequence,
    delay_seconds,
    scheduled_time,
    service_day,
    fetched_at as observed_at
from ranked where rn = 1
