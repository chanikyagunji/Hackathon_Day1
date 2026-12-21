"""Task 7 - Excel dashboard (native charts + KPI cards) built from the warehouse, plus a PNG preview."""
import pandas as pd, os
from sqlalchemy import create_engine, text
from openpyxl import Workbook
from openpyxl.chart import BarChart, LineChart, PieChart, Reference
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from common import REPORTS, DB_URL
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

eng = create_engine(DB_URL)
Q = lambda s: pd.read_sql(text(s), eng)
kpi = Q("SELECT SUM(net_sales) revenue, COUNT(DISTINCT transaction_id) txns, SUM(quantity) units FROM Fact_Sales").iloc[0]
monthly = Q("SELECT d.yyyy_mm AS month, ROUND(SUM(f.net_sales),2) AS revenue FROM Fact_Sales f JOIN Dim_Date d ON d.date_key=f.date_key GROUP BY d.yyyy_mm ORDER BY d.yyyy_mm")
top_prod = Q("SELECT p.product_name AS product, SUM(f.quantity) AS units FROM Fact_Sales f JOIN Dim_Product p ON p.product_key=f.product_key GROUP BY p.product_name ORDER BY units DESC, product LIMIT 10")
stores = Q("SELECT s.store_name AS store, ROUND(SUM(f.net_sales),2) AS revenue FROM Fact_Sales f JOIN Dim_Store s ON s.store_key=f.store_key GROUP BY s.store_name ORDER BY revenue DESC")
cats = Q("SELECT p.category, ROUND(SUM(f.net_sales),2) AS revenue FROM Fact_Sales f JOIN Dim_Product p ON p.product_key=f.product_key GROUP BY p.category ORDER BY revenue DESC")
custs = Q("SELECT c.customer_name AS customer, ROUND(SUM(f.net_sales),2) AS purchase FROM Fact_Sales f JOIN Dim_Customer c ON c.customer_key=f.customer_key GROUP BY c.customer_id, c.customer_name ORDER BY purchase DESC LIMIT 5")
cities = Q("SELECT c.city, ROUND(SUM(f.net_sales),2) AS revenue FROM Fact_Sales f JOIN Dim_Customer c ON c.customer_key=f.customer_key GROUP BY c.city ORDER BY revenue DESC")

wb = Workbook(); ws = wb.active; ws.title = "Dashboard"; wd = wb.create_sheet("Data")
ws.sheet_view.showGridLines = False
# data sheet: tables side by side
anchors = {}; col = 1
for name, df in (("monthly", monthly), ("top_prod", top_prod), ("stores", stores), ("cats", cats), ("custs", custs), ("cities", cities)):
    for j, h in enumerate(df.columns): wd.cell(1, col + j, h).font = Font(bold=True)
    for i, row in enumerate(df.itertuples(index=False), start=2):
        for j, v in enumerate(row): wd.cell(i, col + j, v)
    anchors[name] = (col, len(df)); col += len(df.columns) + 1
    wd.column_dimensions[wd.cell(1, col - 2).column_letter].width = 22

ws["B1"] = "Retail Sales Analytics Dashboard"; ws["B1"].font = Font(size=20, bold=True, color="1F3864")
cards = [("Total Sales Revenue", f"{kpi.revenue:,.0f}"), ("Total Transactions", f"{int(kpi.txns):,}"), ("Units Sold", f"{int(kpi.units):,}"),
         ("Avg Transaction Value", f"{kpi.revenue / kpi.txns:,.0f}")]
thin = Side(style="thin", color="BFBFBF")
for i, (t, v) in enumerate(cards):
    c0 = 2 + i * 4
    ws.merge_cells(start_row=3, start_column=c0, end_row=3, end_column=c0 + 2); ws.merge_cells(start_row=4, start_column=c0, end_row=4, end_column=c0 + 2)
    a, b = ws.cell(3, c0, t), ws.cell(4, c0, v)
    a.font = Font(size=10, color="FFFFFF", bold=True); b.font = Font(size=20, bold=True, color="1F3864")
    a.fill = PatternFill("solid", fgColor="2E75B6"); b.fill = PatternFill("solid", fgColor="DEEAF6")
    a.alignment = b.alignment = Alignment(horizontal="center", vertical="center"); ws.row_dimensions[4].height = 36
    for cc in range(c0, c0 + 3):
        for rr in (3, 4): ws.cell(rr, cc).border = Border(top=thin, bottom=thin, left=thin, right=thin)

def ref(name, k, rows=None):
    c, n = anchors[name]; return Reference(wd, min_col=c + k, min_row=1, max_row=1 + (rows or n))
def mk(chart, name, ytitle, title, pos, w=15, h=7.5, hz=False, xcol=0, ycol=1, rows=None):
    chart.title = title; chart.width, chart.height = w, h
    chart.add_data(ref(name, ycol, rows), titles_from_data=True); chart.set_categories(Reference(wd, min_col=anchors[name][0] + xcol, min_row=2, max_row=1 + (rows or anchors[name][1])))
    if hz: chart.type = "bar"
    if hasattr(chart, "legend") and not isinstance(chart, PieChart): chart.legend = None
    ws.add_chart(chart, pos)
mk(LineChart(), "monthly", "", "Monthly Sales Trend", "B6", w=19)
mk(BarChart(), "top_prod", "", "Top 10 Selling Products (units)", "L6", w=17, hz=True)
mk(BarChart(), "stores", "", "Store-wise Sales Performance", "B22", w=15)
mk(PieChart(), "cats", "", "Category-wise Sales Distribution", "J22", w=13)
mk(BarChart(), "custs", "", "Top 5 Customers", "B38", w=15, hz=True)
mk(BarChart(), "cities", "", "Sales by Customer City", "J38", w=13)
wb.save(os.path.join(REPORTS, "Retail_Sales_Dashboard.xlsx"))

# PNG preview (also usable as the execution screenshot)
fig, ax = plt.subplots(3, 2, figsize=(15, 13)); fig.suptitle(f"Retail Sales Dashboard   |   Revenue {kpi.revenue:,.0f}   |   Transactions {int(kpi.txns):,}   |   Avg txn {kpi.revenue/kpi.txns:,.0f}", fontsize=14, weight="bold")
ax[0, 0].plot(monthly["month"], monthly["revenue"], marker="o", color="#2E75B6"); ax[0, 0].set_title("Monthly sales trend"); ax[0, 0].tick_params(axis="x", rotation=90)
ax[0, 1].barh(top_prod["product"][::-1], top_prod["units"][::-1], color="#2E75B6"); ax[0, 1].set_title("Top 10 products (units)")
ax[1, 0].bar(stores["store"], stores["revenue"], color="#2E75B6"); ax[1, 0].set_title("Store-wise revenue"); ax[1, 0].tick_params(axis="x", rotation=20)
ax[1, 1].pie(cats["revenue"], labels=cats["category"], autopct="%1.0f%%"); ax[1, 1].set_title("Category distribution")
ax[2, 0].barh(custs["customer"][::-1], custs["purchase"][::-1], color="#2E75B6"); ax[2, 0].set_title("Top 5 customers")
ax[2, 1].bar(cities["city"], cities["revenue"], color="#2E75B6"); ax[2, 1].set_title("Sales by city")
for a in ax.flat:
    for s in ("top", "right"): a.spines[s].set_visible(False)
plt.tight_layout(); plt.savefig(os.path.join(REPORTS, "dashboard_preview.png"), dpi=110)
print("Saved Retail_Sales_Dashboard.xlsx and dashboard_preview.png")
