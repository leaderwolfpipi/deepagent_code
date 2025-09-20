-- Manual refresh
REFRESH MATERIALIZED VIEW mv_sales_summary;

-- Concurrent refresh (allows queries during refresh, requires unique index)
REFRESH MATERIALIZED VIEW CONCURRENTLY mv_sales_summary;

-- Create a function for refresh
CREATE OR REPLACE FUNCTION refresh_materialized_views()
RETURNS void AS $$
BEGIN
    REFRESH MATERIALIZED VIEW mv_sales_summary;
    -- Add other materialized views as needed
END;
$$ LANGUAGE plpgsql;

-- Schedule refresh with pg_cron extension
SELECT cron.schedule('0 2 * * *', 'SELECT refresh_materialized_views()');