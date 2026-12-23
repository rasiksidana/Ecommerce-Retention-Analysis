-- Are late orders concentrated in a few sellers, beyond their share of sales?
WITH per_seller AS (
    SELECT seller_id, COUNT(*) AS orders, SUM(is_late::INT) AS late_orders
    FROM fact_orders
    WHERE is_delivered
    GROUP BY seller_id
), ranked AS (
    SELECT *, ROW_NUMBER() OVER (ORDER BY late_orders DESC, seller_id) AS seller_rank
    FROM per_seller
)
SELECT COUNT(*)                                                        AS sellers,
       SUM(late_orders) FILTER (seller_rank <= 100) * 1.0 / SUM(late_orders) AS top100_share_of_late,
       SUM(orders)      FILTER (seller_rank <= 100) * 1.0 / SUM(orders)      AS top100_share_of_orders
FROM ranked;
