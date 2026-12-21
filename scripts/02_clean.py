"""Task 2 - cleaning and transformation. Writes cleaned CSVs, a rejects file and a cleaning log."""
import pandas as pd, numpy as np, os, json
from common import RAW, CLEAN, EMAIL_RE, CITY_MAP, STATE_MAP, CITY_TO_STATE

log = {}
rd = lambda f: pd.read_csv(os.path.join(RAW, f), dtype=str)
cust, prod, store, sales = rd("customers.csv"), rd("products.csv"), rd("stores.csv"), rd("sales.csv")
log["raw_rows"] = {"customers": len(cust), "products": len(prod), "stores": len(store), "sales": len(sales)}
strip = lambda df: df.apply(lambda c: c.str.strip() if pd.api.types.is_string_dtype(c) else c)
cust, prod, store, sales = map(strip, (cust, prod, store, sales))

# ---------------- CUSTOMERS ----------------
cust.columns = [c.lower() for c in cust.columns]
cust["email_valid"] = cust["email"].fillna("").apply(lambda e: bool(EMAIL_RE.match(e)))
cust.loc[~cust["email_valid"], "email"] = None                       # invalid email is blanked, flag kept
cust["city"] = cust["city"].str.lower().map(CITY_MAP).fillna(cust["city"].str.title())
cust["state"] = cust["state"].str.lower().map(STATE_MAP).fillna(cust["state"].str.title())
cust["state"] = cust["state"].fillna(cust["city"].map(CITY_TO_STATE))   # derive state from city if missing
cust["registration_date"] = pd.to_datetime(cust["registration_date"], errors="coerce")
# business rule for duplicates: keep the record with a valid email, then a name, then the EARLIEST registration date
cust["_score"] = cust["email_valid"].astype(int) * 2 + cust["customer_name"].notna().astype(int)
cust = cust.sort_values(["customer_id", "_score", "registration_date"], ascending=[True, False, True])
dup_c = cust[cust.duplicated("customer_id", keep="first")].assign(reject_reason="duplicate customer_id (lower quality record)")
cust = cust.drop_duplicates("customer_id", keep="first").drop(columns="_score")
cust["customer_name"] = cust["customer_name"].fillna("Unknown")
cust["city"] = cust["city"].fillna("Unknown"); cust["state"] = cust["state"].fillna("Unknown")
log["customers"] = {"duplicates_removed": len(dup_c), "invalid_emails_blanked": int((~cust["email_valid"]).sum()), "final": len(cust)}

# ---------------- PRODUCTS ----------------
prod = prod.drop_duplicates()
prod["category"] = prod["category"].str.title().fillna("Uncategorized")
prod["supplier_name"] = prod["supplier_name"].fillna("Unknown")
prod["unit_price"] = pd.to_numeric(prod["unit_price"], errors="coerce")
prod = prod.dropna(subset=["unit_price"]).drop_duplicates("product_id")
log["products"] = {"final": len(prod)}

# ---------------- STORES ----------------
store = store.drop_duplicates("store_id")
store["city"] = store["city"].str.lower().map(CITY_MAP).fillna(store["city"]); store["state"] = store["state"].str.lower().map(STATE_MAP).fillna(store["state"])
log["stores"] = {"final": len(store)}

# ---------------- SALES ----------------
s = sales.copy(); s["source_row"] = np.arange(2, len(s) + 2)          # line number in the raw csv (1 = header)
n0 = len(s)
exact = s.duplicated(subset=[c for c in s.columns if c != "source_row"], keep="first")
rejects = [s[exact].assign(reject_reason="exact duplicate line")]
s = s[~exact]

def parse_date(v):
    if pd.isna(v): return pd.NaT
    for fmt in ("%Y-%m-%d", "%d-%m-%Y", "%m/%d/%Y"):        # ISO, DD-MM-YYYY, MM/DD/YYYY
        try: return pd.to_datetime(v, format=fmt)
        except (ValueError, TypeError): pass
    return pd.NaT
s["transaction_date"] = s["transaction_date"].apply(parse_date)
for c in ("quantity", "unit_price", "discount"): s[c] = pd.to_numeric(s[c], errors="coerce")
# missing price -> fill from product master (business rule); missing discount -> 0; missing payment -> Unknown
price_lookup = prod.set_index("product_id")["unit_price"]
s["price_imputed"] = s["unit_price"].isna() & s["product_id"].isin(price_lookup.index)
s["unit_price"] = s["unit_price"].fillna(s["product_id"].map(price_lookup))
s["discount"] = s["discount"].fillna(0.0); s["payment_mode"] = s["payment_mode"].fillna("Unknown")

reasons = pd.Series("", index=s.index)
def flag(mask, text): 
    global reasons; reasons = reasons.where(~mask | (reasons != ""), text)
flag(s["customer_id"].isna(), "missing customer_id")
flag(s["transaction_date"].isna(), "invalid or missing transaction_date")
flag(s["quantity"].isna() | (s["quantity"] <= 0), "invalid quantity (missing, non-numeric or <= 0)")
flag(s["unit_price"].isna() | (s["unit_price"] <= 0), "invalid unit_price (missing or <= 0)")
flag((s["discount"] < 0) | (s["discount"] > s["quantity"] * s["unit_price"]), "invalid discount (negative or above gross amount)")
flag(~s["customer_id"].isin(cust["customer_id"]) & s["customer_id"].notna(), "customer_id not in customer master")
flag(~s["product_id"].isin(prod["product_id"]), "product_id not in product master")
flag(~s["store_id"].isin(store["store_id"]), "store_id not in store master")
bad = reasons != ""
rejects.append(s[bad].assign(reject_reason=reasons[bad]))
s = s[~bad].copy()
s["net_sales"] = (s["quantity"] * s["unit_price"] - s["discount"]).round(2)
s["line_number"] = s.groupby("transaction_id").cumcount() + 1       # grain = product line within a transaction
s["quantity"] = s["quantity"].astype(int)
rej = pd.concat(rejects)
log["sales"] = {"raw": n0, "exact_duplicates": int(exact.sum()), "rejected_invalid": int(bad.sum()),
                "clean_loaded": len(s), "price_imputed_from_master": int(s["price_imputed"].sum()),
                "reject_reasons": rej["reject_reason"].value_counts().to_dict()}
assert n0 == log["sales"]["exact_duplicates"] + log["sales"]["rejected_invalid"] + len(s), "row reconciliation failed"

# ---------------- SAVE ----------------
cust.to_csv(os.path.join(CLEAN, "customers_clean.csv"), index=False)
prod.to_csv(os.path.join(CLEAN, "products_clean.csv"), index=False)
store.to_csv(os.path.join(CLEAN, "stores_clean.csv"), index=False)
s.drop(columns="price_imputed").to_csv(os.path.join(CLEAN, "sales_clean.csv"), index=False)
rej.drop(columns=[c for c in ("price_imputed",) if c in rej]).to_csv(os.path.join(CLEAN, "sales_rejected.csv"), index=False)
dup_c.to_csv(os.path.join(CLEAN, "customers_duplicates_removed.csv"), index=False)
json.dump(log, open(os.path.join(CLEAN, "cleaning_log.json"), "w"), indent=2, default=str)
print(json.dumps(log, indent=2, default=str))
