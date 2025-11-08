
# Xeno Assignment — Implementation Internship

**Automated ETL + Docker + SQL**

This submission implements the assignment as a reproducible ingestion + cleaning + loading + analytics execution pipeline.

## 1) What this repo does

| Stage                    | Meaning                                                                                                |
| ------------------------ | ------------------------------------------------------------------------------------------------------ |
| **Extract**              | vendor shares Excel file → put into `data/raw/customers_raw.xlsx`                                      |
| **Validate & Transform** | python auto-detects columns, trims, validates, normalizes, removes bad rows based on user confirmation |
| **Load**                 | cleaned CSV loaded into MySQL (running inside docker)                                                  |
| **Run**                  | assignment queries executed automatically and saved into `outputs/`                                    |

## 2) Requirements

* Python 3.9+
* Docker Desktop installed
* Excel file placed at
  `data/raw/customers_raw.xlsx`

## 3) How to run (one command)

### Linux / macOS

```bash
chmod +x run.sh
./run.sh
```

### Windows

Double click `run.bat`
OR run:

```bat
run.bat
```

→ the script will:

* ask interactive y/n questions for data quality
* spin MySQL 8 in Docker
* create DB + schema
* load cleaned CSV
* run all SQL answers
* store results in `outputs/part1.txt, part2.txt, part3.txt`

## 4) How to clean everything and reset

### Linux/macOS

```bash
./cleanup.sh
```

### Windows

```bat
cleanup.bat
```

## 5) Technical assumptions taken

| Field         | Rule                                     |
| ------------- | ---------------------------------------- |
| `customer_id` | is unique identity (primary key)         |
| Phone         | must be exactly 10 digits (no +91)       |
| Email         | must be syntactically valid + lowercased |
| Date          | coerced to SQL `YYYY-MM-DD`              |

## 6) Answers to assignment questions

### 6.1 steps before importing data (max 3 lines)

* check data integrity: duplicates, missing, wrong types
* validate critical fields: email syntax, phone number length, date parsing
* normalize strings: trim, casing, consistent formatting → then generate staging CSV

(this is implemented in `scripts/validate_and_clean.py`)

---

### 6.2 SQL Answers (Part 1)

```
SELECT * FROM customers WHERE city = 'Delhi';
```

```
SELECT COUNT(*) AS signups_last_30_days
FROM customers
WHERE signup_date >= DATE('2025-04-16') - INTERVAL 30 DAY
  AND signup_date <= DATE('2025-04-16');
```

```
SELECT DISTINCT city FROM customers;
```

```
SELECT city, COUNT(*) AS signups
FROM customers
GROUP BY city
ORDER BY signups DESC
LIMIT 3;
```

```
SELECT c.*
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.customer_id
WHERE o.customer_id IS NULL;
```

---

### 6.3 SQL Answers (Part 2)

* added `is_gmail` column, `first_name` column, `signup_month`
* gmail signups grouped by weekday

```
SELECT 
    DAYNAME(signup_date) AS weekday,
    COUNT(*) AS gmail_signups
FROM customers
WHERE is_gmail = 'Yes'
GROUP BY weekday
ORDER BY FIELD(weekday,'Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday');

```

* VIP customers table creation (Delhi, Mumbai, Bangalore, last 60 days)

```
CREATE TABLE IF NOT EXISTS vip_customers AS
SELECT *
FROM customers
WHERE city IN ('Delhi','Mumbai','Bangalore')
  AND signup_date BETWEEN DATE('2025-04-16') - INTERVAL 60 DAY AND DATE('2025-04-16');
```

---

### 6.4 SQL Answers (Part 3)

* monthly signup count for past 6 months

```
SELECT DATE_FORMAT(signup_date, '%Y-%m') AS ym, COUNT(*) AS signups
FROM customers
WHERE signup_date >= DATE('2025-04-16') - INTERVAL 6 MONTH
  AND signup_date <= DATE('2025-04-16')
GROUP BY ym
ORDER BY ym;
```

* cities with >20 customers

```
SELECT city, COUNT(*) AS customers_count
FROM customers
GROUP BY city
HAVING COUNT(*) > 20
ORDER BY customers_count DESC;
```

* date with highest signups

```
SELECT signup_date, COUNT(*) AS signups
FROM customers
GROUP BY signup_date
ORDER BY signups DESC, signup_date DESC
LIMIT 1;
```

* day with highest signups

```
SELECT signup_day, COUNT(*) AS signups
FROM customers
GROUP BY signup_day
ORDER BY signups DESC
LIMIT 1;
```

---

## 7) Where results are stored

After execution → all result outputs appear here:

```
outputs/part1.txt
outputs/part2.txt
outputs/part3.txt
```

---

## 8) Dashboard file and screenshot

The `data/` folder also includes a Tableau workbook and an accompanying screenshot to help reviewers who cannot open Tableau files:

- `data/TbDashboard.twb` — Tableau workbook (dashboard)
- `data/TbDashboard.png` — screenshot of the dashboard (for improved accessibility / quick preview)
