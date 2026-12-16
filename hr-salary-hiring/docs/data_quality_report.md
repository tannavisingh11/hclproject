# Data-Quality Report

Raw file: `data/raw/hr_employees_raw.csv`. Reference date for future-hire check: 2026-12-15.

| Issue | Rule | Rows | Action |
|---|---|---:|---|
| Raw rows loaded | - | 516 | info |
| Inconsistent department names (case, spaces, abbreviations) | trim+lowercase+alias map (HR, R&D, Cust. Support) | 84 | standardised |
| Mixed hire_date formats | parse ISO, DD/MM/YYYY, DD-Mon-YYYY | 175 | converted to ISO |
| Exact duplicate rows (same employee_id and values) | drop repeats, keep first | 10 | dropped |
| Duplicate employee_id with conflicting values | keep record with latest last_updated | 6 | older version rejected (6 IDs affected) |
| Future hire dates (> 2026-12-15) | hire_date must be <= reference date | 8 | quarantined (not hired yet / entry error) |
| Missing or non-positive salary | salary must be > 0 | 6 | quarantined |
| Salary ties inside a department | kept; ranking uses RANK vs DENSE_RANK on purpose | 347 | documented, handled in SQL ranking |
| Clean rows loaded to warehouse | - | 486 | info |

## Reconciliation
- Raw rows: 516
- Rejected rows: 30 (`data/rejected/rejected_rows.csv`, each with `reject_reason`)
- Clean rows: 486 -> 516 - 30 = 486 ✔

## Rejected by reason
- exact duplicate row: 10
- future hire_date: 8
- superseded duplicate employee_id (older last_updated): 6
- missing or invalid salary: 6

## Validation checks passed
- employee_id unique in fact_employee
- all salaries > 0
- no hire_date after 2026-12-15
- department averages equal a manual loop calculation (`src/validate_and_report.py`)