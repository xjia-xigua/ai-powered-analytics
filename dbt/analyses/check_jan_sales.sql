select
    sum(net_order_amount) as sales_revenue
from {{ ref('fct_orders') }}
where status = 'completed'
  and ordered_at >= timestamp '2026-01-01 00:00:00+00'
  and ordered_at < timestamp '2026-02-01 00:00:00+00';