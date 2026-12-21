"""Task 4 - create the warehouse and load dimensions and fact. Run: python 03_load_dwh.py [--incremental]"""
import pandas as pd, os, sys
from sqlalchemy import create_engine, text
from common import CLEAN, SQLDIR, DB_URL, SERVER_URL, DB_NAME

incremental = "--incremental" in sys.argv
is_sqlite = DB_URL.startswith("sqlite")
if not is_sqlite:                                   # make sure the database exists
    with create_engine(SERVER_URL).begin() as c: c.execute(text(f"CREATE DATABASE IF NOT EXISTS {DB_NAME} CHARACTER SET utf8mb4"))
eng = create_engine(DB_URL)

def run_ddl():
    # MySQL uses the real DDL; SQLite (test mode only) uses a simplified copy of the same schema
    ddl = open(os.path.join(SQLDIR, "01_create_schema_sqlite_test.sql" if is_sqlite else "01_create_schema.sql")).read()
    with eng.begin() as c:
        for stmt in [x.strip() for x in ddl.split(";") if x.strip()]:
            c.execute(text(stmt))
if not incremental: run_ddl()

rd = lambda f, **k: pd.read_csv(os.path.join(CLEAN, f), **k)
cust, prod, store, sales = rd("customers_clean.csv"), rd("products_clean.csv"), rd("stores_clean.csv"), rd("sales_clean.csv", parse_dates=["transaction_date"])

# ---- Dim_Date: every day from first to last transaction (full calendar years) ----
y0, y1 = sales["transaction_date"].dt.year.min(), sales["transaction_date"].dt.year.max()
d = pd.DataFrame({"full_date": pd.date_range(f"{y0}-01-01", f"{y1}-12-31")})
dd = d["full_date"].dt
dim_date = pd.DataFrame({"date_key": dd.strftime("%Y%m%d").astype(int), "full_date": dd.date, "day_of_month": dd.day, "day_name": dd.day_name(),
    "week_of_year": dd.isocalendar().week.astype(int), "month_num": dd.month, "month_name": dd.month_name(), "yyyy_mm": dd.strftime("%Y-%m"),
    "quarter_num": dd.quarter, "year_num": dd.year, "is_weekend": (dd.dayofweek >= 5).astype(int)})

dim_cust = cust.assign(effective_date=cust["registration_date"].fillna("2022-01-01"), end_date="9999-12-31", is_current=1)[
    ["customer_id", "customer_name", "email", "city", "state", "registration_date", "effective_date", "end_date", "is_current"]]
dim_prod = prod.rename(columns={"unit_price": "list_price"})[["product_id", "product_name", "category", "list_price", "supplier_name"]]
dim_store = store[["store_id", "store_name", "city", "state", "store_manager"]]

with eng.begin() as conn:                           # ONE transaction: all-or-nothing (Q14)
    if not incremental:
        for name, df in (("Dim_Date", dim_date), ("Dim_Customer", dim_cust), ("Dim_Product", dim_prod), ("Dim_Store", dim_store)):
            df.to_sql(name, conn, if_exists="append", index=False, chunksize=2000)
    keys = {n: pd.read_sql(text(q), conn) for n, q in {
        "c": "SELECT customer_key, customer_id FROM Dim_Customer WHERE is_current = 1",
        "p": "SELECT product_key, product_id FROM Dim_Product", "s": "SELECT store_key, store_id FROM Dim_Store"}.items()}
    f = (sales.merge(keys["c"], on="customer_id").merge(keys["p"], on="product_id").merge(keys["s"], on="store_id"))
    assert len(f) == len(sales), "surrogate-key lookup lost rows"
    f["date_key"] = f["transaction_date"].dt.strftime("%Y%m%d").astype(int)
    f["gross_amount"] = (f["quantity"] * f["unit_price"]).round(2)
    fact = f[["transaction_id", "line_number", "customer_key", "product_key", "store_key", "date_key", "payment_mode", "quantity", "unit_price", "gross_amount", "discount", "net_sales"]]
    fact.to_sql("stg_Fact_Sales", conn, if_exists="replace", index=False, chunksize=2000)       # staging table
    conn.execute(text("""INSERT INTO Fact_Sales (transaction_id, line_number, customer_key, product_key, store_key, date_key, payment_mode,
                         quantity, unit_price, gross_amount, discount, net_sales)
                         SELECT s.transaction_id, s.line_number, s.customer_key, s.product_key, s.store_key, s.date_key, s.payment_mode,
                                s.quantity, s.unit_price, s.gross_amount, s.discount, s.net_sales
                         FROM stg_Fact_Sales s
                         WHERE NOT EXISTS (SELECT 1 FROM Fact_Sales x WHERE x.transaction_id = s.transaction_id AND x.line_number = s.line_number)"""))
    conn.execute(text("DROP TABLE stg_Fact_Sales"))

with eng.connect() as c:
    for t in ("Dim_Customer", "Dim_Product", "Dim_Store", "Dim_Date", "Fact_Sales"):
        print(f"{t:14s} rows loaded: {c.execute(text(f'SELECT COUNT(*) FROM {t}')).scalar()}")
