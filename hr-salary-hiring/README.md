# Salary & Hiring Trends by Department (HR Analytics)

End-to-end data project: **Python cleaning → Oracle star schema & SQL ranking → Power BI dashboard**.

## Results at a glance
- 516 raw rows → **486 clean**, 30 rejected (duplicates, future hire dates, invalid salary), all documented.
- Department ranking with `RANK` and `DENSE_RANK`; salary ties handled explicitly.
- Department averages verified against a manual calculation (`src/validate_and_report.py`).
- SQL results validated against independent pandas results (`expected_results/`).

![avg salary](charts/avg_salary_by_department.png)
![hiring](charts/hiring_trend.png)

## Star schema
`FACT_EMPLOYEE` → `DIM_DEPARTMENT`, `DIM_JOB`, `DIM_DATE` (see `docs/star_schema.svg`).
```mermaid
erDiagram
  DIM_DEPARTMENT ||--o{ FACT_EMPLOYEE : department_key
  DIM_JOB ||--o{ FACT_EMPLOYEE : job_key
  DIM_DATE ||--o{ FACT_EMPLOYEE : hire_date_key
  DIM_DEPARTMENT ||--o{ DIM_JOB : department_key
```

## How to run
```bash
pip install -r requirements.txt
bash run_all.sh                      # Python pipeline (about 5 seconds)
```
Oracle: run `sql/01_ddl.sql`, load with `sql/load/*.ctl` (SQL*Loader) or SQL Developer Import (see `sql/02_load.sql`), then `sql/03_views.sql` and `sql/04_queries.sql`.
Power BI: follow `powerbi/POWERBI_BUILD_GUIDE.md` and save the `.pbix` in `powerbi/`.
To use your own HR file, replace `data/raw/hr_employees_raw.csv` (columns: employee_id, first_name, last_name, department, job_title, hire_date, salary, status, last_updated) and skip `generate_data.py`.

## Repository layout
```
data/raw | data/clean | data/rejected   inputs, star-schema CSVs, quarantined rows
src/                                    generate_data.py, clean_data.py, validate_and_report.py
sql/                                    01_ddl, 02_load (+load/*.ctl), 03_views, 04_queries
powerbi/                                build guide + (your) .pbix
docs/                                   problem statement/KPIs, star schema, DQ report, insights, demo script
expected_results/ charts/               verification CSVs, PNG charts
```

## Publish to GitHub
```bash
git init && git add . && git commit -m "HR salary and hiring trends project"
git branch -M main
git remote add origin https://github.com/<you>/hr-salary-hiring.git
git push -u origin main
```
## Data note
The dataset is synthetic (seeded, reproducible) with deliberately injected quality problems. No real employee data.
