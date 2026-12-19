# Power BI dashboard — model & DAX measures

The Python ETL loads a star schema (`fact_sales` + `dim_date`) that Power BI
connects to directly (Get Data -> SQLite/ODBC, or import the cleaned CSV).
The dashboard uses slicers (region, category, channel, date) and drill-through
pages per category/region, exactly as in the original project.

## DAX measures

```dax
Total Revenue = SUM ( fact_sales[revenue] )
Total Profit = SUM ( fact_sales[profit] )
Profit Margin % = DIVIDE ( [Total Profit], [Total Revenue] )
Total Orders = DISTINCTCOUNT ( fact_sales[order_id] )
Avg Order Value = DIVIDE ( [Total Revenue], [Total Orders] )
Units Sold = SUM ( fact_sales[quantity] )
Unique Customers = DISTINCTCOUNT ( fact_sales[customer_id] )

Revenue PY = CALCULATE ( [Total Revenue], SAMEPERIODLASTYEAR ( dim_date[date] ) )
Revenue YoY % = DIVIDE ( [Total Revenue] - [Revenue PY], [Revenue PY] )

Revenue MTD = CALCULATE ( [Total Revenue], DATESMTD ( dim_date[date] ) )
Revenue 3M Rolling =
CALCULATE (
    [Total Revenue],
    DATESINPERIOD ( dim_date[date], MAX ( dim_date[date] ), -3, MONTH )
) / 3

Revenue Share % =
DIVIDE (
    [Total Revenue],
    CALCULATE ( [Total Revenue], ALLSELECTED ( fact_sales[category] ) )
)
```

## Dashboard pages
1. **Overview** — KPI cards (revenue, profit, margin, AOV), monthly trend line
   with 3-month rolling average, revenue by region/category/channel.
2. **Category drill-through** — right-click a category -> product table,
   margin %, discount impact.
3. **Sales rep page** — rep leaderboard, orders vs revenue scatter.
4. **Customer page** — repeat-customer rate, top customers by lifetime value.
