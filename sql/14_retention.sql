-- Do customers come back less often after a late first order?
SELECT is_late,
       COUNT(*)                      AS customers,
       SUM(came_back::INT)::INT           AS came_back,
       AVG(came_back::INT)           AS repeat_rate
FROM first_orders
WHERE has_full_window
GROUP BY is_late
ORDER BY is_late;
