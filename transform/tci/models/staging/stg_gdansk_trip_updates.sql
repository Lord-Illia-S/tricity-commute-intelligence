select
    'gdansk' as city,
    trip_id,
    nullif(route_id, '') as route_id,
    stop_id,
    stop_sequence,
    arrival_delay as delay_seconds,
    null::timestamptz as scheduled_time,
    fetched_at
from {{ raw_source('raw_gdansk_trip_updates', 'gdansk_trip_updates') }} where arrival_delay is not null
