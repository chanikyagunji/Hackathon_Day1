-- Task 5: SQL business analysis (MySQL 8). Each block starts with "-- Qn:" so 04_run_sql.py can execute it.
USE Retail_Sales_DWH;

-- Q48: Total sales revenue
SELECT ROUND(SUM(net_sales),2) AS total_revenue FROM Fact_Sales;

-- Q49: Total number of sales transactions
SELECT COUNT(DISTINCT transaction_id) AS total_transactions FROM Fact_Sales;

-- Q50: Top 10 best-selling products by quantity
SELECT p.product_id, p.product_name, p.category, SUM(f.quantity) AS units_sold
FROM Fact_Sales f JOIN Dim_Product p ON p.product_key = f.product_key
GROUP BY p.product_id, p.product_name, p.category
ORDER BY units_sold DESC, p.product_id LIMIT 10;

-- Q51: Top 5 customers by total purchase value
SELECT c.customer_id, c.customer_name, ROUND(SUM(f.net_sales),2) AS total_purchase
FROM Fact_Sales f JOIN Dim_Customer c ON c.customer_key = f.customer_key
GROUP BY c.customer_id, c.customer_name
ORDER BY total_purchase DESC LIMIT 5;

-- Q52: Monthly sales revenue
SELECT d.yyyy_mm, ROUND(SUM(f.net_sales),2) AS monthly_revenue
FROM Fact_Sales f JOIN Dim_Date d ON d.date_key = f.date_key
GROUP BY d.yyyy_mm ORDER BY d.yyyy_mm;

-- Q53: Store with the highest revenue
SELECT s.store_id, s.store_name, ROUND(SUM(f.net_sales),2) AS revenue
FROM Fact_Sales f JOIN Dim_Store s ON s.store_key = f.store_key
GROUP BY s.store_id, s.store_name ORDER BY revenue DESC LIMIT 1;

-- Q54: Category-wise sales revenue
SELECT p.category, ROUND(SUM(f.net_sales),2) AS revenue
FROM Fact_Sales f JOIN Dim_Product p ON p.product_key = f.product_key
GROUP BY p.category ORDER BY revenue DESC;

-- Q55: Average transaction value (a transaction may have several lines)
SELECT ROUND(AVG(txn_total),2) AS avg_transaction_value
FROM (SELECT transaction_id, SUM(net_sales) AS txn_total FROM Fact_Sales GROUP BY transaction_id) t;

-- Q56: Customers who have not made any purchases
SELECT c.customer_id, c.customer_name, c.city
FROM Dim_Customer c
WHERE NOT EXISTS (SELECT 1 FROM Fact_Sales f WHERE f.customer_key = c.customer_key)
ORDER BY c.customer_id;

-- Q57: Products that have never been sold
SELECT p.product_id, p.product_name, p.category
FROM Dim_Product p
WHERE NOT EXISTS (SELECT 1 FROM Fact_Sales f WHERE f.product_key = p.product_key)
ORDER BY p.product_id;

-- Q58: Total discount given by each store
SELECT s.store_id, s.store_name, ROUND(SUM(f.discount),2) AS total_discount
FROM Dim_Store s LEFT JOIN Fact_Sales f ON f.store_key = s.store_key
GROUP BY s.store_id, s.store_name ORDER BY total_discount DESC;

-- Q59: Highest-revenue month
SELECT d.yyyy_mm, ROUND(SUM(f.net_sales),2) AS revenue
FROM Fact_Sales f JOIN Dim_Date d ON d.date_key = f.date_key
GROUP BY d.yyyy_mm ORDER BY revenue DESC LIMIT 1;

-- Q60: % contribution of each category to total revenue
SELECT p.category, ROUND(SUM(f.net_sales),2) AS revenue,
       ROUND(100.0 * SUM(f.net_sales) / (SELECT SUM(net_sales) FROM Fact_Sales), 2) AS pct_of_total
FROM Fact_Sales f JOIN Dim_Product p ON p.product_key = f.product_key
GROUP BY p.category ORDER BY revenue DESC;

-- Q61: Rank stores by revenue using a window function
-- DENSE_RANK gives tied stores the same rank without leaving gaps (see Q8 in the answers doc)
SELECT s.store_name, ROUND(SUM(f.net_sales),2) AS revenue,
       RANK()       OVER (ORDER BY SUM(f.net_sales) DESC) AS rnk,
       DENSE_RANK() OVER (ORDER BY SUM(f.net_sales) DESC) AS dense_rnk
FROM Fact_Sales f JOIN Dim_Store s ON s.store_key = f.store_key
GROUP BY s.store_name ORDER BY revenue DESC;

-- Q62: Customers whose total purchase value is above the average customer purchase value
SELECT c.customer_id, c.customer_name, ROUND(SUM(f.net_sales),2) AS total_purchase
FROM Fact_Sales f JOIN Dim_Customer c ON c.customer_key = f.customer_key
GROUP BY c.customer_id, c.customer_name
HAVING SUM(f.net_sales) > (SELECT AVG(t.total) FROM (SELECT SUM(net_sales) AS total FROM Fact_Sales GROUP BY customer_key) t)
ORDER BY total_purchase DESC;

-- EXTRA (Dashboard): revenue by customer city
SELECT c.city, ROUND(SUM(f.net_sales),2) AS revenue
FROM Fact_Sales f JOIN Dim_Customer c ON c.customer_key = f.customer_key
GROUP BY c.city ORDER BY revenue DESC;

-- EXTRA (Q9): customers whose monthly purchases dropped vs the previous month
WITH m AS (
  SELECT c.customer_id, d.yyyy_mm, SUM(f.net_sales) AS month_sales
  FROM Fact_Sales f JOIN Dim_Customer c ON c.customer_key = f.customer_key JOIN Dim_Date d ON d.date_key = f.date_key
  GROUP BY c.customer_id, d.yyyy_mm),
w AS (SELECT customer_id, yyyy_mm, month_sales,
             LAG(month_sales) OVER (PARTITION BY customer_id ORDER BY yyyy_mm) AS prev_sales,
             LAG(yyyy_mm)  OVER (PARTITION BY customer_id ORDER BY yyyy_mm) AS prev_month FROM m)
SELECT customer_id, prev_month, ROUND(prev_sales,2) AS prev_sales, yyyy_mm, ROUND(month_sales,2) AS month_sales
FROM w WHERE prev_sales IS NOT NULL AND month_sales < prev_sales
ORDER BY (prev_sales - month_sales) DESC LIMIT 20;
