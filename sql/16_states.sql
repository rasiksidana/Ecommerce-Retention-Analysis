-- Where do late deliveries happen? States with at least 500 delivered orders.
SELECT customer_state,
       COUNT(*)              AS orders,
       SUM(is_late::INT)::INT     AS late_orders,
       AVG(is_late::INT)     AS late_rate,
       AVG(delivery_days)    AS avg_delivery_days,
       AVG(-days_late)       AS avg_days_ahead_of_promise
FROM fact_orders
WHERE is_delivered
GROUP BY customer_state
HAVING COUNT(*) >= 500
ORDER BY late_rate DESC;
