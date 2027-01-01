{{ config(severity = 'warn') }}
select
month_start,
station_label,
product,
sold_litres,
stock_difference_litres
from {{ ref('rpt_station_month') }}
where stock_difference_litres < -0.01 * sold_litres