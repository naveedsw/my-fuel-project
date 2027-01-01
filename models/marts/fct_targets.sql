-- one row per month, station and product
select target_month, station_code, product, target_litres
from {{ ref('stg_targets') }}