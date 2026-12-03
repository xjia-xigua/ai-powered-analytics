with raw_item_amounts as (

    select
        order_id,
        sum(quantity*unit_price - discount_amount) as expected_amount
    from {{ source('raw', 'order_items')}}
    group by order_id
),

expected_orders as (
    
    select 
        orders.order_id,
        amounts.expected_amount
    from {{source('raw', 'orders')}} as orders
    left join raw_item_amounts as amounts
        on orders.order_id = amounts.order_id
),

actual_orders as (

    select
        order_id,
        net_order_amount as actual_amount
    from {{ ref('fct_orders')}}

),

comparison as (
    
    select
        coalesce(expected.order_id, actual.order_id) as order_id,
        expected.expected_amount,
        actual.actual_amount,
        case 
            when expected.order_id is null
                then 'unexpected_order_in_mart'
            when actual.order_id is null
                then 'missing_order_in_mart'
            when expected.expected_amount is null
                then 'missing expected_amount'
            when actual.actual_amount is null
                then 'missing_actual_amount'
            when expected.expected_amount
                is distinct from actual.actual_amount
                then 'amount_dismatch'
        end as failure_reason 
    from expected_orders as expected
    full outer join actual_orders as actual
        on expected.order_id = actual.order_id
)


select *
from comparison
where failure_reason is not null