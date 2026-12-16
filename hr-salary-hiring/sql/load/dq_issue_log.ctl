-- run from sql/load:  sqlldr USER/PASS@DB control=FILE.ctl
OPTIONS (SKIP=1)
LOAD DATA
INFILE '../../data/clean/dq_issue_log.csv'
APPEND INTO TABLE dq_issue_log
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' TRAILING NULLCOLS
(issue,
 rule,
 rows_affected,
 action)
