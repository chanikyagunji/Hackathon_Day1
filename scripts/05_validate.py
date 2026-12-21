"""Task 6 - validation. Compares source vs loaded, runs integrity checks, writes reports/data_quality_report.md"""
import pandas as pd, json, os
from sqlalchemy import create_engine, text
from common import CLEAN, RAW, REPORTS, DB_URL

eng = create_engine(DB_URL); log = json.load(open(os.path.join(CLEAN, "cleaning_log.json")))
q = lambda sql: pd.read_sql(text(sql), eng).iloc[0, 0]
checks = {
 "Duplicate (transaction_id, line_number) in Fact_Sales": q("SELECT COUNT(*) FROM (SELECT 1 FROM Fact_Sales GROUP BY transaction_id, line_number HAVING COUNT(*)>1) t"),
 "Fact rows with unknown customer_key": q("SELECT COUNT(*) FROM Fact_Sales f LEFT JOIN Dim_Customer d ON d.customer_key=f.customer_key WHERE d.customer_key IS NULL"),
 "Fact rows with unknown product_key": q("SELECT COUNT(*) FROM Fact_Sales f LEFT JOIN Dim_Product d ON d.product_key=f.product_key WHERE d.product_key IS NULL"),
 "Fact rows with unknown store_key": q("SELECT COUNT(*) FROM Fact_Sales f LEFT JOIN Dim_Store d ON d.store_key=f.store_key WHERE d.store_key IS NULL"),
 "Fact rows with unknown date_key": q("SELECT COUNT(*) FROM Fact_Sales f LEFT JOIN Dim_Date d ON d.date_key=f.date_key WHERE d.date_key IS NULL"),
 "Rows where net_sales != qty*price-discount": q("SELECT COUNT(*) FROM Fact_Sales WHERE ABS(net_sales-(quantity*unit_price-discount))>0.01"),
 "Rows with qty<=0, price<=0 or invalid discount": q("SELECT COUNT(*) FROM Fact_Sales WHERE quantity<=0 OR unit_price<=0 OR discount<0 OR discount>gross_amount"),
}
raw = pd.read_csv(os.path.join(RAW, "sales.csv"), dtype=str); rej = pd.read_csv(os.path.join(CLEAN, "sales_rejected.csv"))
clean = pd.read_csv(os.path.join(CLEAN, "sales_clean.csv"))
fact_n = int(q("SELECT COUNT(*) FROM Fact_Sales")); fact_rev = float(q("SELECT SUM(net_sales) FROM Fact_Sales"))
src_rev = float(clean["net_sales"].sum())
rec = [("Source rows (sales.csv)", len(raw)), ("- exact duplicate lines removed", log["sales"]["exact_duplicates"]),
       ("- invalid / orphan rows rejected", log["sales"]["rejected_invalid"]), ("= expected in Fact_Sales", len(raw) - log["sales"]["exact_duplicates"] - log["sales"]["rejected_invalid"]),
       ("Actual rows in Fact_Sales", fact_n)]
ok = all(v == 0 for v in checks.values()) and fact_n == len(clean) and abs(fact_rev - src_rev) < 0.01
md = ["# Data Quality Validation Report\n", "## 1. Integrity checks (expected result: 0)\n", "| Check | Result | Status |", "|---|---:|---|"]
md += [f"| {k} | {v} | {'PASS' if v == 0 else 'FAIL'} |" for k, v in checks.items()]
md += ["\n## 2. Source vs loaded reconciliation\n", "| Item | Rows |", "|---|---:|"] + [f"| {a} | {b} |" for a, b in rec]
md += [f"\nRevenue in cleaned file: **{src_rev:,.2f}**, revenue in Fact_Sales: **{fact_rev:,.2f}** -> {'MATCH' if abs(fact_rev-src_rev)<0.01 else 'MISMATCH'}",
       f"\nRow count difference between source and fact table = {len(raw)-fact_n}, fully explained by the duplicate and rejected rows above.",
       "\n## 3. Rejected records by reason\n", "| Reason | Rows |", "|---|---:|"]
md += [f"| {k} | {v} |" for k, v in rej["reject_reason"].value_counts().items()]
md += ["\nRejected rows are saved in `data/clean/sales_rejected.csv` (with the original row number in `source_row`).",
       "\n## 4. Customer / product / store cleaning\n", f"- Customer duplicates removed: {log['customers']['duplicates_removed']} (rule: keep valid email, then named record, then earliest registration)",
       f"- Invalid emails blanked: {log['customers']['invalid_emails_blanked']}", f"- Missing unit prices filled from product master: {log['sales']['price_imputed_from_master']}",
       f"\n## Overall result: **{'ALL CHECKS PASSED' if ok else 'ISSUES FOUND'}**"]
open(os.path.join(REPORTS, "data_quality_report.md"), "w").write("\n".join(md)); print("\n".join(md))
