-- Günlük satış özeti
DROP TABLE IF EXISTS daily_sales;

CREATE TABLE daily_sales AS
SELECT
    DATE(invoice_date::timestamp) AS order_date,
    COUNT(DISTINCT invoice_no) AS total_orders,
    SUM(quantity) AS total_quantity,
    SUM(total_amount) AS total_revenue
FROM orders
GROUP BY DATE(invoice_date::timestamp)
ORDER BY order_date;


-- Ülke bazlı satış özeti
DROP TABLE IF EXISTS country_sales;

CREATE TABLE country_sales AS
SELECT
    country,
    COUNT(DISTINCT invoice_no) AS total_orders,
    SUM(quantity) AS total_quantity,
    SUM(total_amount) AS total_revenue
FROM orders
GROUP BY country
ORDER BY total_revenue DESC;


-- En çok gelir getiren ürünler
DROP TABLE IF EXISTS top_products;

CREATE TABLE top_products AS
SELECT
    stock_code,
    description,
    SUM(quantity) AS total_quantity,
    SUM(total_amount) AS total_revenue
FROM orders
GROUP BY stock_code, description
ORDER BY total_revenue DESC;


-- Aylık satış özeti
DROP TABLE IF EXISTS monthly_sales;

CREATE TABLE monthly_sales AS
SELECT
    DATE_TRUNC('month', invoice_date::timestamp) AS month,
    COUNT(DISTINCT invoice_no) AS total_orders,
    SUM(quantity) AS total_quantity,
    SUM(total_amount) AS total_revenue
FROM orders
GROUP BY DATE_TRUNC('month', invoice_date::timestamp)
ORDER BY month;