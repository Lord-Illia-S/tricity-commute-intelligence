select
    'gdynia' as city,
    trip_id::varchar as trip_id,
    route_id::varchar as route_id,
    stop_id,
    null::bigint as stop_sequence,
    delay_seconds,
    theoretical_at as scheduled_time,
    fetched_at
from {{ raw_source('raw_gdynia_delays', 'gdynia') }}
