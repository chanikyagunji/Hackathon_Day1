# Scenario answers - Member 3

Questions: Q8, Q9, Q11, Q15, Q18, Q20

### Q8 Ranking stores with equal revenue
Use **`DENSE_RANK()`** when ties should share a rank with no gaps (1,1,2) - best for "top N tiers". `RANK()` also ties but skips (1,1,3); `ROW_NUMBER()` would arbitrarily separate equal stores, which is unfair.
```sql
SELECT s.store_name, SUM(f.net_sales) revenue, DENSE_RANK() OVER (ORDER BY SUM(f.net_sales) DESC) AS store_rank
FROM Fact_Sales f JOIN Dim_Store s ON s.store_key = f.store_key GROUP BY s.store_name;
```

### Q9 Customers who bought less than the previous month
Aggregate per customer-month, then compare with `LAG()`.
```sql
WITH m AS (SELECT c.customer_id, d.yyyy_mm, SUM(f.net_sales) s FROM Fact_Sales f
           JOIN Dim_Customer c USING (customer_key) JOIN Dim_Date d USING (date_key) GROUP BY c.customer_id, d.yyyy_mm),
w AS (SELECT *, LAG(s) OVER (PARTITION BY customer_id ORDER BY yyyy_mm) prev_s FROM m)
SELECT * FROM w WHERE prev_s IS NOT NULL AND s < prev_s;
```
(Query included in `02_business_analysis.sql`. Note LAG compares with the customer's previous *active* month; to compare only with the calendar previous month, join to a month list or filter on consecutive months. A customer with no purchase at all in the month needs a month spine joined with `COALESCE(s,0)`.)

### Q11 Join gives a higher total than expected
**Root cause:** a *fan-out* - joining to a table that has more than one matching row per key (e.g. a non-unique dimension, or `Dim_Customer` SCD2 with several rows per `customer_id`, or joining to another fact at a different grain), so fact rows repeat and `SUM` inflates.
**Detect:** compare `COUNT(*)` before and after the join; `SELECT key, COUNT(*) FROM dim GROUP BY key HAVING COUNT(*)>1`.
**Fix:** join on the surrogate key (unique), filter `is_current = 1` where needed, pre-aggregate the other table to the fact grain before joining, never `SUM` after a one-to-many join; keep `UNIQUE` constraints on business keys.

### Q15 Source and fact counts differ
Reconcile arithmetic: `source = duplicates removed + rejected + loaded`. Check each bucket: `sales_rejected.csv` counts by `reject_reason`, then anti-join source vs fact by key to list missing keys.
```sql
SELECT s.transaction_id FROM stg_source s LEFT JOIN Fact_Sales f ON f.transaction_id=s.transaction_id WHERE f.transaction_id IS NULL;
```
`05_validate.py` prints this reconciliation (5060 = 59 + 295 + 4706).

### Q18 Slow reports on millions of rows
Run `EXPLAIN` to find full scans; add indexes on FK/filter columns and composite indexes matching `WHERE + GROUP BY`; partition by date; select only needed columns, filter on `date_key` rather than functions on columns (non-sargable); pre-aggregate into summary tables or materialised views; use integer surrogate keys; reduce joins; archive old data; increase `innodb_buffer_pool_size`; cache/aggregate in the BI layer.

### Q20 Net sales differs from the expected value
Net = (quantity x unit_price) - discount. Debug: recompute a few rows by hand; check that the discount is a per-line **amount** (not a %), that rows are not multiplied twice, null handling (`NaN` turns the result into NaN - fill with 0), duplicates counted twice, rejected rows included/excluded, `float` rounding (use `DECIMAL`/`round(2)`), wrong price column (list price vs sale price), data types read as strings. Verify with an independent SQL check: `SELECT COUNT(*) FROM Fact_Sales WHERE ABS(net_sales-(quantity*unit_price-discount))>0.01` (validation V3 - expected 0).
