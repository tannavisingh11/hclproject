-- run from sql/load:  sqlldr USER/PASS@DB control=FILE.ctl
OPTIONS (SKIP=1)
LOAD DATA
INFILE '../../data/clean/fact_employee.csv'
APPEND INTO TABLE fact_employee
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' TRAILING NULLCOLS
(employee_id,
 department_key,
 job_key,
 hire_date_key,
 salary,
 salary_band,
 salary_band_order,
 status)
