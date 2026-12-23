-- One row per order, with money, review, seller and delivery facts attached.
-- Every one-to-many table is aggregated to order level BEFORE joining, so that
-- joining items to reviews can't multiply rows and inflate revenue.

CREATE OR REPLACE VIEW order_money AS
SELECT order_id,
       SUM(price)                 AS item_value,
       SUM(freight_value)         AS freight_value,
       SUM(price + freight_value) AS order_value,
       COUNT(*)                   AS items,
       MAX(shipping_limit_date)   AS seller_deadline,
       MIN(seller_id)             AS seller_id,   -- 98.7% of orders have one seller
       MIN(product_id)            AS product_id
FROM order_items
GROUP BY order_id;

-- A few orders have several reviews, so scores are averaged per order.
CREATE OR REPLACE VIEW order_review AS
SELECT order_id,
       AVG(review_score)                AS review_score,
       MIN(review_creation_date)::DATE  AS survey_date
FROM order_reviews
GROUP BY order_id;

CREATE OR REPLACE TABLE fact_orders AS
SELECT o.order_id,
       c.customer_unique_id,          -- the person; customer_id is new for every order
       c.customer_state,
       s.seller_id,
       s.seller_state,
       COALESCE(TRIM(t.product_category_name_english), p.product_category_name, 'unknown') AS category,
       o.order_status,
       o.order_purchase_timestamp      AS purchased_at,
       o.order_delivered_customer_date AS delivered_at,
       o.order_estimated_delivery_date::DATE AS promised_date,
       DATE_TRUNC('month', o.order_purchase_timestamp)::DATE AS purchase_month,
       m.item_value, m.freight_value, m.order_value, m.items,
       r.review_score, r.survey_date,
       o.order_delivered_customer_date::DATE - o.order_purchase_timestamp::DATE AS delivery_days,
       -- positive = days late, zero or negative = on time
       o.order_delivered_customer_date::DATE - o.order_estimated_delivery_date::DATE AS days_late,
       o.order_delivered_customer_date::DATE > o.order_estimated_delivery_date::DATE AS is_late,
       o.order_delivered_carrier_date > m.seller_deadline AS seller_missed_handover,
       r.survey_date < o.order_delivered_customer_date::DATE AS surveyed_before_arrival,
       o.order_status = 'delivered' AND o.order_delivered_customer_date IS NOT NULL AS is_delivered,
       ROW_NUMBER() OVER (PARTITION BY c.customer_unique_id
                          ORDER BY o.order_purchase_timestamp, o.order_id) AS order_number
FROM orders o
JOIN customers c USING (customer_id)
LEFT JOIN order_money  m USING (order_id)
LEFT JOIN order_review r USING (order_id)
LEFT JOIN sellers      s ON s.seller_id = m.seller_id
LEFT JOIN products     p ON p.product_id = m.product_id
LEFT JOIN category_translation t ON t.product_category_name = p.product_category_name;
