-- Original complex query (PostgreSQL)
SELECT 
    p.category_name,
    c.region,
    date_trunc('month', s.sale_date) AS month,
    SUM(s.quantity) AS total_quantity,
    SUM(s.quantity * p.unit_price) AS total_revenue,
    COUNT(DISTINCT s.customer_id) AS unique_customers,
    SUM(s.quantity * p.unit_price) / COUNT(DISTINCT s.customer_id) AS revenue_per_customer
FROM 
    sales s
JOIN 
    products p ON s.product_id = p.product_id
JOIN 
    customers c ON s.customer_id = c.customer_id
WHERE 
    s.sale_date >= DATE_TRUNC('month', CURRENT_DATE - INTERVAL '12 months')
GROUP BY 
    p.category_name, c.region, date_trunc('month', s.sale_date)
ORDER BY 
    p.category_name, c.region, month;

-- Create a materialized view for this query
CREATE MATERIALIZED VIEW mv_sales_dashboard AS
SELECT 
    p.category_name,
    c.region,
    date_trunc('month', s.sale_date) AS month,
    SUM(s.quantity) AS total_quantity,
    SUM(s.quantity * p.unit_price) AS total_revenue,
    COUNT(DISTINCT s.customer_id) AS unique_customers,
    SUM(s.quantity * p.unit_price) / COUNT(DISTINCT s.customer_id) AS revenue_per_customer
FROM 
    sales s
JOIN 
    products p ON s.product_id = p.product_id
JOIN 
    customers c ON s.customer_id = c.customer_id
WHERE 
    s.sale_date >= DATE_TRUNC('month', CURRENT_DATE - INTERVAL '12 months')
GROUP BY 
    p.category_name, c.region, date_trunc('month', s.sale_date);

-- Create indexes to optimize query patterns
CREATE INDEX idx_mv_sales_dashboard_category_region 
ON mv_sales_dashboard(category_name, region);

CREATE INDEX idx_mv_sales_dashboard_month 
ON mv_sales_dashboard(month);

-- Set up a refresh schedule
-- For PostgreSQL using pg_cron
SELECT cron.schedule('0 3 * * *', 'REFRESH MATERIALIZED VIEW mv_sales_dashboard');