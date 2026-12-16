-- Reusable views (Power BI can import these directly from Oracle)
CREATE OR REPLACE VIEW vw_employee_detail AS
SELECT f.employee_id, d.department_name, j.job_title, dt.full_date AS hire_date,
       dt.year_num AS hire_year, dt.quarter_num AS hire_quarter, dt.month_num AS hire_month,
       dt.month_name AS hire_month_name, dt.year_month,
       f.salary, f.salary_band, f.salary_band_order, f.status
FROM fact_employee f
JOIN dim_department d ON d.department_key = f.department_key
JOIN dim_job j        ON j.job_key = f.job_key
JOIN dim_date dt      ON dt.date_key = f.hire_date_key;

CREATE OR REPLACE VIEW vw_dept_salary_summary AS
SELECT department_name,
       COUNT(*)              AS headcount,
       ROUND(AVG(salary))    AS avg_salary,
       MIN(salary)           AS min_salary,
       MAX(salary)           AS max_salary,
       RANK()       OVER (ORDER BY AVG(salary) DESC) AS salary_rank,
       DENSE_RANK() OVER (ORDER BY AVG(salary) DESC) AS salary_dense_rank
FROM vw_employee_detail
GROUP BY department_name;

CREATE OR REPLACE VIEW vw_employee_salary_rank AS
SELECT employee_id, department_name, job_title, salary,
       RANK()       OVER (PARTITION BY department_name ORDER BY salary DESC) AS rank_in_dept,
       DENSE_RANK() OVER (PARTITION BY department_name ORDER BY salary DESC) AS dense_rank_in_dept,
       ROW_NUMBER() OVER (PARTITION BY department_name ORDER BY salary DESC, employee_id) AS row_num_in_dept
FROM vw_employee_detail;

CREATE OR REPLACE VIEW vw_monthly_hiring AS
SELECT year_month,
       COUNT(*)                                         AS hires,
       LAG(COUNT(*)) OVER (ORDER BY year_month)         AS prev_month_hires,
       SUM(COUNT(*)) OVER (ORDER BY year_month)         AS cumulative_hires
FROM vw_employee_detail
GROUP BY year_month;

CREATE OR REPLACE VIEW vw_salary_band_by_dept AS
SELECT department_name, salary_band, salary_band_order, COUNT(*) AS employees
FROM vw_employee_detail
GROUP BY department_name, salary_band, salary_band_order;
