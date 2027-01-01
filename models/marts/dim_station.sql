select
    upper(trim(station_code))               as station_code,
    station_name,
    city,
    province,
    concat(station_name, ', ', city)        as station_label
from {{ source('my_fuel_raw', 'stations') }}