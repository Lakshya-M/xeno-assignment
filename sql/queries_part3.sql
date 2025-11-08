SELECT DATE_FORMAT(signup_date, '%Y-%m') AS ym, COUNT(*) AS signups
FROM customers
WHERE signup_date >= DATE('2025-04-16') - INTERVAL 6 MONTH
  AND signup_date <= DATE('2025-04-16')
GROUP BY ym
ORDER BY ym;

SELECT city, COUNT(*) AS customers_count
FROM customers
GROUP BY city
HAVING COUNT(*) > 20
ORDER BY customers_count DESC;

SELECT signup_date, COUNT(*) AS signups
FROM customers
GROUP BY signup_date
ORDER BY signups DESC, signup_date DESC
LIMIT 1;

ALTER TABLE customers ADD COLUMN signup_day VARCHAR(10);
UPDATE customers SET signup_day = DAYNAME(signup_date);

SELECT signup_day, COUNT(*) AS signups
FROM customers
GROUP BY signup_day
ORDER BY signups DESC
LIMIT 1;
