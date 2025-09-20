-- For PostgreSQL - Analyze query plan
EXPLAIN ANALYZE [complex query];

-- For Oracle - Analyze query plan
EXPLAIN PLAN FOR [complex query];
SELECT * FROM TABLE(DBMS_XPLAN.DISPLAY);

-- For SQL Server - Analyze query plan
SET SHOWPLAN_ALL ON;
GO
[complex query]
GO
SET SHOWPLAN_ALL OFF;