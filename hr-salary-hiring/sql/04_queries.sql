-- ===== Q1. Average salary per department (the KPI to verify manually) =====
SELECT department_name, COUNT(*) AS headcount, ROUND(AVG(salary)) AS avg_salary
FROM vw_employee_detail
GROUP BY department_name
ORDER BY avg_salary DESC;

-- ===== Q2. Department salary ranking: RANK vs DENSE_RANK =====
SELECT * FROM vw_dept_salary_summary ORDER BY salary_rank;

-- ===== Q3. Top 3 salary LEVELS per department (DENSE_RANK keeps ties together) =====
SELECT department_name, employee_id, salary, dense_rank_in_dept
FROM vw_employee_salary_rank
WHERE dense_rank_in_dept <= 3
ORDER BY department_name, dense_rank_in_dept, employee_id;

-- ===== Q4. Where RANK and DENSE_RANK differ (proof that ties are handled) =====
SELECT department_name, employee_id, salary, rank_in_dept, dense_rank_in_dept
FROM vw_employee_salary_rank
WHERE rank_in_dept <> dense_rank_in_dept
ORDER BY department_name, salary DESC, employee_id;

-- ===== Q5. Salary ties report =====
SELECT department_name, salary, COUNT(*) AS employees_with_same_salary
FROM vw_employee_detail
GROUP BY department_name, salary
HAVING COUNT(*) > 1
ORDER BY employees_with_same_salary DESC, department_name, salary DESC;

-- ===== Q6. Monthly hiring trend with month-over-month change and running total =====
SELECT year_month, hires, prev_month_hires, hires - prev_month_hires AS mom_change, cumulative_hires
FROM vw_monthly_hiring
ORDER BY year_month;

-- ===== Q7. Hires per year per department =====
SELECT hire_year, department_name, COUNT(*) AS hires
FROM vw_employee_detail
GROUP BY hire_year, department_name
ORDER BY hire_year, department_name;

-- ===== Q8. Salary band distribution by department =====
SELECT department_name, salary_band, employees
FROM vw_salary_band_by_dept
ORDER BY department_name, salary_band_order;

-- ===== Q9. Manual-calculation check: SUM / COUNT must equal AVG =====
SELECT department_name, SUM(salary) AS total_salary, COUNT(*) AS n,
       ROUND(SUM(salary)/COUNT(*)) AS manual_avg, ROUND(AVG(salary)) AS avg_fn,
       CASE WHEN ROUND(SUM(salary)/COUNT(*)) = ROUND(AVG(salary)) THEN 'OK' ELSE 'MISMATCH' END AS check_result
FROM vw_employee_detail
GROUP BY department_name;

-- ===== Q10. Data-quality guards (all must return 0 rows) =====
SELECT employee_id, COUNT(*) FROM fact_employee GROUP BY employee_id HAVING COUNT(*) > 1;   -- duplicate IDs
SELECT employee_id FROM vw_employee_detail WHERE hire_date > DATE '2026-12-15';               -- future hires
SELECT employee_id FROM fact_employee WHERE salary <= 0;                                      -- invalid salary
