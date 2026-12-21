# Scenario answers - Member 2

Questions: Q3, Q4, Q5, Q6, Q14, Q21, Q23

### Q3 New product category
**Change required: none to the schema.** `category` is an attribute column of `Dim_Product`; a new category is simply a new value in new product rows. Reports grouped by `category` pick it up automatically. (If categories needed their own attributes, a `Dim_Category` snowflake table could be added.) Only the ETL standardisation list and any hard-coded dashboard colour mapping need a look.

### Q4 SCD Type 1 and Type 2 (customer changes city)
`Dim_Customer` already has `effective_date`, `end_date`, `is_current`.
**Type 1 - overwrite (no history):**
```sql
UPDATE Dim_Customer SET city = 'Pune', state = 'Maharashtra' WHERE customer_id = 'C0010' AND is_current = 1;
```
**Type 2 - keep history (new row):**
```sql
-- 1) close the current row
UPDATE Dim_Customer SET end_date = CURRENT_DATE - INTERVAL 1 DAY, is_current = 0
WHERE customer_id = 'C0010' AND is_current = 1;
-- 2) insert the new version (new surrogate key)
INSERT INTO Dim_Customer (customer_id, customer_name, email, city, state, registration_date, effective_date, end_date, is_current)
SELECT customer_id, customer_name, email, 'Pune', 'Maharashtra', registration_date, CURRENT_DATE, '9999-12-31', 1
FROM Dim_Customer WHERE customer_id = 'C0010' ORDER BY customer_key DESC LIMIT 1;
```
New sales are loaded with the new `customer_key`; old sales keep the old key, so history by city stays correct. Use Type 2 for city (analysis by region), Type 1 for corrections such as a spelling fix.

### Q5 Date dimension
One row per calendar day for the full years covered (so no gaps), key `date_key = yyyymmdd`. Columns: `full_date, day_of_month, day_name, week_of_year, month_num, month_name, yyyy_mm, quarter_num, year_num, is_weekend` (add fiscal period / holiday flag if required). Monthly/quarterly/yearly reports simply `GROUP BY yyyy_mm / year_num, quarter_num / year_num`. Built in `03_load_dwh.py` with `pd.date_range`.

### Q6 Incremental loading
Keep a watermark (`MAX(date_key)` or `last_loaded_at` in an ETL control table) or receive only the new daily file. Load the extract into a staging table and insert only rows not already present, using the natural key `(transaction_id, line_number)`; updated rows use `INSERT ... ON DUPLICATE KEY UPDATE`.
```sql
INSERT INTO Fact_Sales (...) SELECT ... FROM stg_Fact_Sales s
WHERE NOT EXISTS (SELECT 1 FROM Fact_Sales f WHERE f.transaction_id=s.transaction_id AND f.line_number=s.line_number);
```
`python scripts/03_load_dwh.py --incremental` does exactly this (tested: running it twice does not change the row count).

### Q14 Pipeline fails half way
Make the load **atomic**: wrap all inserts in a single transaction (`with engine.begin()`), so a failure rolls back everything. Load into staging first and validate, then publish into the fact with one `INSERT ... SELECT`. Add batch ids/audit table, retry logic, and re-run safely because the load is idempotent (Q21). Never write directly to the final table in autocommit mode.

### Q21 Duplicates after repeated incremental runs
**Cause:** the load appends the same file/rows each run (no key check, no unique constraint, watermark not advanced, re-processed late files).
**Make it idempotent:** (1) natural unique key `UNIQUE(transaction_id, line_number)` on the fact, (2) insert via staging with `NOT EXISTS` (or `INSERT ... ON DUPLICATE KEY UPDATE`), (3) store processed file names/batch ids and skip repeats, (4) wrap in a transaction. Result: running the job 10 times gives the same table as running it once - demonstrated in `03_load_dwh.py --incremental`.

### Q23 Foreign key violations on load
Find the orphans before inserting:
```sql
SELECT DISTINCT s.product_id FROM stg_sales s LEFT JOIN Dim_Product p ON p.product_id=s.product_id WHERE p.product_id IS NULL;
```
Resolve: add the missing dimension member (if it is real, late-arriving), map to an "Unknown" row, or reject and report. Never disable `FOREIGN_KEY_CHECKS` to push data through. This project validates keys in Python first (`reject_reason = ... not in ... master`) and the database FKs guarantee it.
