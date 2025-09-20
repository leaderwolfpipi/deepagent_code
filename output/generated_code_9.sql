-- PostgreSQL - Check materialized view size and usage
SELECT relname, pg_size_pretty(pg_total_relation_size(oid)) as size
FROM pg_class
WHERE relname LIKE 'mv_%';

-- Oracle - Check materialized view status
SELECT mview_name, staleness, last_refresh_date, last_refresh_type
FROM user_mviews;

-- SQL Server - Check indexed view usage
SELECT OBJECT_NAME(i.object_id) AS view_name,
       i.name AS index_name,
       s.user_seeks, s.user_scans, s.user_lookups,
       s.last_user_seek, s.last_user_scan
FROM sys.indexes i
JOIN sys.dm_db_index_usage_stats s ON i.object_id = s.object_id AND i.index_id = s.index_id
WHERE OBJECTPROPERTY(i.object_id, 'IsView') = 1;