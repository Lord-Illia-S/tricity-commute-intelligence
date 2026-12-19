select
    coalesce(s.route_id, t.route_id) as route_id,
    r.route_short_name,
    s.scheduled_time,
    s.delay_seconds,
    s.city
from {{ ref('fct_stop_delay') }} as s
left join (
    select trip_id, city, route_id
    from {{ ref('stg_trips') }}
    qualify row_number() over (partition by city, trip_id order by snapshot_date desc) = 1
) as t
    on s.trip_id = t.trip_id
    and s.city = t.city
left join (
    select route_id, city, route_short_name
    from {{ ref('stg_routes') }}
    qualify row_number() over (partition by city, route_id order by snapshot_date desc) = 1
) as r
    on coalesce(s.route_id, t.route_id) = r.route_id
    and s.city = r.city
