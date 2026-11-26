"""
Test suite (10 test cases).

Run with pytest:     python -m pytest tests -v
Run as a script:     python tests/test_project.py     (prints the testing table
                                                        and saves results/test_results.csv)
Every 'Actual Output' is produced by really running the project code.
"""
import os
import sys

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modules.data_generator import generate_student_data
from modules.data_cleaning import clean_data, detect_missing_values, standardize_department
from modules.data_processing import top_students, low_attendance_students, department_results
from modules.database_manager import DatabaseManager, SQL_QUERIES
from modules.cost_comparison import (estimate_costs, total_costs, get_default_assumptions,
                                     get_default_workload)
from modules.performance_testing import run_performance_tests


# Each test returns (input_description, expected_output, actual_output, passed)
def t_dataset_generation():
    df = generate_student_data(1000, seed=1)
    ok = (len(df) == 1000 and df["Marks"].dropna().between(-5, 150).all()
          and set(df["Department"].dropna().str.strip().str.lower()) != set())
    return "generate_student_data(1000)", "1000 rows, 8 columns", \
        f"{len(df)} rows, {df.shape[1]} columns", ok and df.shape[1] == 8


def t_missing_detection():
    df = pd.DataFrame({"A": [1, None, 3], "B": ["x", "y", None]})
    out = detect_missing_values(df)
    got = (int(out.loc["A", "Missing_Count"]), int(out.loc["B", "Missing_Count"]))
    return "3-row table with 1 missing in A and 1 in B", "A=1, B=1", f"A={got[0]}, B={got[1]}", got == (1, 1)


def t_duplicate_removal():
    raw = generate_student_data(500, seed=2)
    exact_dups = int(raw.duplicated().sum())
    cleaned, rep = clean_data(raw)
    ok = exact_dups > 0 and not cleaned.duplicated().any() and rep["duplicates_removed"] >= exact_dups
    return f"500 raw rows containing {exact_dups} exact duplicates", "No duplicate rows remain", \
        f"{rep['duplicates_removed']} removed, {int(cleaned.duplicated().sum())} left", ok


def t_data_cleaning():
    raw = pd.DataFrame({
        "Student_ID": ["S1", "S2", "S3"], "Student_Name": ["asha patel", "ravi shah", "neha joshi"],
        "Department": [" it ", "Comp Sci", "A.I."], "Semester": ["1", "2", "3"],
        "Subject": ["DB", "Algo", "ML"], "Marks": [150, 70, 80], "Attendance": [90, 120, 85],
        "Academic_Year": ["2024-25"] * 3})
    cleaned, rep = clean_data(raw)
    depts = sorted(cleaned["Department"].tolist())
    names = sorted(cleaned["Student_Name"].tolist())
    # S1 has invalid marks (150) -> unusable row dropped; S2 attendance 120 -> invalid -> filled
    ok = (depts == ["AI", "Computer Science"] and names == ["Neha Joshi", "Ravi Shah"]
          and rep["invalid_marks"] == 1 and rep["invalid_attendance"] == 1
          and cleaned["Attendance"].between(0, 100).all()
          and str(cleaned["Semester"].dtype) == "int64")
    return ("3 rows: marks=150, attendance=120, messy department names, text semesters",
            "Row with marks=150 dropped; attendance 120 replaced; departments standardised; "
            "names title-cased; Semester=int",
            f"rows={len(cleaned)}, departments={depts}, invalid marks={rep['invalid_marks']}, "
            f"invalid attendance={rep['invalid_attendance']}, Semester dtype={cleaned['Semester'].dtype}", ok)


def t_department_standardisation():
    got = [standardize_department(x) for x in ["it", "Comp Sci", "ARTIFICIAL INTELLIGENCE", "xyz"]]
    exp = ["IT", "Computer Science", "AI", None]
    return "['it','Comp Sci','ARTIFICIAL INTELLIGENCE','xyz']", str(exp), str(got), got == exp


def t_database_insertion():
    cleaned, _ = clean_data(generate_student_data(1000, seed=3))
    db = DatabaseManager(":memory:")
    db.create_tables()
    inserted = db.insert_dataframe(cleaned)
    n = db.count_rows("academic_records")
    s = db.count_rows("students")
    db.close()
    return f"{len(cleaned)} cleaned rows", f"{len(cleaned)} rows in academic_records", \
        f"{n} records, {s} students (inserted={inserted})", n == len(cleaned) == inserted and s > 0


def t_sql_queries():
    cleaned, _ = clean_data(generate_student_data(1000, seed=4))
    db = DatabaseManager(":memory:")
    db.create_tables()
    db.insert_dataframe(cleaned)
    sql_dept = db.run_query(SQL_QUERIES["Department-wise average marks"])
    pandas_dept = department_results(cleaned).set_index("Department")["Average_Marks"]
    match = all(abs(r.avg_marks - pandas_dept[r.department]) < 0.02 for r in sql_dept.itertuples())
    top = db.run_query(SQL_QUERIES["Top 10 students by average marks"])
    db.close()
    return "5 demo SQL queries on 1000-row database", \
        "5 departments; SQL result equals Pandas result; 10 top students", \
        f"{len(sql_dept)} departments, match={match}, top rows={len(top)}", \
        len(sql_dept) == 5 and match and len(top) == 10


