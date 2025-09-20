-- For on-demand refresh
BEGIN
    DBMS_MVIEW.REFRESH('mv_sales_summary', 'C'); -- Complete refresh
END;
/

-- For fast refresh (if logs are set up)
BEGIN
    DBMS_MVIEW.REFRESH('mv_sales_summary', 'F'); -- Fast refresh
END;
/

-- Schedule refresh using DBMS_SCHEDULER
BEGIN
    DBMS_SCHEDULER.CREATE_JOB (
        job_name        => 'refresh_mv_sales_summary',
        job_type        => 'PLSQL_BLOCK',
        job_action      => 'BEGIN DBMS_MVIEW.REFRESH(''mv_sales_summary'', ''C''); END;',
        start_date      => SYSTIMESTAMP,
        repeat_interval => 'FREQ=DAILY; BYHOUR=2',
        enabled         => TRUE,
        comments        => 'Daily refresh of sales summary materialized view'
    );
END;
/