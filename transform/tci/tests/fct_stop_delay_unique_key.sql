select city, trip_id, stop_id, service_day, count(*) as n
from {{ ref('fct_stop_delay') }}
group by city, trip_id, stop_id, service_day
having count(*) > 1