def t_cost_calculation():
    a = get_default_assumptions()
    w = get_default_workload()
    df = estimate_costs(a, w)
    tot = total_costs(df, w).set_index("Stack")
    # manual calculation for Open-Source stack
    o = a["Open-Source"]
    manual = (o["licensing_per_user"] * w["dashboard_users"] + o["server_vm_per_month"]
              + o["storage_per_gb"] * w["storage_gb"] + o["admin_hours_per_month"] * o["admin_hourly_rate"]
              + o["support_per_month"] + o["per_pipeline_run"] * w["pipeline_runs_per_month"])
    got = tot.loc["Open-Source", "Monthly_USD"]
    # changing an assumption must change the result
    a["Open-Source"]["server_vm_per_month"] += 100
    changed = total_costs(estimate_costs(a, w), w).set_index("Stack").loc["Open-Source", "Monthly_USD"]
    ok = abs(got - manual) < 0.01 and abs(changed - got - 100) < 0.01
    return "Default assumptions, then server cost +$100", \
        f"Monthly = ${manual:.2f}; after change = ${manual + 100:.2f}", \
        f"Monthly = ${got:.2f}; after change = ${changed:.2f}", ok


def t_negative_cost_rejected():
    a = get_default_assumptions()
    a["Proprietary"]["support_per_month"] = -5
    try:
        estimate_costs(a)
        return "Negative support cost", "ValueError raised", "No error", False
    except ValueError as e:
        return "Negative support cost", "ValueError raised", f"ValueError: {e}", True


def t_performance_comparison():
    perf = run_performance_tests([1000, 2000], repeats=1)
    ok = (len(perf) == 4 and (perf["Total_Time_s"] > 0).all()
          and perf.groupby("Records")["Rows_Loaded"].nunique().max() == 1)
    summary = "; ".join(f"{r.Records}/{r.Stack[:4]}={r.Total_Time_s:.3f}s" for r in perf.itertuples())
    return "Sizes 1000 and 2000, 1 run each, both stacks", \
        "4 timing rows, time > 0, both stacks load same row count", summary, ok


def t_empty_input_error():
    try:
        clean_data(pd.DataFrame())
        return "Empty DataFrame", "ValueError raised", "No error", False
    except ValueError as e:
        return "Empty DataFrame", "ValueError raised", f"ValueError: {e}", True


def t_processing_outputs():
    cleaned, _ = clean_data(generate_student_data(1000, seed=5))
    top = top_students(cleaned, 5)
    low = low_attendance_students(cleaned)
    ok = len(top) == 5 and top["Average_Marks"].is_monotonic_decreasing \
        and (low["Average_Attendance"] < 75).all()
    return "Top-5 students and attendance < 75% list", \
        "5 rows sorted high->low; all attendance < 75", \
        f"{len(top)} rows; {len(low)} low-attendance students", ok


TESTS = [
    ("TC01 Dataset generation", t_dataset_generation),
    ("TC02 Missing-value detection", t_missing_detection),
    ("TC03 Duplicate removal", t_duplicate_removal),
    ("TC04 Data cleaning", t_data_cleaning),
    ("TC05 Department standardisation", t_department_standardisation),
    ("TC06 Database insertion", t_database_insertion),
    ("TC07 SQL query", t_sql_queries),
    ("TC08 Cost calculation", t_cost_calculation),
    ("TC09 Negative cost rejected", t_negative_cost_rejected),
    ("TC10 Performance comparison", t_performance_comparison),
    ("TC11 Empty input handling", t_empty_input_error),
    ("TC12 Processing outputs", t_processing_outputs),
]


def run_all_tests():
    rows = []
    for name, func in TESTS:
        try:
            inp, exp, act, ok = func()
        except Exception as exc:  # a crash is a failed test
            inp, exp, act, ok = "-", "No exception", f"{type(exc).__name__}: {exc}", False
        rows.append({"Test Case": name, "Input": inp, "Expected Output": exp,
                     "Actual Output": act, "Status": "Pass" if ok else "Fail"})
    return pd.DataFrame(rows)


# ---- pytest entry points
def _make(func):
    def _test():
        inp, exp, act, ok = func()
        assert ok, f"expected {exp}; got {act}"
    return _test


for _name, _func in TESTS:
    globals()["test_" + _name.split()[0].lower() + "_" + "_".join(_name.lower().split()[1:])] = _make(_func)


if __name__ == "__main__":
    table = run_all_tests()
    os.makedirs("results", exist_ok=True)
    table.to_csv("results/test_results.csv", index=False)
    print(table[["Test Case", "Expected Output", "Actual Output", "Status"]].to_string(index=False))
    print(f"\n{(table['Status'] == 'Pass').sum()} / {len(table)} passed")
    sys.exit(0 if (table["Status"] == "Pass").all() else 1)
