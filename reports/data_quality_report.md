# Data Quality Validation Report

## 1. Integrity checks (expected result: 0)

| Check | Result | Status |
|---|---:|---|
| Duplicate (transaction_id, line_number) in Fact_Sales | 0 | PASS |
| Fact rows with unknown customer_key | 0 | PASS |
| Fact rows with unknown product_key | 0 | PASS |
| Fact rows with unknown store_key | 0 | PASS |
| Fact rows with unknown date_key | 0 | PASS |
| Rows where net_sales != qty*price-discount | 0 | PASS |
| Rows with qty<=0, price<=0 or invalid discount | 0 | PASS |

## 2. Source vs loaded reconciliation

| Item | Rows |
|---|---:|
| Source rows (sales.csv) | 5060 |
| - exact duplicate lines removed | 59 |
| - invalid / orphan rows rejected | 295 |
| = expected in Fact_Sales | 4706 |
| Actual rows in Fact_Sales | 4706 |

Revenue in cleaned file: **103,905,959.15**, revenue in Fact_Sales: **103,905,959.15** -> MATCH

Row count difference between source and fact table = 354, fully explained by the duplicate and rejected rows above.

## 3. Rejected records by reason

| Reason | Rows |
|---|---:|
| invalid quantity (missing, non-numeric or <= 0) | 110 |
| exact duplicate line | 59 |
| invalid discount (negative or above gross amount) | 50 |
| invalid unit_price (missing or <= 0) | 50 |
| missing customer_id | 20 |
| product_id not in product master | 20 |
| customer_id not in customer master | 20 |
| store_id not in store master | 15 |
| invalid or missing transaction_date | 10 |

Rejected rows are saved in `data/clean/sales_rejected.csv` (with the original row number in `source_row`).

## 4. Customer / product / store cleaning

- Customer duplicates removed: 15 (rule: keep valid email, then named record, then earliest registration)
- Invalid emails blanked: 9
- Missing unit prices filled from product master: 40

## Overall result: **ALL CHECKS PASSED**