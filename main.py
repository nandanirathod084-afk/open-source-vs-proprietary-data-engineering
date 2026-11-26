"""
main.py - runs the COMPLETE project pipeline.

    python main.py            full run (all performance sizes, 3 repeats)
    python main.py --quick    faster run (1 repeat per size)

Creates: data/raw, data/processed, database, results (CSV + graphs), diagrams.
"""
import argparse
import json
import os
import sys
import time

import pandas as pd

BASE = os.path.dirname(os.path.abspath(__file__))
os.chdir(BASE)
sys.path.insert(0, BASE)

from modules.data_generator import generate_student_data, save_raw_dataset, get_column_descriptions
from modules.data_cleaning import clean_data, save_cleaned_dataset, detect_missing_values
from modules.data_processing import (overall_metrics, top_students, low_attendance_students,
                                     department_results, semester_results)
from modules.database_manager import DatabaseManager
from modules.cost_comparison import (estimate_costs, total_costs, build_comparison_table,
                                     break_even_note)
from modules.performance_testing import run_performance_tests, DATASET_SIZES
from modules.report_graphs import make_all_graphs
from modules.diagram_generator import draw_all


def step(msg):
    print(f"\n=== {msg} ===")


def run_pipeline(quick=False, run_tests=True):
    t0 = time.time()
    for folder in ["data/raw", "data/processed", "database", "results/graphs", "diagrams"]:
        os.makedirs(folder, exist_ok=True)

    step("Module 1: generating synthetic dataset")
    raw = generate_student_data(1000, seed=42)
    save_raw_dataset(raw, "data/raw/student_data.csv")
    print(f"Raw dataset saved: {raw.shape[0]} rows x {raw.shape[1]} columns")
    missing_raw = detect_missing_values(raw)
    print("Duplicate rows in raw data:", int(raw.duplicated().sum()))

    step("Module 2: cleaning")
    cleaned, report = clean_data(raw)
    save_cleaned_dataset(cleaned, "data/processed/cleaned_student_data.csv")
    print(json.dumps(report, indent=2))
    with open("results/cleaning_report.json", "w") as f:
        json.dump(report, f, indent=2)
    missing_raw.to_csv("results/missing_values_raw.csv")

    step("Module 3: processing")
    metrics = overall_metrics(cleaned)
    print(metrics)
    dept, sem = department_results(cleaned), semester_results(cleaned)
    top_students(cleaned, 10).to_csv("results/top_students.csv", index=False)
    low_attendance_students(cleaned).to_csv("results/low_attendance_students.csv", index=False)
    dept.to_csv("results/department_results.csv", index=False)
    sem.to_csv("results/semester_results.csv", index=False)
    print(dept.to_string(index=False))
    print(sem.to_string(index=False))

    step("Module 4: storing in SQLite and running SQL queries")
    db = DatabaseManager("database/student_database.db")
    db.create_tables()
    n = db.insert_dataframe(cleaned)
    print(f"{n} records inserted; students table rows = {db.count_rows('students')}")
    for name, result in db.run_all_demo_queries().items():
        print(f"\n-- {name} ({len(result)} rows)")
        print(result.head(5).to_string(index=False))
    db.close()

    step("Module 6: performance testing (local prototype benchmark)")
    perf = run_performance_tests(DATASET_SIZES, repeats=1 if quick else 3)
    perf.to_csv("results/performance_results.csv", index=False)
    print(perf[["Records", "Stack", "Ingestion_s", "Cleaning_s", "Storage_s",
                "Analytics_s", "Simulated_Latency_s", "Total_Time_s"]].to_string(index=False))

    step("Modules 5 and 7: cost estimation and comparison")
    cost_df = estimate_costs()
    totals = total_costs(cost_df)
    comparison = build_comparison_table(totals, perf)
    cost_df.to_csv("results/cost_breakdown.csv", index=False)
    totals.to_csv("results/cost_totals.csv", index=False)
    comparison.to_csv("results/comparison_results.csv", index=False)
    print(totals.to_string(index=False))
    print(break_even_note(totals))

    step("Graphs and diagrams")
    for p in make_all_graphs(cleaned, dept, sem, cost_df, totals, perf):
        print("saved", p)
    for p in draw_all("diagrams"):
        print("saved", p)
    get_column_descriptions().to_csv("results/column_descriptions.csv", index=False)

    if run_tests:
        step("Tests")
        sys.path.insert(0, os.path.join(BASE, "tests"))
        from tests.test_project import run_all_tests
        table = run_all_tests()
        table.to_csv("results/test_results.csv", index=False)
        print(table[["Test Case", "Status"]].to_string(index=False))
        print(f"{(table['Status'] == 'Pass').sum()} / {len(table)} tests passed")

    print(f"\nDONE in {time.time() - t0:.1f} seconds. Start the dashboard with: streamlit run app.py")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--quick", action="store_true", help="1 repeat per performance size")
    parser.add_argument("--skip-tests", action="store_true", help="do not run the test suite")
    args = parser.parse_args()
    try:
        run_pipeline(quick=args.quick, run_tests=not args.skip_tests)
    except Exception as exc:
        print(f"\nERROR: {type(exc).__name__}: {exc}")
        sys.exit(1)
