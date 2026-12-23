-- Does a small delay hurt, or only a long one?
SELECT CASE WHEN days_late <= -8 THEN '1. 8+ days early'
            WHEN days_late <= 0  THEN '2. 0-7 days early'
            WHEN days_late <= 3  THEN '3. 1-3 days late'
            WHEN days_late <= 7  THEN '4. 4-7 days late'
            WHEN days_late <= 14 THEN '5. 8-14 days late'
            ELSE                      '6. 15+ days late' END AS timing,
       COUNT(*)          AS orders,
       AVG(review_score) AS avg_review,
       AVG(CASE WHEN review_score <= 2 THEN 1.0 WHEN review_score > 2 THEN 0 END) AS bad_review_rate
FROM fact_orders
WHERE is_delivered
GROUP BY timing
ORDER BY timing;
