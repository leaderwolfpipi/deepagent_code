-- Create a materialized view in Oracle
CREATE MATERIALIZED VIEW mv_sales_summary
REFRESH FAST ON COMMIT
ENABLE QUERY REWRITE
AS
SELECT 
    product_id,
    TRUNC(sale_date, 'MM') AS month,
    SUM(quantity) AS total_quantity,
    SUM(amount) AS total_amount
FROM 
    sales
GROUP BY 
    product_id, TRUNC(sale_date, 'MM');

-- Add an index to optimize query performance
CREATE INDEX idx_mv_sales_summary_product_month 
ON mv_sales_summary(product_id, month);