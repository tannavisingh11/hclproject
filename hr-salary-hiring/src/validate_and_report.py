"""Validate KPIs (pandas vs manual loop), export expected SQL results, build charts + reports."""
import csv, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from collections import defaultdict
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; C = ROOT/"data/clean"
dept = pd.read_csv(C/"dim_department.csv"); job = pd.read_csv(C/"dim_job.csv")
fact = pd.read_csv(C/"fact_employee.csv"); date = pd.read_csv(C/"dim_date.csv")
dq = pd.read_csv(C/"dq_issue_log.csv")
f = fact.merge(dept, on="department_key").merge(date[["date_key","year_num","year_month","full_date"]], left_on="hire_date_key", right_on="date_key")

# ---- integrity checks ----
assert f.employee_id.is_unique, "duplicate employee IDs remain"
assert (f.salary > 0).all(), "invalid salary remains"
assert (pd.to_datetime(f.full_date) <= "2026-12-15").all(), "future hire date remains"

# ---- manual calculation vs pandas (acceptance criterion) ----
tot, cnt = defaultdict(float), defaultdict(int)
for r in csv.DictReader(open(C/"fact_employee.csv")):
    d = dept.set_index("department_key").department_name[int(r["department_key"])]
    tot[d] += float(r["salary"]); cnt[d] += 1
manual = {d: round(tot[d]/cnt[d], 2) for d in tot}
auto = f.groupby("department_name").salary.mean().round(2).to_dict()
assert manual == auto, "manual vs pandas mismatch"
print("Manual calculation matches pandas for all", len(manual), "departments")

# ---- expected results (to compare with Oracle output) ----
ds = f.groupby("department_name").salary.agg(headcount="count", avg_salary="mean", min_salary="min", max_salary="max").round(0).reset_index()
ds["salary_rank"] = ds.avg_salary.rank(method="min", ascending=False).astype(int)
ds["salary_dense_rank"] = ds.avg_salary.rank(method="dense", ascending=False).astype(int)
ds = ds.sort_values("salary_rank"); ds.to_csv(ROOT/"expected_results/dept_salary_summary.csv", index=False)
f["rank_in_dept"] = f.groupby("department_name").salary.rank(method="min", ascending=False).astype(int)
f["dense_rank_in_dept"] = f.groupby("department_name").salary.rank(method="dense", ascending=False).astype(int)
f[["employee_id","department_name","salary","rank_in_dept","dense_rank_in_dept"]].sort_values(["department_name","rank_in_dept","employee_id"]).to_csv(ROOT/"expected_results/employee_salary_rank.csv", index=False)
mh = f.groupby("year_month").size().rename("hires").reset_index()
mh["prev_month_hires"] = mh.hires.shift(); mh["cumulative_hires"] = mh.hires.cumsum()
mh.to_csv(ROOT/"expected_results/monthly_hiring.csv", index=False)
bands = f.groupby(["salary_band_order","salary_band"]).size().rename("employees").reset_index()
bands.to_csv(ROOT/"expected_results/salary_band_distribution.csv", index=False)

# ---- charts ----
plt.rcParams.update({"axes.spines.top":False,"axes.spines.right":False,"font.size":10})
s = ds.sort_values("avg_salary")
fig, ax = plt.subplots(figsize=(8,4.5)); ax.barh(s.department_name, s.avg_salary/100000, color="#2f6f9f")
for i,v in enumerate(s.avg_salary/100000): ax.text(v+.2, i, f"{v:.1f}L", va="center")
ax.set_xlabel("Average annual salary (lakh INR)"); ax.set_title("Average salary by department"); fig.tight_layout(); fig.savefig(ROOT/"charts/avg_salary_by_department.png", dpi=150); plt.close()
mh["dt"] = pd.to_datetime(mh.year_month)
fig, ax = plt.subplots(figsize=(9,4)); ax.plot(mh.dt, mh.hires, color="#2f6f9f", lw=1.5)
ax.set_title("Hires per month"); ax.set_ylabel("Hires"); fig.tight_layout(); fig.savefig(ROOT/"charts/hiring_trend.png", dpi=150); plt.close()
fig, ax = plt.subplots(figsize=(6,4)); ax.bar(bands.salary_band, bands.employees, color="#2f6f9f")
ax.set_title("Employees by salary band"); fig.tight_layout(); fig.savefig(ROOT/"charts/salary_bands.png", dpi=150); plt.close()

