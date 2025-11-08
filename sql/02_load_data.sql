LOAD DATA INFILE '/var/lib/mysql-files/staging_valid.csv'
INTO TABLE customers
FIELDS TERMINATED BY ','
ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 LINES
(customer_id, full_name, email, phone, city, @sdate)
SET signup_date = STR_TO_DATE(@sdate, '%Y-%m-%d');
