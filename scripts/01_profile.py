"""Task 1 - dataset exploration and profiling report."""
import pandas as pd, os
from common import RAW, REPORTS, EMAIL_RE

files = {"customers": "customers.csv", "products": "products.csv", "stores": "stores.csv", "sales": "sales.csv"}
dfs = {k: pd.read_csv(os.path.join(RAW, v), dtype=str, keep_default_na=True) for k, v in files.items()}
out = ["# Data Profiling Report (raw data)\n"]
for name, df in dfs.items():
    out.append(f"\n## {name}\n- Records: **{len(df)}**, Columns: **{df.shape[1]}**")
    out.append(f"- Fully duplicate rows: **{df.duplicated().sum()}**")
    key = df.columns[0]
    out.append(f"- Duplicate `{key}` values: **{df[key].duplicated().sum()}**\n")
    prof = pd.DataFrame({"missing": df.isna().sum(), "missing_%": (df.isna().mean() * 100).round(2),
                         "unique": df.nunique(), "inferred_dtype": [pd.api.types.infer_dtype(df[c].dropna()) for c in df]})
    out.append(prof.to_markdown())

s = dfs["sales"]
q = pd.to_numeric(s["quantity"], errors="coerce"); up = pd.to_numeric(s["unit_price"], errors="coerce"); d = pd.to_numeric(s["discount"], errors="coerce")
out.append("\n## Invalid values in sales\n")
out.append(pd.Series({
    "quantity not numeric (non-null)": int((q.isna() & s["quantity"].notna()).sum()),
    "quantity <= 0": int((q <= 0).sum()), "quantity missing": int(s["quantity"].isna().sum()),
    "unit_price <= 0": int((up <= 0).sum()), "unit_price missing": int(s["unit_price"].isna().sum()),
    "discount < 0": int((d < 0).sum()), "discount > quantity*unit_price": int((d > q * up).sum()),
    "discount missing": int(s["discount"].isna().sum()),
    "transaction_date not ISO yyyy-mm-dd": int((~s["transaction_date"].fillna("").str.match(r"^\d{4}-\d{2}-\d{2}$")).sum()),
}, name="rows").to_frame().to_markdown())
c = dfs["customers"]
out.append(f"\n## Customer emails\n- Invalid / missing emails: **{int((~c['Email'].fillna('').apply(lambda e: bool(EMAIL_RE.match(e)))).sum())}**")
out.append(f"- City spellings found: {sorted(c['City'].dropna().unique().tolist())}")
path = os.path.join(REPORTS, "data_profiling_report.md")
open(path, "w").write("\n".join(out)); print("\n".join(out)); print("\nSaved", path)
