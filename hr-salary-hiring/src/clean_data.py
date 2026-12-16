"""Clean raw HR data -> star-schema CSVs + data-quality log + rejected rows."""
import pandas as pd, numpy as np
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT/"data/raw/hr_employees_raw.csv"
CLEAN, REJ = ROOT/"data/clean", ROOT/"data/rejected"
REF_DATE = pd.Timestamp("2026-12-15")   # "today": hires after this are future-dated

ALIASES = {"hr":"Human Resources","h.r.":"Human Resources","r&d":"Research & Development",
           "cust. support":"Customer Support"}
BANDS = [(0,600000,"Below 6L"),(600000,1000000,"6L-10L"),(1000000,1500000,"10L-15L"),
         (1500000,2000000,"15L-20L"),(2000000,float("inf"),"20L+")]
log = []
def note(issue, rule, n, action): log.append(dict(issue=issue, rule=rule, rows_affected=int(n), action=action))

def norm_dept(s):
    k = " ".join(str(s).split()).lower()
    return ALIASES.get(k, " ".join(w.capitalize() if w != "&" else w for w in k.split()))

def parse_date(s):
    for f in ("%Y-%m-%d","%d/%m/%Y","%d-%b-%Y"):
        try: return pd.to_datetime(s, format=f)
        except (ValueError, TypeError): pass
    return pd.NaT

def parse_salary(s):
    t = str(s).upper().replace("INR","").replace("₹","").replace(",","").strip()
    try: return float(t)
    except ValueError: return np.nan

df = pd.read_csv(RAW, dtype=str, keep_default_na=False)
note("Raw rows loaded","-",len(df),"info")

# 1. standardise
before = df["department"].copy()
df["department"] = df["department"].map(norm_dept)
note("Inconsistent department names (case, spaces, abbreviations)","trim+lowercase+alias map (HR, R&D, Cust. Support)",(before != df["department"]).sum(),"standardised")
raw_dates = df["hire_date"].copy()
df["hire_date"] = df["hire_date"].map(parse_date)
note("Mixed hire_date formats","parse ISO, DD/MM/YYYY, DD-Mon-YYYY",(~raw_dates.str.match(r"^\d{4}-\d{2}-\d{2}$")).sum(),"converted to ISO")
df["salary"] = df["salary"].map(parse_salary)
df["last_updated"] = pd.to_datetime(df["last_updated"])
for c in ("employee_id","first_name","last_name","job_title","status"): df[c] = df[c].str.strip()

rejected = []
def reject(mask, reason):
    r = df[mask].copy(); r["reject_reason"] = reason; rejected.append(r)
    return df[~mask]

# 2. exact duplicates
exact = df.duplicated(keep="first")
note("Exact duplicate rows (same employee_id and values)","drop repeats, keep first",exact.sum(),"dropped")
df = reject(exact, "exact duplicate row")

# 3. conflicting duplicate IDs
dup_ids = df["employee_id"].duplicated(keep=False)
n_ids = df.loc[dup_ids,"employee_id"].nunique()
df = df.sort_values(["employee_id","last_updated"], ascending=[True,False], kind="stable")
loser = df["employee_id"].duplicated(keep="first")
note("Duplicate employee_id with conflicting values","keep record with latest last_updated",loser.sum(),f"older version rejected ({n_ids} IDs affected)")
df = reject(loser, "superseded duplicate employee_id (older last_updated)")

# 4. future hire dates
fut = df["hire_date"] > REF_DATE
note("Future hire dates (> 2026-12-15)","hire_date must be <= reference date",fut.sum(),"quarantined (not hired yet / entry error)")
df = reject(fut, "future hire_date")

# 5. salary validity
bad = df["salary"].isna() | (df["salary"] <= 0)
note("Missing or non-positive salary","salary must be > 0",bad.sum(),"quarantined")
df = reject(bad, "missing or invalid salary")

# 6. salary ties (informational; kept)
ties = df.groupby(["department","salary"]).size()
note("Salary ties inside a department","kept; ranking uses RANK vs DENSE_RANK on purpose",(ties[ties>1]).sum(),"documented, handled in SQL ranking")
note("Clean rows loaded to warehouse","-",len(df),"info")

# ---- build star schema ----
df = df.sort_values("employee_id").reset_index(drop=True)
dim_dept = pd.DataFrame({"department_key": range(1, df["department"].nunique()+1),
                         "department_name": sorted(df["department"].unique())})
dkey = dict(zip(dim_dept.department_name, dim_dept.department_key))
jobs = df[["department","job_title"]].drop_duplicates().sort_values(["department","job_title"]).reset_index(drop=True)
jobs["job_key"] = range(1, len(jobs)+1); jobs["department_key"] = jobs["department"].map(dkey)
dim_job = jobs[["job_key","job_title","department_key"]]
jkey = {(r.department, r.job_title): r.job_key for r in jobs.itertuples()}

dates = pd.date_range("2018-01-01","2026-12-31")
dim_date = pd.DataFrame({"date_key": dates.strftime("%Y%m%d").astype(int), "full_date": dates.strftime("%Y-%m-%d"),
    "year_num": dates.year, "quarter_num": dates.quarter, "month_num": dates.month,
    "month_name": dates.strftime("%b"), "year_month": dates.strftime("%Y-%m")})

def band(s):
    for i,(lo,hi,l) in enumerate(BANDS,1):
        if lo <= s < hi: return l, i
fact = pd.DataFrame({
  "employee_id": df.employee_id,
  "department_key": df.department.map(dkey),
  "job_key": [jkey[(d,j)] for d,j in zip(df.department, df.job_title)],
  "hire_date_key": df.hire_date.dt.strftime("%Y%m%d").astype(int),
  "salary": df.salary.astype(int),
  "salary_band": [band(s)[0] for s in df.salary],
  "salary_band_order": [band(s)[1] for s in df.salary],
  "status": df.status})
for name, t in [("dim_department",dim_dept),("dim_job",dim_job),("dim_date",dim_date),("fact_employee",fact)]:
    t.to_csv(CLEAN/f"{name}.csv", index=False)
pd.DataFrame(log).to_csv(CLEAN/"dq_issue_log.csv", index=False)
rej = pd.concat(rejected)
for c in ("hire_date","last_updated"): rej[c] = pd.to_datetime(rej[c]).dt.strftime("%Y-%m-%d")
rej.to_csv(REJ/"rejected_rows.csv", index=False)
print(pd.DataFrame(log).to_string(index=False))
