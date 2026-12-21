# Scenario answers - Member 1

Questions: Q1, Q2, Q12, Q13, Q22, Q24

### Q1 Duplicate customer records
**Problem/cause:** one `customer_id` appears several times with different emails (re-registrations, typos, merged systems).
**Solution:** choose a *survivor* with a deterministic business rule and keep the losers for audit: (1) valid email, (2) has a name, (3) earliest `registration_date` (a customer registers once).
```python
cust["_score"] = cust["email_valid"].astype(int)*2 + cust["customer_name"].notna().astype(int)
cust = cust.sort_values(["customer_id","_score","registration_date"], ascending=[True,False,True])
removed  = cust[cust.duplicated("customer_id", keep="first")]      # saved to customers_duplicates_removed.csv
cust     = cust.drop_duplicates("customer_id", keep="first")
```
Nothing is lost: removed rows (with the alternate emails) are written to `customers_duplicates_removed.csv`; if the alternate email matters, add an `alternate_email` column. (`scripts/02_clean.py`)

### Q2 Sales row with a product_id missing from the product master
**Cause:** late-arriving dimension or bad source data. **Solution:** never load it into `Fact_Sales` (FK would fail). Reject it to `sales_rejected.csv` with reason `product_id not in product master`, report it, and reload after the product is added (or load it against an "Unknown Product" dimension row if the business wants revenue kept).
```python
bad = ~sales["product_id"].isin(prod["product_id"])
rejects = sales[bad].assign(reject_reason="product_id not in product master")
```

### Q12 Negative quantities, zero prices, invalid discounts
Detect with rules, split into valid and rejected, log the reason, never silently fix amounts.
```python
reasons = (quantity<=0) | (unit_price<=0) | (discount<0) | (discount>quantity*unit_price)
rejected = sales[reasons]; valid = sales[~reasons]
```
Missing (not wrong) values follow documented rules: missing price -> from the product master, missing discount -> 0. Negative quantities may really be returns - confirm with the business; if yes, load them to a separate `Fact_Returns`. Database `CHECK (quantity > 0)` and `CHECK (discount >= 0)` are the last line of defence.

### Q13 Python error from unexpected data types
Read as text first (`dtype=str`) so the load never fails, then convert column by column and list what failed.
```python
s = pd.read_csv("sales.csv", dtype=str)
for col in ["quantity","unit_price","discount"]:
    conv = pd.to_numeric(s[col], errors="coerce")
    print(col, s.loc[conv.isna() & s[col].notna(), col].unique()[:10])   # the offending values
```
`df.dtypes`, `df.info()` and the traceback column name locate the problem; then clean (e.g. `"two"`), or reject. This repo's `01_profile.py` counts them.

### Q22 10,000 customers in, 8,500 in the dimension
Reconcile every row: `10000 = duplicates removed + rejected + loaded`. Anti-join source and dimension by `customer_id` to list the missing ones, then look at the log files: `customers_duplicates_removed.csv` (legitimate dedupe), rejected rows, rows dropped by `dropna`/filters/inner joins, failed dtype conversions, or rows blocked by the loader. If 1,500 are *legitimate duplicates* it is fine; unexplained ones are bugs. Keep a row-count audit at each ETL step (`cleaning_log.json`).

### Q24 Mixed date formats
Parse with an explicit list of formats, never guess ambiguous ones blindly: ISO `YYYY-MM-DD`, dashes = `DD-MM-YYYY`, slashes = `MM/DD/YYYY` (agree this convention with the data owner, since `03/04/2024` is ambiguous). Invalid dates become `NaT` and are rejected with a reason.
```python
def parse_date(v):
    for fmt in ("%Y-%m-%d","%d-%m-%Y","%m/%d/%Y"):
        try: return pd.to_datetime(v, format=fmt)
        except (ValueError, TypeError): pass
    return pd.NaT
```