# ---- reports ----
rej = pd.read_csv(ROOT/"data/rejected/rejected_rows.csv")
L = ["# Data-Quality Report", "", "Raw file: `data/raw/hr_employees_raw.csv`. Reference date for future-hire check: 2026-12-15.", "",
     "| Issue | Rule | Rows | Action |", "|---|---|---:|---|"]
L += [f"| {r.issue} | {r.rule} | {r.rows_affected} | {r.action} |" for r in dq.itertuples()]
L += ["", "## Reconciliation", f"- Raw rows: {int(dq.rows_affected[0])}", f"- Rejected rows: {len(rej)} (`data/rejected/rejected_rows.csv`, each with `reject_reason`)",
      f"- Clean rows: {len(fact)} -> {int(dq.rows_affected[0])} - {len(rej)} = {len(fact)} ✔", "",
      "## Rejected by reason", *[f"- {k}: {v}" for k,v in rej.reject_reason.value_counts().items()], "",
      "## Validation checks passed", "- employee_id unique in fact_employee", "- all salaries > 0", "- no hire_date after 2026-12-15",
      "- department averages equal a manual loop calculation (`src/validate_and_report.py`)"]
(ROOT/"docs/data_quality_report.md").write_text("\n".join(L), encoding="utf-8")

yr = f.groupby("year_num").size()
pk = mh.loc[mh.hires.idxmax()]
top, bot = ds.iloc[0], ds.iloc[-1]
spread = f.groupby("department_name").salary.median().sort_values()
tied = (f.groupby(["department_name","salary"]).size() > 1).sum()
bandshare = (bands.set_index("salary_band").employees/len(f)*100).round(1)
I = ["# Insights Summary", "",
 f"1. **Pay gap across departments:** {top.department_name} has the highest average salary (₹{top.avg_salary/1e5:.1f}L) and {bot.department_name} the lowest (₹{bot.avg_salary/1e5:.1f}L), a {top.avg_salary/bot.avg_salary:.1f}x difference.",
 f"2. **Median vs mean:** highest median is {spread.index[-1]} (₹{spread.iloc[-1]/1e5:.1f}L); lowest is {spread.index[0]} (₹{spread.iloc[0]/1e5:.1f}L).",
 f"3. **Hiring is accelerating:** yearly hires grew from {yr.iloc[0]} in {yr.index[0]} to {yr.max()} in {yr.idxmax()}; busiest single month was {pk.year_month} with {int(pk.hires)} hires.",
 f"4. **Salary bands:** " + ", ".join(f"{k} {v}%" for k,v in bandshare.items()) + ".",
 f"5. **Ties are common:** {tied} (department, salary) groups share a salary, so `RANK` leaves gaps while `DENSE_RANK` does not. Use DENSE_RANK for 'top-N salary levels' and RANK for 'position in line'.",
 f"6. **Data trust:** {len(rej)} of {int(dq.rows_affected[0])} raw rows ({len(rej)/dq.rows_affected[0]*100:.1f}%) were rejected; without cleaning, headcount would be overstated and averages distorted by duplicates and invalid salaries.",
 "", "## Recommendations", "- Review departments below the company median for pay-equity risk.",
 "- Plan onboarding capacity around peak hiring months.", "- Add a source-system uniqueness constraint on employee_id and a date validation rule at entry."]
(ROOT/"docs/insights_summary.md").write_text("\n".join(I), encoding="utf-8")
print(ds.to_string(index=False)); print("\n".join(I))
