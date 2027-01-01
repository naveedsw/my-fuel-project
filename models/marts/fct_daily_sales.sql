select
concat(station_code, '|', product, '|', cast(sale_date as string)) as sale_key,
sale_date,
station_code,
product,
sold_litres,
price_per_litre,
sold_litres * price_per_litre               
as revenue,
stock_difference_litres,
stock_difference_litres * price_per_litre   as stock_difference_value
from {{ ref('int_stock_difference') }}