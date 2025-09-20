-- Create an indexed view in SQL Server
CREATE VIEW vw_sales_summary
WITH SCHEMABINDING
AS
SELECT 
    product_id,
    DATEADD(MONTH, DATEDIFF(MONTH, 0, sale_date), 0) AS month,
    SUM(quantity) AS total_quantity,
    SUM(amount) AS total_amount,
    COUNT_BIG(*) AS row_count -- Required for indexed views
FROM 
    dbo.sales
GROUP BY 
    product_id, DATEADD(MONTH, DATEDIFF(MONTH, 0, sale_date), 0);

-- Create a unique clustered index to materialize the view
CREATE UNIQUE CLUSTERED INDEX idx_vw_sales_summary 
ON vw_sales_summary(product_id, month);