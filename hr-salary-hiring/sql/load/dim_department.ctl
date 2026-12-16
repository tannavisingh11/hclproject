-- run from sql/load:  sqlldr USER/PASS@DB control=FILE.ctl
OPTIONS (SKIP=1)
LOAD DATA
INFILE '../../data/clean/dim_department.csv'
APPEND INTO TABLE dim_department
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' TRAILING NULLCOLS
(department_key,
 department_name)
