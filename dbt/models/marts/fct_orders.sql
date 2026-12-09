select
    orders.order_id,
    orders.ordered_at,
    orders.status,
    orders.customer_id,
    amounts.item_count,
    amounts.net_order_amount
from {{ ref('stg_orders') }} as orders
left join {{ ref('int_order_amounts') }} as amounts
    on orders.order_id = amounts.order_id