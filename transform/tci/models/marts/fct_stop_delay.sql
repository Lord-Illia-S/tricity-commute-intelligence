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
),

gdansk_schedule as (
    select
        s.trip_id,
        s.stop_sequence,
        s.arrival_time,
        t.service_id
    from {{ ref('stg_stop_times') }} as s
    left join {{ ref('stg_trips') }} as t
        on s.trip_id = t.trip_id
        and s.city = t.city
    where s.city = 'gdansk'
    qualify row_number() over (partition by s.trip_id, s.stop_sequence order by s.snapshot_date desc, t.snapshot_date desc) = 1
)

select
    r.city,
    r.trip_id,
    r.route_id,
    r.stop_id,
    r.stop_sequence,
    r.delay_seconds,
    coalesce(r.scheduled_time, (strptime(right(s.service_id, 8), '%Y%m%d')::timestamp + s.arrival_time::interval) at time zone 'Europe/Warsaw') as scheduled_time,
    r.service_day,
    r.fetched_at as observed_at
from ranked as r
left join gdansk_schedule as s
    on r.city = 'gdansk'
    and r.trip_id = s.trip_id
    and r.stop_sequence = s.stop_sequence
where r.rn = 1
