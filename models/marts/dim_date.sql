-- one row per day; the end date is not included
with days as (

    {{ dbt.date_spine('day', "cast('2025-01-01' as date)", "cast('2026-12-01' as date)") }}

)

select
    cast(date_day as date)                      as full_date,
    year(date_day)                              as year_number,
    month(date_day)                             as month_number,
    cast(date_trunc('month', date_day) as date) as month_start
from days