# Retail Sales Data Warehouse - Model Hackathon Day 01

Python + MySQL + SQL + Excel/Power BI. Pipeline: raw CSVs -> profile -> clean -> star schema in MySQL -> SQL analysis -> validation -> dashboard.

## Run it on your computer
1. Install Python 3.10+ and MySQL 8 (start the server). `pip install -r requirements.txt`
2. Put the company's 4 CSVs in `data/raw/` named `customers.csv, products.csv, stores.csv, sales.csv` (same columns as the PDF).
   No CSVs yet? The sample messy data is already in `data/raw/` (created by `scripts/00_generate_data.py`).
3. Windows: edit your MySQL password in `run_all.bat`, then run it.  Mac/Linux: `MYSQL_PASSWORD=yourpass ./run_all.sh`
   Or run the scripts one by one from the `scripts/` folder (set `MYSQL_USER`, `MYSQL_PASSWORD` environment variables first).
   No MySQL? Try the logic with SQLite: `DB_URL=sqlite:///test.db python 03_load_dwh.py` (test mode only).

| Script | Task | Output |
|---|---|---|
| 01_profile.py | 1 Exploration | reports/data_profiling_report.md |
| 02_clean.py | 2 Cleaning | data/clean/*.csv, sales_rejected.csv, cleaning_log.json |
| sql/01_create_schema.sql + 03_load_dwh.py | 3, 4 Design + load | database Retail_Sales_DWH |
| 04_run_sql.py (sql/02_business_analysis.sql) | 5 SQL analysis | reports/sql_results.xlsx, reports/query_results/*.csv |
| 05_validate.py (sql/03_validation_queries.sql) | 6 Validation | reports/data_quality_report.md |
| 06_dashboard.py | 7 Dashboard | reports/Retail_Sales_Dashboard.xlsx (+ docs/PowerBI_Guide.md) |
| 07_diagrams.py | 3 Diagrams | docs/architecture_diagram.png, docs/star_schema_diagram.png |

Section 5 answers (Q1-Q25): `docs/answers/` (one file per member).

## Key design decisions (be ready to explain these in the demo)
- **Grain of Fact_Sales:** one row per product line within a transaction; unique key (transaction_id, line_number).
- **Duplicate customers:** keep valid email, then named record, then earliest registration; removed rows saved.
- **Missing values:** price -> product master; discount -> 0; customer/name/city -> "Unknown"; missing customer_id, quantity, date -> reject.
- **Rejected:** quantity <= 0, price <= 0, discount negative or > gross, bad dates, IDs not in the masters, exact duplicates. Every reject keeps its reason and source row number.
- **Dates:** ISO, DD-MM-YYYY (dashes), MM/DD/YYYY (slashes). Confirm this convention with your faculty if the real data differs.
- **Load is one transaction and idempotent** (staging + NOT EXISTS + UNIQUE key).
- Net Sales = (Quantity x Unit Price) - Discount.

## Results on the included sample data
5,060 raw sales rows = 59 duplicates + 295 rejected + 4,706 loaded. All validation checks pass; revenue in Fact_Sales equals the cleaned file.

## Notes
- The sample data is synthetic; your real data will give different numbers and may need extra cleaning rules (check `reports/data_profiling_report.md` first).
- Take your execution screenshots (scripts running, MySQL Workbench tables, dashboard) yourselves for the submission.
