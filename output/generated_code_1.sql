-- For PostgreSQL - Find frequently executed complex queries
SELECT query, 
       calls, 
       total_exec_time, 
       mean_exec_time,
       rows
FROM pg_stat_statements
WHERE calls > 10 -- Queries executed more than 10 times
  AND mean_exec_time > 100 -- Queries that take more than 100ms on average
  AND query NOT LIKE '%pg_%' -- Exclude system queries
ORDER BY total_exec_time DESC
LIMIT 20;

-- For Oracle - Find frequently executed complex queries
SELECT sql_text, 
       executions, 
       elapsed_time/1000000 as elapsed_seconds,
       (elapsed_time/1000000)/executions as avg_elapsed_seconds,
       rows_processed
FROM v$sqlarea
WHERE executions > 10
  AND elapsed_time/1000000/executions > 0.1 -- Queries taking more than 100ms
ORDER BY elapsed_time DESC
FETCH FIRST 20 ROWS ONLY;

-- For SQL Server - Find frequently executed complex queries
SELECT text AS query_text,
       execution_count,
       total_elapsed_time/1000 as total_elapsed_ms,
       (total_elapsed_time/1000)/execution_count as avg_elapsed_ms,
       total_rows
FROM sys.dm_exec_query_stats
CROSS APPLY sys.dm_exec_sql_text(sql_handle)
WHERE execution_count > 10
  AND (total_elapsed_time/1000)/execution_count > 100 -- Queries taking more than 100ms
ORDER BY total_elapsed_time DESC
OFFSET 0 ROWS FETCH NEXT 20 ROWS ONLY;