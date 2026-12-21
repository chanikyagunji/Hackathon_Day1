<div align="center">

# Retail Sales Data Warehouse
### SQL Business Analysis and Data-Quality Validation (Tasks 5 and 6)

![SQL](https://img.shields.io/badge/SQL-MySQL%208-4479A1?logo=mysql&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-SQLAlchemy-150458?logo=pandas&logoColor=white)
![Validation](https://img.shields.io/badge/validation-all%20checks%20passing-2ea44f)
![Event](https://img.shields.io/badge/Model%20Hackathon-Day%201-orange)

*Member 3 deliverables of a four-person team project.*

</div>

---

## 1. Overview
The team built an end-to-end pipeline for a retail company:

```
raw CSVs -> profile -> clean -> star schema (MySQL) -> SQL analysis -> validation -> dashboard
 Member 1   Member 1   Member 1     Member 2             Member 3        Member 3    Member 4
```

My part (**Member 3**) answers the business questions with SQL and proves the warehouse can be trusted with automated validation.

| Task | What I delivered |
|---|---|
| **Task 5 - SQL analysis** | 15 business queries (Q48-Q62) and 2 extra queries, run by script and exported to CSV and Excel |
| **Task 6 - Validation** | 7 integrity checks, 2 revenue/calendar tie-outs, source-vs-warehouse reconciliation and a generated quality report |
| **Scenario answers** | Q8, Q9, Q11, Q15, Q18, Q20 |

## 2. Data model
Star schema with `Fact_Sales` (grain: one row per product line within a transaction) and four dimensions: `Dim_Customer`, `Dim_Product`, `Dim_Store`, `Dim_Date`.
Net sales = (quantity x unit price) - discount.

![Star schema](docs/star_schema_diagram.png)

## 3. Task 5 - Business analysis
All queries are in [`sql/02_business_analysis.sql`](sql/02_business_analysis.sql). [`scripts/04_run_sql.py`](scripts/04_run_sql.py) executes them and writes one CSV per query to [`reports/query_results/`](reports/query_results) and a combined workbook [`reports/sql_results.xlsx`](reports/sql_results.xlsx).

| # | Business question | SQL technique |
|---|---|---|
| Q48 | Total sales revenue | `SUM` |
| Q49 | Number of transactions | `COUNT(DISTINCT)` |
| Q50 | Top 10 products by quantity | `GROUP BY`, `ORDER BY`, `LIMIT` |
| Q51 | Top 5 customers by purchase value | join, aggregate |
| Q52 | Monthly revenue | join to `Dim_Date` |
| Q53 | Highest-revenue store | aggregate, `LIMIT 1` |
| Q54 | Revenue by category | join to `Dim_Product` |
| Q55 | Average transaction value | subquery (pre-aggregated per transaction) |
| Q56 | Customers with no purchases | `NOT EXISTS` |
| Q57 | Products never sold | `NOT EXISTS` |
| Q58 | Discount given per store | `LEFT JOIN` |
| Q59 | Highest-revenue month | aggregate, `LIMIT 1` |
| Q60 | Category share of revenue (%) | scalar subquery |
| Q61 | Store ranking | window functions `RANK`, `DENSE_RANK` |
| Q62 | Customers above average spend | `HAVING` with nested aggregate |
| Extra | Revenue by customer city; customers whose monthly spend dropped | aggregate; CTE with `LAG` |

### Headline results (sample data)
| Metric | Value |
|---|---:|
| Total revenue | **103,905,959.15** |
| Transactions | **4,705** |
| Average transaction value | **22,084.16** |
| Top store | **Hyderabad Hub** (22,240,638.03) |
| Best month | **2024-08** (5,904,575.07) |
| Top customer | Rohit Sharma (1,218,434.49) |
| Customers with no purchases | 20 |
| Products never sold | 0 |
| Customers above average spend | 83 |

**Revenue by category**

| Category | Revenue | Share |
|---|---:|---:|
| Electronics | 71,770,411.76 | 69.07% |
| Home & Kitchen | 11,522,302.85 | 11.09% |
| Sports | 9,563,715.77 | 9.20% |
| Clothing | 6,544,605.35 | 6.30% |
| Uncategorized | 3,914,978.85 | 3.77% |
| Groceries | 589,944.57 | 0.57% |

**Insight:** revenue is heavily concentrated in Electronics (about 7 of every 10 currency units), while Groceries contributes under 1%. 20 registered customers never bought anything, which is a ready-made target list for a re-engagement campaign.

## 4. Task 6 - Data-quality validation
Checks live in [`sql/03_validation_queries.sql`](sql/03_validation_queries.sql) and [`scripts/05_validate.py`](scripts/05_validate.py), which writes [`reports/data_quality_report.md`](reports/data_quality_report.md).

| ID | Check | Expected | Result |
|---|---|---:|---|
| V1 | Duplicate (transaction_id, line_number) | 0 | PASS |
| V2 | Orphan customer / product / store / date keys | 0 | PASS |
| V3 | net_sales = quantity x price - discount | 0 | PASS |
| V4 | Invalid quantity, price or discount | 0 | PASS |
| V5 | Row counts per table | info | 200 / 40 / 5 / 731 / 4,706 |
| V6 | Category revenue sums to total revenue | 0 | PASS |
| V7 | Every fact date exists in `Dim_Date` | 0 | PASS |

**Source-to-warehouse reconciliation**

```
5,060 source rows = 59 exact duplicates + 295 rejected + 4,706 loaded
Revenue in cleaned file 103,905,959.15  ==  Revenue in Fact_Sales 103,905,959.15  (MATCH)
```
Every rejected row keeps its reason and original row number in `data/clean/sales_rejected.csv`.

## 5. Repository layout
```
sql/        01_create_schema.sql  02_business_analysis.sql  03_validation_queries.sql
scripts/    00-03 generate, profile, clean, load  |  04_run_sql.py  05_validate.py  |  06_dashboard.py  07_diagrams.py
data/       raw/  clean/
reports/    query_results/  sql_results.xlsx  data_quality_report.md  data_profiling_report.md  Retail_Sales_Dashboard.xlsx
docs/       architecture_diagram.png  star_schema_diagram.png  answers/  PowerBI_Guide.md
```

## 6. How to run
```bash
pip install -r requirements.txt
export MYSQL_PASSWORD=your_password        # Windows PowerShell: $env:MYSQL_PASSWORD="your_password"
cd scripts
python 03_load_dwh.py      # build schema and load the warehouse
python 04_run_sql.py       # Task 5: run queries, export results
python 05_validate.py      # Task 6: validation report
```
No MySQL? Set `DB_URL=sqlite:///test.db` for a test run (test mode only).

## 7. Team
| Member | GitHub | Responsibility |
|---|---|---|
| 1 | [Palani007-BTECHN](https://github.com/Palani007-BTECHN) | Data cleaning |
| 2 | [PavanReddy00110](https://github.com/PavanReddy00110) | Warehouse design and load |
| **3** | [**chanikyagunji**](https://github.com/chanikyagunji) | **SQL analysis and validation** |
| 4 | [balaramk1604](https://github.com/balaramk1604) | Dashboard and documentation |

Team repository: [PavanReddy00110/Retail](https://github.com/PavanReddy00110/Retail)

> The data is synthetic sample data; figures will differ on the company's real dataset.
