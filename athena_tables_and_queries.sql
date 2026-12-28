CREATE DATABASE IF NOT EXISTS metromart;

CREATE EXTERNAL TABLE IF NOT EXISTS metromart.orders (order_id string, customer_id string, product_id string, channel string, order_status string, quantity int, unit_price decimal(12,2), discount decimal(12,2), event_ts timestamp, gross_amount decimal(14,2), net_amount decimal(14,2))
PARTITIONED BY (event_date date)
STORED AS PARQUET LOCATION 's3://<bucket>/curated/orders/';
MSCK REPAIR TABLE metromart.orders;

CREATE EXTERNAL TABLE IF NOT EXISTS metromart.payments (payment_id string, order_id string, payment_amount decimal(12,2), payment_status string, payment_method string, event_ts timestamp)
PARTITIONED BY (event_date date)
STORED AS PARQUET LOCATION 's3://<bucket>/curated/payments/';
MSCK REPAIR TABLE metromart.payments;

CREATE EXTERNAL TABLE IF NOT EXISTS metromart.inventory (event_id string, product_id string, location_id string, stock_change int, event_type string, event_ts timestamp)
PARTITIONED BY (event_date date)
STORED AS PARQUET LOCATION 's3://<bucket>/curated/inventory/';
MSCK REPAIR TABLE metromart.inventory;

CREATE EXTERNAL TABLE IF NOT EXISTS metromart.delivery (event_id string, order_id string, delivery_status string, location_id string, event_ts timestamp)
PARTITIONED BY (event_date date)
STORED AS PARQUET LOCATION 's3://<bucket>/curated/delivery/';
MSCK REPAIR TABLE metromart.delivery;

CREATE EXTERNAL TABLE IF NOT EXISTS metromart.customers (customer_id string, city string, customer_segment string)
STORED AS PARQUET LOCATION 's3://<bucket>/curated/customers/';

-- Net sales by channel
SELECT channel, count(*) AS orders, sum(net_amount) AS net_sales
FROM metromart.orders WHERE order_status <> 'CANCELLED' GROUP BY channel ORDER BY channel;

-- Net sales by city
SELECT c.city, count(*) AS orders, sum(o.net_amount) AS net_sales
FROM metromart.orders o JOIN metromart.customers c ON o.customer_id = c.customer_id
WHERE o.order_status <> 'CANCELLED' GROUP BY c.city ORDER BY c.city;
