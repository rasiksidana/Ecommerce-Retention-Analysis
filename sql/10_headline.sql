-- How big is the late-delivery problem?
SELECT is_late,
       COUNT(*)                                   AS orders,
       COUNT(*) * 1.0 / SUM(COUNT(*)) OVER ()     AS share_of_orders,
       SUM(order_value)                           AS order_value,
       AVG(delivery_days)                         AS avg_delivery_days,
       AVG(review_score)                          AS avg_review,
       AVG(CASE WHEN review_score <= 2 THEN 1.0 WHEN review_score > 2 THEN 0 END) AS bad_review_rate
FROM fact_orders
WHERE is_delivered
GROUP BY is_late
ORDER BY is_late;
