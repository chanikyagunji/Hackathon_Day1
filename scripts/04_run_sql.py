"""Run every query in sql/02_business_analysis.sql, print results, save to reports/sql_results.xlsx and one csv each."""
import pandas as pd, re, os
from sqlalchemy import create_engine, text
from common import SQLDIR, REPORTS, DB_URL

eng = create_engine(DB_URL)
raw = open(os.path.join(SQLDIR, "02_business_analysis.sql")).read()
blocks = re.split(r"\n(?=-- (?:Q\d+|EXTRA))", raw)
os.makedirs(os.path.join(REPORTS, "query_results"), exist_ok=True)
sheets = {}
for b in blocks:
    m = re.match(r"-- (Q\d+|EXTRA[^:]*): (.*)", b.strip())
    if not m: continue
    sql = "\n".join(l for l in b.splitlines() if not l.startswith("--") and not l.strip().upper().startswith("USE ")).strip().rstrip(";")
    with eng.connect() as c: df = pd.read_sql(text(sql), c)
    tag = re.sub(r"\W+", "_", m.group(1)).strip("_")
    print(f"\n=== {m.group(1)}: {m.group(2)}\n{df.head(12).to_string(index=False)}")
    df.to_csv(os.path.join(REPORTS, "query_results", f"{tag}.csv"), index=False)
    sheets[tag[:31]] = df
with pd.ExcelWriter(os.path.join(REPORTS, "sql_results.xlsx")) as xw:
    for k, v in sheets.items(): v.to_excel(xw, sheet_name=k, index=False)
