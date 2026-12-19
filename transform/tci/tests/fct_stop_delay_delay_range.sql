select city, trip_id, stop_id, service_day, delay_seconds
from {{ ref('fct_stop_delay') }}
where delay_seconds < -1800 or delay_seconds > 7200
