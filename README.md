# Hackathon Day 1 - Retail Sales Data Warehouse (SQL and Validation)

Team project (4 members): raw CSVs -> cleaning -> star schema in MySQL -> SQL analysis -> validation -> dashboard.
This repository is **Member 3's portfolio copy** (Tasks 5 and 6: SQL analysis and data-quality validation).
Team repository: [PavanReddy00110/Retail](https://github.com/PavanReddy00110/Retail)

## Team
| Member | GitHub | Work |
|---|---|---|
| 1 | Palani007-BTECHN | Data cleaning |
| 2 | PavanReddy00110 | Warehouse design and load |
| **3** | **chanikyagunji** | **SQL analysis and validation** |
| 4 | balaramk1604 | Dashboard and docs |

## My contribution
| Task | Files |
|---|---|
| Task 5 - 15 business queries (Q48-Q62) + 2 extras | `sql/02_business_analysis.sql`, `scripts/04_run_sql.py`, `reports/query_results/`, `reports/sql_results.xlsx` |
| Task 6 - 7 integrity checks + V6, V7 tie-outs | `sql/03_validation_queries.sql`, `scripts/05_validate.py`, `reports/data_quality_report.md` |
| Scenario answers (Q8, 9, 11, 15, 18, 20) | `docs/answers/Member3_SQL_Validation.md` |

## Key results (sample data)
- Total revenue: **103,905,959.15** across **4,705** transactions; average transaction value **22,084.16**
- Top store: **Hyderabad Hub** (22.24M); best month: **2024-08** (5.90M)
- Electronics drives **69.07%** of revenue; Groceries only 0.57%

## Validation summary
- 5,060 source rows = 59 duplicates + 295 rejected + **4,706 loaded**
- All integrity checks PASS: no duplicate lines, no orphan keys, net sales = quantity x price - discount, no invalid measures
- Revenue in the cleaned file equals revenue in `Fact_Sales` (MATCH)

## Run it
```bash
pip install -r requirements.txt
cd scripts
# MySQL 8 running; set MYSQL_PASSWORD first
python 03_load_dwh.py && python 04_run_sql.py && python 05_validate.py
```
Without MySQL, set `DB_URL=sqlite:///test.db` for a test run.

See `docs/star_schema_diagram.png` and `docs/architecture_diagram.png` for the design.
