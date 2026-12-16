#!/usr/bin/env bash
set -e
python3 src/generate_data.py        # creates data/raw/hr_employees_raw.csv (dirty)
python3 src/clean_data.py           # clean star-schema CSVs + rejected rows + DQ log
python3 src/validate_and_report.py  # checks, expected results, charts, reports
