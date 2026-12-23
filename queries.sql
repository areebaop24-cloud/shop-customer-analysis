-- name: totals
-- Overall size of the business.
SELECT ROUND(SUM(revenue)) AS revenue,
       COUNT(DISTINCT invoice) AS orders,
       COUNT(DISTINCT customer) AS customers,
       ROUND(SUM(CASE WHEN customer IS NULL THEN revenue END)) AS revenue_no_customer_id
FROM sales;

-- name: monthly
-- Revenue and orders per month.
SELECT STRFTIME('%Y-%m', date) AS month,
       ROUND(SUM(revenue)) AS revenue,
       COUNT(DISTINCT invoice) AS orders
FROM sales
GROUP BY month
ORDER BY month;

-- name: customers
-- One row per customer. Recency is counted from 10 December 2011,
-- the day after the last sale in the file.
SELECT customer,
       COUNT(DISTINCT invoice) AS orders,
       ROUND(SUM(revenue), 2) AS revenue,
       MIN(DATE(date)) AS first_order,
       MAX(DATE(date)) AS last_order,
       CAST(JULIANDAY('2011-12-10') - JULIANDAY(MAX(DATE(date))) AS INTEGER) AS days_since_last
FROM sales
WHERE customer IS NOT NULL
GROUP BY customer;

-- name: concentration
-- What share of revenue comes from each 10% of customers, biggest first?
WITH totals AS (
    SELECT customer, SUM(revenue) AS revenue
    FROM sales WHERE customer IS NOT NULL
    GROUP BY customer
),
ranked AS (
    SELECT revenue, NTILE(10) OVER (ORDER BY revenue DESC) AS tenth
    FROM totals
)
SELECT tenth,
       COUNT(*) AS customers,
       ROUND(SUM(revenue)) AS revenue,
       ROUND(100.0 * SUM(revenue) / (SELECT SUM(revenue) FROM totals), 1) AS percent
FROM ranked
GROUP BY tenth
ORDER BY tenth;

-- name: segments
-- Two plain rules: did they buy in the last 90 days, and how many orders in total?
WITH c AS (
    SELECT customer,
           COUNT(DISTINCT invoice) AS orders,
           SUM(revenue) AS revenue,
           JULIANDAY('2011-12-10') - JULIANDAY(MAX(DATE(date))) AS quiet_days
    FROM sales WHERE customer IS NOT NULL
    GROUP BY customer
)
SELECT CASE
         WHEN quiet_days <= 90 AND orders >= 4 THEN 'Active regulars'
         WHEN quiet_days <= 90 AND orders >= 2 THEN 'Growing'
         WHEN quiet_days <= 90 THEN 'New'
         WHEN orders >= 4 THEN 'Slipping regulars'
         ELSE 'Gone quiet'
       END AS segment,
       COUNT(*) AS customers,
       ROUND(SUM(revenue)) AS revenue,
       ROUND(AVG(revenue)) AS average_revenue,
       ROUND(AVG(orders), 1) AS average_orders
FROM c
GROUP BY segment
ORDER BY revenue DESC;

-- name: second_order
-- Days between the first and second order, for customers first seen in January to June 2011.
-- December 2010 is left out: many of those people were already customers before the file starts.
WITH days AS (
    SELECT DISTINCT customer, DATE(date) AS day
    FROM sales WHERE customer IS NOT NULL
),
numbered AS (
    SELECT customer, day,
           ROW_NUMBER() OVER (PARTITION BY customer ORDER BY day) AS n,
           LEAD(day) OVER (PARTITION BY customer ORDER BY day) AS next_day
    FROM days
)
SELECT customer, day AS first_day,
       CAST(JULIANDAY(next_day) - JULIANDAY(day) AS INTEGER) AS days_to_second
FROM numbered
WHERE n = 1 AND day BETWEEN '2011-01-01' AND '2011-06-30';

-- name: countries
SELECT country, ROUND(SUM(revenue)) AS revenue, COUNT(DISTINCT invoice) AS orders,
       ROUND(100.0 * SUM(revenue) / (SELECT SUM(revenue) FROM sales), 1) AS percent
FROM sales GROUP BY country ORDER BY revenue DESC LIMIT 6;
