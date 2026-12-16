-- run from sql/load:  sqlldr USER/PASS@DB control=FILE.ctl
OPTIONS (SKIP=1)
LOAD DATA
INFILE '../../data/clean/dim_date.csv'
APPEND INTO TABLE dim_date
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' TRAILING NULLCOLS
(date_key,
 full_date DATE "YYYY-MM-DD",
 year_num,
 quarter_num,
 month_num,
 month_name,
 year_month)
