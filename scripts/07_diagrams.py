"""Architecture diagram + star schema diagram (PNG)."""
import os, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from common import ROOT
OUT = os.path.join(ROOT, "docs"); os.makedirs(OUT, exist_ok=True)

def box(ax, x, y, w, h, title, lines=(), fc="#DEEAF6", ec="#2E75B6", ts=10):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08", fc=fc, ec=ec, lw=1.5))
    ax.text(x + w / 2, y + h - 0.22, title, ha="center", va="top", weight="bold", fontsize=ts)
    for i, l in enumerate(lines): ax.text(x + w / 2, y + h - 0.6 - i * 0.3, l, ha="center", va="top", fontsize=8)
def arrow(ax, x1, y1, x2, y2): ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="-|>", color="#444", lw=1.6))

# ---- architecture ----
fig, ax = plt.subplots(figsize=(15, 6.5)); ax.set_xlim(0, 15); ax.set_ylim(0, 6.5); ax.axis("off")
ax.set_title("Retail Sales Data Warehouse - Architecture", fontsize=15, weight="bold")
box(ax, 0.2, 1.3, 2.6, 3.9, "SOURCE DATASETS", ["customers.csv", "products.csv", "stores.csv", "sales.csv", "", "duplicates, nulls,", "mixed date formats"], "#FFF2CC", "#BF9000")
box(ax, 3.4, 1.3, 3.0, 3.9, "PYTHON ETL", ["01 profile", "02 clean + transform", "  dedupe, validate email", "  standardise city/state", "  net_sales = qty*price-disc", "  reject invalid rows", "03 load (1 transaction)"], "#E2EFDA", "#548235")
box(ax, 7.0, 3.4, 2.5, 1.8, "STAGING / CLEAN", ["data/clean/*.csv", "sales_rejected.csv"], "#EDEDED", "#7F7F7F")
box(ax, 7.0, 0.5, 2.5, 2.4, "MySQL DWH", ["Retail_Sales_DWH", "4 dimensions", "Fact_Sales", "star schema"], "#DEEAF6", "#2E75B6")
box(ax, 10.1, 1.3, 2.3, 3.9, "VALIDATION", ["05_validate.py", "orphan key checks", "count reconciliation", "amount re-calculation", "quality report"], "#FCE4D6", "#C55A11")
box(ax, 12.8, 1.3, 2.0, 3.9, "REPORTING", ["SQL analysis", "Excel / Power BI", "dashboard", "KPIs + charts"], "#E4DFEC", "#7030A0")
for a in [(2.8, 3.2, 3.4, 3.2), (6.4, 3.9, 7.0, 4.3), (6.4, 2.5, 7.0, 1.8), (9.5, 1.7, 10.1, 2.5), (12.4, 3.2, 12.8, 3.2)]: arrow(ax, *a)
arrow(ax, 8.25, 3.4, 8.25, 2.9); arrow(ax, 9.5, 1.2, 12.8, 1.8)
plt.savefig(f"{OUT}/architecture_diagram.png", dpi=130, bbox_inches="tight"); plt.close()

# ---- star schema ----
fig, ax = plt.subplots(figsize=(15, 9)); ax.set_xlim(0, 15); ax.set_ylim(0, 9); ax.axis("off")
ax.set_title("Star Schema - Retail_Sales_DWH   (grain: one row per product line in a transaction)", fontsize=14, weight="bold")
box(ax, 5.2, 2.2, 4.6, 4.7, "Fact_Sales", ["PK sales_key", "transaction_id (degenerate dim)", "line_number     [UNIQUE with transaction_id]", "FK customer_key -> Dim_Customer", "FK product_key  -> Dim_Product", "FK store_key    -> Dim_Store", "FK date_key     -> Dim_Date", "payment_mode", "MEASURES: quantity, unit_price,", "gross_amount, discount, net_sales"], "#FCE4D6", "#C55A11", 12)
box(ax, 0.3, 5.6, 4.2, 3.0, "Dim_Customer (SCD2)", ["PK customer_key", "customer_id (business key)", "customer_name, email", "city, state, registration_date", "effective_date, end_date", "is_current"])
box(ax, 10.5, 5.6, 4.2, 3.0, "Dim_Product", ["PK product_key", "product_id (UNIQUE)", "product_name", "category, supplier_name", "list_price"])
box(ax, 0.3, 0.3, 4.2, 3.0, "Dim_Store", ["PK store_key", "store_id (UNIQUE)", "store_name", "city, state", "store_manager"])
box(ax, 10.5, 0.3, 4.2, 3.3, "Dim_Date", ["PK date_key (yyyymmdd)", "full_date, day_name, day_of_month", "week_of_year, month_num, month_name", "yyyy_mm, quarter_num, year_num", "is_weekend"])
for a in [(4.5, 6.8, 5.2, 5.8), (10.5, 6.8, 9.8, 5.8), (4.5, 2.2, 5.2, 3.4), (10.5, 2.2, 9.8, 3.4)]: arrow(ax, *a)
plt.savefig(f"{OUT}/star_schema_diagram.png", dpi=130, bbox_inches="tight")
print("diagrams saved")
