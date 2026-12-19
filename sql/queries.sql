-- Ad-hoc analysis queries against the SQLite warehouse (data/sales.db)

-- Monthly revenue + MoM growth
SELECT strftime('%Y-%m', order_date) AS month,
       COUNT(DISTINCT order_id) AS orders,
       ROUND(SUM(revenue), 2) AS revenue,
       ROUND(100.0 * (SUM(revenue) - LAG(SUM(revenue)) OVER (ORDER BY strftime('%Y-%m', order_date)))
             / LAG(SUM(revenue)) OVER (ORDER BY strftime('%Y-%m', order_date)), 2) AS mom_growth_pct
FROM fact_sales
GROUP BY month ORDER BY month;

-- Revenue share by category
SELECT category,
       ROUND(SUM(revenue), 2) AS revenue,
       ROUND(100.0 * SUM(revenue) / (SELECT SUM(revenue) FROM fact_sales), 2) AS share_pct,
       ROUND(100.0 * SUM(profit) / SUM(revenue), 2) AS margin_pct
FROM fact_sales GROUP BY category ORDER BY revenue DESC;

-- Top 10 products by revenue
SELECT product, category, SUM(quantity) AS units, ROUND(SUM(revenue), 2) AS revenue
FROM fact_sales GROUP BY product, category ORDER BY revenue DESC LIMIT 10;

-- Best sales reps
SELECT sales_rep, COUNT(DISTINCT order_id) AS orders, ROUND(SUM(revenue), 2) AS revenue
FROM fact_sales GROUP BY sales_rep ORDER BY revenue DESC LIMIT 5;

-- Repeat customers (2+ orders)
SELECT customer_id, COUNT(DISTINCT order_id) AS orders, ROUND(SUM(revenue), 2) AS lifetime_value
FROM fact_sales GROUP BY customer_id HAVING orders >= 2 ORDER BY lifetime_value DESC LIMIT 20;
