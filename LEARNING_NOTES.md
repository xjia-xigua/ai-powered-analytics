#learning notes

## calculate sales revenue
- only include orders with status "completed"
- use the order placed time "ordered_at"
- calculate the revenue as price minues discount
- the history result(for example "order status") might change, but we calculate according to the saved status
- the time includes from 2026 Jan 00:00(included) to 2026 Feb 00:00 (excluded)


## sales revenue calculation result: 90
saved query in analyses - check_jan_sales

## data pipeline
raw -> staging -> int_order_amounts -> fct_orders

## validation
unit test - Validate order aggregation logic using fixed inputs and explicit expected outputs
singular test - Reconcile order presence and net amounts between raw data and fct_orders

