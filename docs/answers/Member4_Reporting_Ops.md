# Scenario answers - Member 4

Questions: Q7, Q10, Q16, Q17, Q19, Q25

### Q7 Historical price changes
Store the **price at time of sale** in the fact row (`Fact_Sales.unit_price`, plus `gross_amount` and `net_sales` computed at load time). `Dim_Product.list_price` is only the current catalogue price. Because the fact holds its own price, a later price change never recalculates old sales. For price history analysis make `Dim_Product` SCD Type 2 (or add a `Dim_Price_History` table).

### Q10 Scaling to 100 stores / millions of rows per month
- **Partition** `Fact_Sales` by month/year on `date_key` (RANGE partitioning) so queries prune data and old partitions can be archived.
- **Indexes** on FK columns and covering indexes for frequent reports; avoid indexes that are never used.
- **Pre-aggregated summary tables** (daily/monthly by store, product) refreshed by ETL; dashboards read those.
- **Incremental + bulk loading** (`LOAD DATA INFILE`, batches) instead of row inserts; staging layer.
- **Hardware/architecture:** read replica for reporting, or move to a columnar MPP warehouse (Snowflake, BigQuery, Redshift) and an orchestrator (Airflow) with monitoring and retries.
- Use `BIGINT` keys, archive cold data, and keep dimensions small.

### Q16 Python cannot connect to MySQL though the server runs
Checklist: wrong host/port (3306), wrong user/password (`Access denied`), user not allowed from that host (`'user'@'localhost'` vs `%`), `caching_sha2_password` needing the `cryptography` package, database name wrong/not created, firewall or `bind-address`, MySQL running in Docker/WSL on another port, missing driver (`pip install pymysql`), special characters in the password (URL-encode with `urllib.parse.quote_plus`), too many connections. Test with `mysql -u root -p -h 127.0.0.1 -P 3306`, `SHOW DATABASES;`, `SELECT USER();` then fix credentials/privileges (`GRANT ALL ON Retail_Sales_DWH.* TO ...`). Credentials in this project come from environment variables (`scripts/common.py`).

### Q17 Power BI revenue differs from SQL
Compare like with like: (1) same measure - `net_sales` vs gross, (2) filters/slicers or date filter in the report, (3) Import mode data is stale -> refresh, (4) duplicate relationships or many-to-many / inactive relationships, (5) time zone or date-vs-datetime grouping, (6) different table (raw vs clean), (7) rounding, (8) report using an SQL view with a different filter. Reconcile: put `SUM(net_sales)` card next to the SQL result by month, find the first month that differs, drill to the transaction level and anti-join.

### Q19 Data accidentally deleted
**Recover:** restore the latest backup (`mysqldump`/snapshot), replay binary logs to the point before the delete (point-in-time recovery), or simply re-run the ETL from the retained raw files - possible because the pipeline is idempotent and raw/clean files are kept.
**Prevent:** scheduled backups + binlogs, least-privilege accounts (ETL user has no `DELETE/DROP` on production), soft-delete/audit columns, run destructive scripts in transactions after a `SELECT` preview, separate dev and prod, keep immutable raw files.

### Q25 End-to-end validation before presenting
1. **Freeze scope:** raw file counts and checksum of revenue per layer (raw -> clean -> fact -> dashboard).
2. **Reconcile counts:** source = duplicates + rejected + loaded (`05_validate.py`); investigate any gap with key anti-joins.
3. **Explain rejections:** group `sales_rejected.csv` by reason; fix fixable causes upstream (e.g. add missing products) and reload; rejected rows must never sit inside the fact table.
4. **Recalculate amounts** independently and compare with `Fact_Sales` (V3).
5. **Integrity checks:** duplicate keys, orphans, nulls (V1, V2, V4).
6. **Dashboard vs SQL:** compare totals by month/store/category; fix model relationships, filters and refresh.
7. **Re-run the whole pipeline from scratch** on a clean database to prove it is repeatable, then publish the validation report with the dashboard.
