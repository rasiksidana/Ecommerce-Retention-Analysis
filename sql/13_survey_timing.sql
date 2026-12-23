-- Late orders are often surveyed before the parcel arrives. Compare within
-- lateness bands, so that very late orders don't distort the comparison.
SELECT CASE WHEN days_late <= 3  THEN '1. 1-3 days late'
            WHEN days_late <= 7  THEN '2. 4-7 days late'
            WHEN days_late <= 14 THEN '3. 8-14 days late'
            ELSE                      '4. 15+ days late' END AS timing,
       surveyed_before_arrival,
       COUNT(*)          AS reviewed_orders,
       AVG(review_score) AS avg_review
FROM fact_orders
WHERE is_delivered AND is_late AND review_score IS NOT NULL
GROUP BY timing, surveyed_before_arrival
ORDER BY timing, surveyed_before_arrival;
