-- When did late deliveries spike?
SELECT purchase_month,
       COUNT(*)             AS orders,
       AVG(is_late::INT)    AS late_rate,
       AVG(review_score)    AS avg_review
FROM fact_orders
WHERE is_delivered AND purchase_month >= DATE '2017-01-01'
GROUP BY purchase_month
ORDER BY purchase_month;
