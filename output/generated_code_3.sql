-- Create a materialized view in PostgreSQL
CREATE MATERIALIZED VIEW mv_sales_summary AS
SELECT 
    product_id,
    date_trunc('month', sale_date) AS month,
    SUM(quantity) AS total_quantity,
    SUM(amount) AS total_amount
FROM 
    sales
GROUP BY 
    product_id, date_trunc('month', sale_date);

-- Add an index to optimize query performance
CREATE INDEX idx_mv_sales_summary_product_month 
ON mv_sales_summary(product_id, month);