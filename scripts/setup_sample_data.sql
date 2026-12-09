CREATE TABLE `smooth-league-516411-m6.raw.orders` (
  order_id STRING,
  ordered_at TIMESTAMP,
  status STRING
);

CREATE TABLE `smooth-league-516411-m6.raw.order_items` (
  order_item_id STRING,
  order_id STRING,
  quantity INT64,
  unit_price NUMERIC,
  discount_amount NUMERIC
);

INSERT INTO `smooth-league-516411-m6.raw.orders`
  (order_id, ordered_at, status)
VALUES
  ('A', TIMESTAMP '2026-01-10 10:00:00+00', 'completed'),
  ('B', TIMESTAMP '2026-01-15 10:00:00+00', 'cancelled'),
  ('C', TIMESTAMP '2026-02-01 00:00:00+00', 'completed');

INSERT INTO `smooth-league-516411-m6.raw.order_items`
  (order_item_id, order_id, quantity, unit_price, discount_amount)
VALUES
  ('A-1', 'A', 2, 30, 5),
  ('A-2', 'A', 1, 40, 5),
  ('B-1', 'B', 1, 200, 0),
  ('C-1', 'C', 1, 300, 20);



CREATE TABLE IF NOT EXISTS
  `smooth-league-516411-m6.raw.customers` (
    customer_id STRING,
    country STRING
  );



INSERT INTO `smooth-league-516411-m6.raw.customers`
    (customer_id, country)
SELECT
    sample.customer_id,
    sample.country
FROM UNNEST([
    STRUCT('C001' AS customer_id, 'CN' AS country),
    STRUCT('C002' AS customer_id, 'US' AS country)
]) AS sample
WHERE NOT EXISTS (
    SELECT 1
    FROM `smooth-league-516411-m6.raw.customers` AS existing
    WHERE existing.customer_id = sample.customer_id
);


ALTER TABLE `smooth-league-516411-m6.raw.orders`
ADD COLUMN IF NOT EXISTS customer_id STRING;

UPDATE `smooth-league-516411-m6.raw.orders`
SET customer_id = CASE
    WHEN order_id IN ('A', 'B') THEN 'C001'
    WHEN order_id = 'C' THEN 'C002'
END
WHERE order_id IN ('A', 'B', 'C');