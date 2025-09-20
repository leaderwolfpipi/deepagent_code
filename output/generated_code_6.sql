-- Create a summary table in MySQL (MySQL doesn't natively support materialized views)
CREATE TABLE mv_sales_summary (
    product_id INT,
    month DATE,
    total_quantity INT,
    total_amount DECIMAL(10,2),
    PRIMARY KEY (product_id, month)
);

-- Create a procedure to refresh the summary table
DELIMITER //
CREATE PROCEDURE refresh_mv_sales_summary()
BEGIN
    -- Clear existing data
    TRUNCATE TABLE mv_sales_summary;
    
    -- Repopulate with fresh data
    INSERT INTO mv_sales_summary
    SELECT 
        product_id,
        DATE_FORMAT(sale_date, '%Y-%m-01') AS month,
        SUM(quantity) AS total_quantity,
        SUM(amount) AS total_amount
    FROM 
        sales
    GROUP BY 
        product_id, DATE_FORMAT(sale_date, '%Y-%m-01');
END //
DELIMITER ;

-- Create an event to refresh the summary table periodically
CREATE EVENT refresh_mv_sales_summary_event
ON SCHEDULE EVERY 1 DAY
DO
    CALL refresh_mv_sales_summary();