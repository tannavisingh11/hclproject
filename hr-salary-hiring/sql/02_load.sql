-- Load order matters (foreign keys):  dim_department -> dim_job -> dim_date -> fact_employee -> dq_issue_log
-- Option A (command line, from the project root):
--   cd sql/load
--   sqlldr USER/PASS@DB control=dim_department.ctl
--   sqlldr USER/PASS@DB control=dim_job.ctl
--   sqlldr USER/PASS@DB control=dim_date.ctl
--   sqlldr USER/PASS@DB control=fact_employee.ctl
--   sqlldr USER/PASS@DB control=dq_issue_log.ctl
-- Option B (SQL Developer): right-click table > Import Data > pick data/clean/<table>.csv
--   (header = yes; for dim_date set full_date format to YYYY-MM-DD). Same order as above.

-- Post-load row-count check (expected: 8, 33, 3287, 486, 9):
SELECT 'dim_department' t, COUNT(*) n FROM dim_department UNION ALL
SELECT 'dim_job',          COUNT(*)   FROM dim_job        UNION ALL
SELECT 'dim_date',         COUNT(*)   FROM dim_date       UNION ALL
SELECT 'fact_employee',    COUNT(*)   FROM fact_employee  UNION ALL
SELECT 'dq_issue_log',     COUNT(*)   FROM dq_issue_log;
