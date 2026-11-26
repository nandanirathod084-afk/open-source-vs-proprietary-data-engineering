# Open-Source vs Proprietary Data Engineering Stack

**Subject:** Data Engineering · **Programme:** M.Sc. IT (Artificial Intelligence), Semester 1
**Group:** Damn-duo (Group No. 12) · **Enrolment Nos.:** 26PG100127, 26PG100097
**Students / Faculty:** `[Student Name 1]`, `[Student Name 2]` / `[Faculty Name]`

## 1. What is this project?
A Data Engineering Tiny Project that compares two technology stacks for a **College Student
Academic Data Management System**:

| | Stack A – Open-Source | Stack B – Proprietary |
|---|---|---|
| Tools | Python, Pandas, SQLite (PostgreSQL-ready), Apache Airflow (architecture only), Metabase (option) | Azure Data Factory, Azure SQL Database, Power BI |
| Status in this repo | **Implemented and executed locally** (Python + Pandas + SQLite) | **Simulated locally in Python** |

> ⚠️ **Honesty note:** No Azure service was deployed, used or tested. Stack B is a local Python
> simulation that mimics the *design* of the Azure pipeline (batch copy, staging, batched loading,
> an assumed per-batch latency). Timings are **local prototype benchmarks**, and all costs are
> **editable assumptions** – they are not official vendor prices or real expenses.

## 2. Features
- Synthetic dataset generator (1,000+ records, Indian names, 5 departments, deliberate data errors)
- Data cleaning (missing values, duplicates, invalid values, standard department names, data types)
- Analytics (averages, top students, attendance < 75 %, department / semester results)
- SQLite storage with two tables and 5 demonstration SQL queries
- Cost model with editable assumptions (monthly + yearly + multi-year)
- Performance test for 1,000 / 5,000 / 10,000 / 50,000 records
- 6 graphs, 3 architecture diagrams, 12 executable test cases
- Streamlit dashboard with 9 sections

## 3. Folder structure
```
open_source_vs_proprietary/
├── app.py                  Streamlit dashboard
├── main.py                 runs the whole pipeline
├── requirements.txt
├── README.md
├── data/raw/student_data.csv
├── data/processed/cleaned_student_data.csv
├── database/student_database.db
├── modules/                data_generator, data_cleaning, data_processing, database_manager,
│                           cost_comparison, performance_testing, charts, report_graphs,
│                           diagram_generator
├── tests/test_project.py
├── results/                CSV results, graphs/, test_results.csv, run_log.txt
├── diagrams/               3 architecture PNG files
└── docs/                   report, presentation, GitHub guide
```

## 4. Installation (Windows, VS Code, PowerShell)
Install Python 3.10 or newer from python.org (tick **"Add Python to PATH"**). Then:
```powershell
cd path\to\open_source_vs_proprietary
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```
If PowerShell blocks activation, run once:
`Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned`

## 5. Execution
```powershell
python main.py            # full pipeline (under one minute)
python main.py --quick    # faster: one benchmark repeat
python -m pytest tests -v # run the 12 test cases
python tests/test_project.py   # prints the Pass/Fail testing table
streamlit run app.py      # opens http://localhost:8501
```
`streamlit run app.py` also builds the data automatically on first run if `main.py` was not executed.

## 6. Dashboard sections
1 Project Overview · 2 Dataset Preview (filters + CSV download) · 3 Data Cleaning Results ·
4 Student Analytics (+ SQL runner) · 5 Open-Source vs Proprietary · 6 Cost Analysis (editable assumptions) ·
7 Performance Analysis · 8 Charts · 9 Final Recommendation

## 7. Cost model assumptions
All numbers are in `modules/cost_comparison.py` (`DEFAULT_ASSUMPTIONS`, `COMMON_WORKLOAD`).
They are illustrative planning values. Before any real decision, replace them using the vendor's
official pricing page / calculator and record the **source and date**.

## 8. Limitations
Synthetic data · SQLite instead of PostgreSQL · Airflow, Metabase, Azure services and Power BI are
architecture-level only · timings depend on your computer · qualitative 1–5 scores are team judgement.

## 9. Upload to GitHub
See `docs/GITHUB_UPLOAD_GUIDE.md`.

## 10. Troubleshooting
| Problem | Fix |
|---|---|
| `streamlit` not recognised | Activate the venv, then `pip install -r requirements.txt` |
| Port already in use | `streamlit run app.py --server.port 8502` |
| `ModuleNotFoundError: modules` | Run commands from inside the project folder |
