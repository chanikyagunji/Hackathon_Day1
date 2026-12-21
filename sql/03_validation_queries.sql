-- Task 6: data quality validation (MySQL 8)
USE Retail_Sales_DWH;

-- V1: duplicate transaction lines (expect 0 rows)
SELECT transaction_id, line_number, COUNT(*) c FROM Fact_Sales GROUP BY transaction_id, line_number HAVING COUNT(*) > 1;

-- V2: fact rows whose customer / product / store / date key has no dimension row (expect 0 each)
SELECT COUNT(*) AS orphan_customers FROM Fact_Sales f LEFT JOIN Dim_Customer c ON c.customer_key = f.customer_key WHERE c.customer_key IS NULL;
SELECT COUNT(*) AS orphan_products  FROM Fact_Sales f LEFT JOIN Dim_Product  p ON p.product_key  = f.product_key  WHERE p.product_key  IS NULL;
SELECT COUNT(*) AS orphan_stores    FROM Fact_Sales f LEFT JOIN Dim_Store    s ON s.store_key    = f.store_key    WHERE s.store_key    IS NULL;
SELECT COUNT(*) AS orphan_dates     FROM Fact_Sales f LEFT JOIN Dim_Date     d ON d.date_key     = f.date_key     WHERE d.date_key     IS NULL;

-- V3: net_sales must equal quantity * unit_price - discount (expect 0)
SELECT COUNT(*) AS wrong_net_sales FROM Fact_Sales WHERE ABS(net_sales - (quantity * unit_price - discount)) > 0.01;

-- V4: invalid measures (expect 0)
SELECT COUNT(*) AS invalid_rows FROM Fact_Sales WHERE quantity <= 0 OR unit_price <= 0 OR discount < 0 OR discount > gross_amount;

-- V5: row counts per table
SELECT 'Dim_Customer' t, COUNT(*) n FROM Dim_Customer UNION ALL SELECT 'Dim_Product', COUNT(*) FROM Dim_Product
UNION ALL SELECT 'Dim_Store', COUNT(*) FROM Dim_Store UNION ALL SELECT 'Dim_Date', COUNT(*) FROM Dim_Date UNION ALL SELECT 'Fact_Sales', COUNT(*) FROM Fact_Sales;
