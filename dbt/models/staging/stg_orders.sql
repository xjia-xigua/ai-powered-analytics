SELECT
    order_id,
    ordered_at,
    lower(trim(status)) as status
from {{source('raw', 'orders')}}