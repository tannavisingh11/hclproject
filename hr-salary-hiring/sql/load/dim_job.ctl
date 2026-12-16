-- run from sql/load:  sqlldr USER/PASS@DB control=FILE.ctl
OPTIONS (SKIP=1)
LOAD DATA
INFILE '../../data/clean/dim_job.csv'
APPEND INTO TABLE dim_job
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' TRAILING NULLCOLS
(job_key,
 job_title,
 department_key)
