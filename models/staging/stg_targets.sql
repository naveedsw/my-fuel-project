select
    cast(month as date)         as target_month,
    upper(trim(station_code))   as station_code,
    product,
    cast(target_litres as int)  as target_litres
from {{ source('my_fuel_raw', 'monthly_targets') }}