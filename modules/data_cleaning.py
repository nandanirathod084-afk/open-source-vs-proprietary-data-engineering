"""
Module 2 - Data Cleaning
------------------------
Steps: detect missing values -> standardise text -> fix invalid numbers ->
remove duplicates -> handle missing values -> convert data types.
A ``report`` dictionary with counts for every step is returned.
"""
import os
import pandas as pd

VALID_DEPARTMENTS = ["IT", "Computer Science", "AI", "Commerce", "Management"]

DEPARTMENT_MAP = {
    "it": "IT", "i.t.": "IT", "information technology": "IT",
    "cs": "Computer Science", "comp sci": "Computer Science",
    "computer science": "Computer Science",
    "ai": "AI", "a.i.": "AI", "artificial intelligence": "AI",
    "commerce": "Commerce", "b.com": "Commerce",
    "management": "Management", "mgmt": "Management",
}
KEY_COLUMNS = ["Student_ID", "Department", "Semester", "Subject", "Academic_Year"]
REQUIRED_COLUMNS = ["Student_ID", "Student_Name", "Department", "Semester",
                    "Subject", "Marks", "Attendance", "Academic_Year"]


def detect_missing_values(df):
    """Count and percentage of missing (NaN or blank) values per column."""
    counts = {}
    for col in df.columns:
        blanks = df[col].astype(str).str.strip().eq("") & df[col].notna()
        counts[col] = int(df[col].isna().sum() + blanks.sum())
    out = pd.DataFrame({"Missing_Count": pd.Series(counts)})
    out["Missing_Percent"] = (out["Missing_Count"] / max(len(df), 1) * 100).round(2)
    return out


def standardize_department(value):
    """Map any spelling of a department to its standard name (None if unknown)."""
    if pd.isna(value):
        return None
    key = " ".join(str(value).strip().lower().split())
    return DEPARTMENT_MAP.get(key)


def _tidy(x):
    return None if pd.isna(x) else " ".join(str(x).split())


def clean_data(raw_df):
    """Clean the raw DataFrame -> (cleaned_df, report)."""
    if raw_df is None or len(raw_df) == 0:
        raise ValueError("Input DataFrame is empty - nothing to clean")
    absent = set(REQUIRED_COLUMNS) - set(raw_df.columns)
    if absent:
        raise KeyError(f"Missing required columns: {sorted(absent)}")

    df = raw_df[REQUIRED_COLUMNS].copy()
    report = {"rows_before": int(len(df))}
    report["missing_before"] = {c: int(v) for c, v in df.isna().sum().items() if v > 0}

    # 1. tidy text
    for col in ["Student_ID", "Student_Name", "Subject", "Academic_Year"]:
        df[col] = df[col].map(_tidy).astype(object)
    df["Student_Name"] = df["Student_Name"].map(lambda x: x.title() if isinstance(x, str) else None)

    # 2. standardise department names
    report["department_values_standardized"] = int((~df["Department"].isin(VALID_DEPARTMENTS)).sum())
    df["Department"] = df["Department"].map(standardize_department).astype(object)
    report["unknown_departments"] = int(df["Department"].isna().sum())

    # 3. numeric conversion (bad text -> NaN)
    for col in ["Semester", "Marks", "Attendance"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # 4. invalid values -> NaN
    bad_marks = (df["Marks"] < 0) | (df["Marks"] > 100)
    bad_att = (df["Attendance"] < 0) | (df["Attendance"] > 100)
    bad_sem = (df["Semester"] < 1) | (df["Semester"] > 8)
    report["invalid_marks"] = int(bad_marks.sum())
    report["invalid_attendance"] = int(bad_att.sum())
    report["invalid_semester"] = int(bad_sem.sum())
    df.loc[bad_marks, "Marks"] = float("nan")
    df.loc[bad_att, "Attendance"] = float("nan")
    df.loc[bad_sem, "Semester"] = float("nan")

    # 5. remove duplicates (after standardising so hidden duplicates are caught)
    n0 = len(df)
    df = df.drop_duplicates()
    df = df.drop_duplicates(subset=KEY_COLUMNS, keep="first")
    report["duplicates_removed"] = int(n0 - len(df))

    # 6. missing values: essential fields -> drop row; attendance -> department median
    essential = ["Student_ID", "Student_Name", "Department", "Subject", "Semester", "Marks"]
    n1 = len(df)
    df = df.dropna(subset=essential)
    report["rows_dropped_missing_essential"] = int(n1 - len(df))
    report["attendance_filled_with_median"] = int(df["Attendance"].isna().sum())
    df["Attendance"] = df["Attendance"].fillna(
        df.groupby("Department")["Attendance"].transform("median"))
    df["Attendance"] = df["Attendance"].fillna(df["Attendance"].median())

    # 7. final data types
    df = df.astype({"Semester": "int64", "Marks": "float64", "Attendance": "float64"})
    for col in ["Student_ID", "Student_Name", "Department", "Subject", "Academic_Year"]:
        df[col] = df[col].astype(str)
    df["Marks"] = df["Marks"].round(1)
    df["Attendance"] = df["Attendance"].round(1)

    df = df.sort_values(["Student_ID", "Subject"]).reset_index(drop=True)
    report["rows_after"] = int(len(df))
    report["missing_after"] = int(df.isna().sum().sum())
    return df, report


def save_cleaned_dataset(df, path="data/processed/cleaned_student_data.csv"):
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    df.to_csv(path, index=False)
    return path
