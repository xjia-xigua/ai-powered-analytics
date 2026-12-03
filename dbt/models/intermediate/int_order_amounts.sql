select
    order_id,
    count(*) as item_count,
    sum(net_item_amount) as net_order_amount
from {{ ref('stg_order_items') }}
group by order_id