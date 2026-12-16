# Demo Video Script (≈5 min) — record with OBS / Windows Game Bar / Loom
1. **0:00 Problem** (30s): show `problem_statement_and_kpis.md`; name the 3 data issues.
2. **0:30 Dirty data** (30s): open `data/raw/hr_employees_raw.csv`; point at duplicate IDs, 2027 dates, "HR"/"hr".
3. **1:00 Python** (60s): run `bash run_all.sh`; show printed data-quality table.
4. **2:00 Oracle** (75s): run `01_ddl.sql`, load, then Q2 (RANK vs DENSE_RANK) and Q4 (ties), Q6 (hiring trend), Q9 (manual check).
5. **3:15 Power BI** (90s): overview → slicers → drill year→month → drill-through → data-quality page.
6. **4:45 Insights** (15s): read 2–3 points from `insights_summary.md`. Close with GitHub link.
