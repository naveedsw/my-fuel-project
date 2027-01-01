-- one clean row per day, station and product
with cleaned as (
    select
        cast(date as date)                      as sale_date,
        upper(trim(station_code))               as station_code,
        case
            when lower(trim(product)) in ('petrol', 'pmg')      then 'Petrol'
            when lower(trim(product)) in ('diesel', 'hsd')      then 'Diesel'
            when lower(trim(product)) in ('hi-octane', 'hobc')  then 'Hi-Octane'
        end                                     as product,
        cast(opening_litres as int)             as opening_litres,
        cast(received_litres as int)            as received_litres,
        cast(sold_litres as int)                as sold_litres,
        cast(closing_litres as int)             as closing_litres,
        cast(price_per_litre as decimal(10, 2)) as price_per_litre
    from {{ source('my_fuel_raw', 'daily_sales') }}
)
select *
from cleaned-- the raw file contains duplicates: keep one row for each day, station and product
qualify row_number() over (
    partition by sale_date, station_code, product
    order by sold_litres
) = 1