# Problem Statement & KPI Definitions

## Problem statement
HR leadership of a ~500-person company needs one trusted view of **how pay differs across departments and how hiring has changed over time**. Today the HR extract is unreliable: duplicate employee IDs, inconsistent department names and date formats, missing/invalid salaries, and hire dates in the future. This project cleans the data (Python), models it as a star schema in Oracle, ranks departments and employees with SQL window functions, and publishes a Power BI dashboard.

## Business questions
1. Which departments pay the most/least on average, and how do they rank?
2. How are salaries distributed across salary bands, per department?
3. How has monthly/yearly hiring changed, and in which departments?
4. How reliable is the data (what was fixed or rejected, and why)?

## KPI definitions
| KPI | Definition | Grain / filter |
|---|---|---|
| Headcount | COUNT of distinct `employee_id` in clean data | all statuses |
| Average Salary | SUM(salary) / COUNT(employee_id), annual INR | per department |
| Median Salary | 50th percentile of salary | per department |
| Salary Rank | `RANK()` of department by Average Salary (gaps after ties) | department |
| Salary Dense Rank | `DENSE_RANK()` of the same (no gaps) | department |
| Rank in Dept | `RANK()` of employee salary within department | employee |
| Hires | COUNT of employees by hire month | month / year |
| MoM Change | Hires this month − hires previous month (`LAG`) | month |
| Cumulative Hires | Running total of Hires (`SUM() OVER`) | month |
| Salary Band | Below 6L, 6L-10L, 10L-15L, 15L-20L, 20L+ (lower bound inclusive) | employee |
| Rejected Row % | rejected rows / raw rows | pipeline |

## Cleaning rules
| Problem | Rule |
|---|---|
| Department spelled many ways | trim, lowercase, alias map (HR, R&D, Cust. Support), Title Case |
| Mixed date formats | parse ISO, DD/MM/YYYY, DD-Mon-YYYY → ISO |
| Salary as text ("1,250,000", "INR 1250000") | strip symbols/commas → number |
| Exact duplicate rows | keep first |
| Same `employee_id`, different values | keep row with latest `last_updated`; older is rejected |
| Future hire dates (after 2026-12-15) | quarantine to `data/rejected` |
| Missing / ≤ 0 salary | quarantine |
| Salary ties | keep; use RANK **and** DENSE_RANK deliberately |
