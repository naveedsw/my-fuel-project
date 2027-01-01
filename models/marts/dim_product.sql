select product_code, product
from {{ source('my_fuel_raw', 'products') }}