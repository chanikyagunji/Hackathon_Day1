# Power BI dashboard (optional - an Excel dashboard is already generated)
1. Get Data -> MySQL database (server `localhost`, database `Retail_Sales_DWH`) -> load the 5 tables (Import mode).
2. Model view: Fact_Sales[customer_key/product_key/store_key/date_key] -> the matching dimensions (many-to-one, single direction). Mark `Dim_Date[full_date]` as the date table.
3. DAX measures:
```
Total Revenue = SUM(Fact_Sales[net_sales])
Total Transactions = DISTINCTCOUNT(Fact_Sales[transaction_id])
Avg Transaction Value = DIVIDE([Total Revenue], [Total Transactions])
Total Discount = SUM(Fact_Sales[discount])
Units Sold = SUM(Fact_Sales[quantity])
Category % of Total = DIVIDE([Total Revenue], CALCULATE([Total Revenue], ALL(Dim_Product[category])))
```
4. Visuals: 3 KPI cards (Revenue, Transactions, Avg Value); line chart Dim_Date[yyyy_mm] x Revenue; bar chart Top 10 products by Units Sold (Top N filter); column chart revenue by Dim_Store[store_name]; donut Dim_Product[category]; bar chart Top 5 customers (Top N filter on Dim_Customer[customer_name]); bar chart revenue by Dim_Customer[city]; slicers for Year and Category.
