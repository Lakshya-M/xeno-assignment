SELECT * FROM customers WHERE city = 'Delhi';

SELECT COUNT(*) AS signups_last_30_days
FROM customers
WHERE signup_date >= DATE('2025-04-16') - INTERVAL 30 DAY
  AND signup_date <= DATE('2025-04-16');

SELECT DISTINCT city FROM customers;

SELECT city, COUNT(*) AS signups
FROM customers
GROUP BY city
ORDER BY signups DESC
LIMIT 3;

SELECT c.*
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.customer_id
WHERE o.customer_id IS NULL;
