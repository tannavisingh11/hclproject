# Insights Summary

1. **Pay gap across departments:** Research & Development has the highest average salary (₹18.4L) and Customer Support the lowest (₹6.8L), a 2.7x difference.
2. **Median vs mean:** highest median is Research & Development (₹18.8L); lowest is Customer Support (₹6.9L).
3. **Hiring is accelerating:** yearly hires grew from 11 in 2018 to 99 in 2025; busiest single month was 2025-07 with 13 hires.
4. **Salary bands:** Below 6L 15.2%, 6L-10L 33.5%, 10L-15L 33.7%, 15L-20L 8.6%, 20L+ 8.8%.
5. **Ties are common:** 126 (department, salary) groups share a salary, so `RANK` leaves gaps while `DENSE_RANK` does not. Use DENSE_RANK for 'top-N salary levels' and RANK for 'position in line'.
6. **Data trust:** 30 of 516 raw rows (5.8%) were rejected; without cleaning, headcount would be overstated and averages distorted by duplicates and invalid salaries.

## Recommendations
- Review departments below the company median for pay-equity risk.
- Plan onboarding capacity around peak hiring months.
- Add a source-system uniqueness constraint on employee_id and a date validation rule at entry.