-- Did the seller hand the parcel over late, or did it go late afterwards?
SELECT seller_missed_handover,
       COUNT(*)          AS orders,
       SUM(is_late::INT)::INT AS late_orders,
       AVG(is_late::INT) AS late_rate
FROM fact_orders
WHERE is_delivered AND seller_missed_handover IS NOT NULL
GROUP BY seller_missed_handover
ORDER BY seller_missed_handover;
