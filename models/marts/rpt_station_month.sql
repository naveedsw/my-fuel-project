-- small summary table for the hosted dashboard
with sales as (

    select
        cast(date_trunc('month', sale_date) as date)    as month_start,
        station_code,
        product,
        sum(sold_litres)                                as sold_litres,
        sum(revenue)                                    as revenue,
        sum(stock_difference_litres)                    as stock_difference_litres
    from {{ ref('fct_daily_sales') }}
    group by 1, 2, 3

)

select
    sales.month_start,
    stations.station_label,
    sales.product,
    sales.sold_litres,
    targets.target_litres,
    sales.revenue,
    sales.stock_difference_litres
from sales
left join {{ ref('fct_targets') }} as targets
    on  sales.month_start = targets.target_month
    and sales.station_code = targets.station_code
    and sales.product = targets.product
left join {{ ref('dim_station') }} as stations
    on sales.station_code = stations.station_code
order by 1, 2, 3