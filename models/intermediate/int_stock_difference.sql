select
*,
opening_litres + received_litres - sold_litres   as expected_closing_litres,
closing_litres - (opening_litres + received_litres - sold_litres)   as stock_difference_litres
from {{ ref('stg_sales') }}