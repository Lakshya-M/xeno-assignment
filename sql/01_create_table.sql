CREATE TABLE IF NOT EXISTS customers (
  customer_id VARCHAR(64) PRIMARY KEY,
  full_name   VARCHAR(255),
  email       VARCHAR(255),
  phone       CHAR(10),
  city        VARCHAR(100),
  signup_date DATE
);
