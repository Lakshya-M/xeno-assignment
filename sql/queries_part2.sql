ALTER TABLE customers ADD COLUMN is_gmail ENUM('Yes','No');
UPDATE customers
SET is_gmail = CASE WHEN LOWER(SUBSTRING_INDEX(email,'@',-1)) = 'gmail.com' THEN 'Yes' ELSE 'No' END;

ALTER TABLE customers ADD COLUMN first_name VARCHAR(100);
UPDATE customers
SET first_name = TRIM(SUBSTRING_INDEX(full_name, ' ', 1));

ALTER TABLE customers ADD COLUMN signup_month VARCHAR(20);
UPDATE customers
SET signup_month = DATE_FORMAT(signup_date, '%M');

SELECT 
    DAYNAME(signup_date) AS weekday,
    COUNT(*) AS gmail_signups
FROM customers
WHERE is_gmail = 'Yes'
GROUP BY weekday
ORDER BY FIELD(weekday,'Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday');


CREATE TABLE IF NOT EXISTS vip_customers AS
SELECT *
FROM customers
WHERE city IN ('Delhi','Mumbai','Bangalore')
  AND signup_date BETWEEN DATE('2025-04-16') - INTERVAL 60 DAY AND DATE('2025-04-16');
