-- Is it the long wait or the broken promise? Compare orders that took the
-- same number of days, split by whether the promised date was met.
SELECT (delivery_days // 5) * 5 AS wait_from_days,
       is_late,
       COUNT(review_score)      AS reviewed_orders,
       AVG(review_score)        AS avg_review
FROM fact_orders
WHERE is_delivered AND delivery_days BETWEEN 10 AND 34
GROUP BY wait_from_days, is_late
ORDER BY wait_from_days, is_late;
