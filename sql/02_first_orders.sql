-- One row per customer whose FIRST order was delivered, with their next order.
--
-- Only orders placed AFTER the first parcel arrived count as "coming back":
-- an order placed before arrival can't be a reaction to how delivery went.

CREATE OR REPLACE TABLE first_orders AS
WITH next_order AS (
    SELECT f.order_id, MIN(n.purchased_at) AS next_purchased_at
    FROM fact_orders f
    JOIN fact_orders n
      ON n.customer_unique_id = f.customer_unique_id
     AND n.purchased_at > f.delivered_at
    WHERE f.order_number = 1 AND f.is_delivered
    GROUP BY f.order_id
)
SELECT f.*,
       n.next_purchased_at,
       -- Customers delivered too close to the end of the data can't be judged yet.
       f.delivered_at <= p.data_end - p.window_days * INTERVAL 1 DAY AS has_full_window,
       COALESCE(n.next_purchased_at <= f.delivered_at + p.window_days * INTERVAL 1 DAY, FALSE) AS came_back
FROM fact_orders f
CROSS JOIN params p
LEFT JOIN next_order n USING (order_id)
WHERE f.order_number = 1 AND f.is_delivered;
