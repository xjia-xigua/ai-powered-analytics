select
    order_item_id,
    order_id,
    quantity,
    unit_price,
    discount_amount,
    quantity * unit_price - discount_amount as net_item_amount
from {{ source('raw', 'order_items') }}