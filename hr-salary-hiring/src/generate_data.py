"""Generate a realistic, deliberately DIRTY HR dataset (INR, annual salary).
Injected problems: duplicate employee IDs (exact + conflicting), salary ties,
future hire dates, mixed date/salary formats, messy department names, missing/negative salary."""
import random, csv, datetime as dt
from pathlib import Path
random.seed(42)
ROOT = Path(__file__).resolve().parents[1]

DEPTS = {  # name: (titles, (min,max) salary, headcount)
 "Engineering": (["Software Engineer","Senior Software Engineer","QA Engineer","DevOps Engineer","Engineering Manager"], (700000,2400000), 120),
 "Sales": (["Sales Executive","Account Manager","Sales Manager","Business Development Rep"], (400000,1500000), 90),
 "Marketing": (["Marketing Executive","Content Strategist","SEO Specialist","Marketing Manager"], (400000,1400000), 50),
 "Finance": (["Accountant","Financial Analyst","Finance Manager","Auditor"], (500000,1800000), 45),
 "Human Resources": (["HR Executive","Recruiter","HR Business Partner","HR Manager"], (400000,1500000), 35),
 "Operations": (["Operations Associate","Logistics Coordinator","Operations Manager"], (350000,1300000), 70),
 "Customer Support": (["Support Associate","Support Team Lead","Customer Success Manager"], (300000,1000000), 60),
 "Research & Development": (["Research Scientist","ML Engineer","Data Scientist","R&D Manager"], (900000,2800000), 30),
}
VARIANTS = {"Human Resources":["HR","hr","H.R."], "Research & Development":["R&D","r&d"],
            "Customer Support":["Cust. Support","customer support"]}
YEARS = list(range(2018, 2027)); YW = [3,4,5,6,8,10,12,14,12]
LAST_DAY = dt.date(2026,12,10)

def rand_hire():
    y = random.choices(YEARS, YW)[0]
    a, b = dt.date(y,1,1), min(dt.date(y,12,31), LAST_DAY)
    return a + dt.timedelta(days=random.randint(0,(b-a).days))

rows, n = [], 0
for d,(titles,(lo,hi),hc) in DEPTS.items():
    for _ in range(hc):
        n += 1
        rows.append(dict(employee_id=f"E{n:04d}", first_name=random.choice(["Aarav","Priya","Rohan","Ananya","Vikram","Sneha","Karan","Meera","Arjun","Divya","Rahul","Neha","Aditya","Isha","Siddharth","Pooja"]),
            last_name=random.choice(["Sharma","Verma","Gupta","Singh","Patel","Reddy","Iyer","Khan","Joshi","Nair","Mehta","Das"]),
            department=d, job_title=random.choice(titles),
            hire_date=rand_hire(), salary=round(random.uniform(lo,hi)/25000)*25000,
            status=random.choices(["Active","Resigned"],[88,12])[0],
            last_updated=dt.date(2026,6,1)+dt.timedelta(days=random.randint(0,190))))

# ---- inject problems on the python objects ----
idx = random.sample(range(len(rows)), 30)
for i in idx[:8]:  rows[i]["hire_date"] = dt.date(2027, random.randint(1,12), random.randint(1,28))   # future hire dates
for i in idx[8:13]: rows[i]["salary"] = None                                                         # missing salary
rows[idx[13]]["salary"] = -450000                                                                    # invalid salary

def fmt(r):
    r = dict(r)
    d = r["department"]
    x = random.random()
    if x < .08 and d in VARIANTS: r["department"] = random.choice(VARIANTS[d])
    elif x < .14: r["department"] = d.upper()
    elif x < .20: r["department"] = "  " + d.lower() + " "
    x = random.random()
    h = r["hire_date"]
    r["hire_date"] = h.strftime("%d/%m/%Y") if x < .25 else h.strftime("%d-%b-%Y") if x < .35 else h.isoformat()
    s = r["salary"]
    if s is None: r["salary"] = ""
    else:
        x = random.random()
        r["salary"] = f"{s:,}" if x < .2 else f"INR {s}" if x < .25 else str(s)
    r["last_updated"] = r["last_updated"].isoformat()
    return r

out = [fmt(r) for r in rows]
# exact duplicates (same ID, same everything)
out += [dict(r) for r in random.sample(out, 10)]
# conflicting duplicates (same ID, different salary/dept, different last_updated)
for k, r in enumerate(random.sample(rows[40:], 6)):
    c = fmt(r); c["salary"] = str(int(r["salary"] or 500000) + random.choice([-100000,150000,200000]))
    c["department"] = random.choice(list(DEPTS))
    delta = dt.timedelta(days=30) * (1 if k < 3 else -1)       # 3 newer, 3 older
    c["last_updated"] = (r["last_updated"] + delta).isoformat()
    out.append(c)
random.shuffle(out)
with open(ROOT/"data/raw/hr_employees_raw.csv","w",newline="",encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
print("raw rows:", len(out))
