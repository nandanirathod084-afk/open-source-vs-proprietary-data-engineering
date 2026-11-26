"""
Module 1 - Data Generation
--------------------------
Generates a synthetic (fake but realistic) student academic dataset.

Each row = one student's result in ONE subject.
A few problems are injected on purpose (missing values, duplicates,
inconsistent department names, invalid numbers) so that the data-cleaning
module has something real to fix.
"""
import os
import numpy as np
import pandas as pd

FIRST_NAMES = [
    "Aarav", "Vivaan", "Aditya", "Arjun", "Krish", "Rohan", "Ishaan", "Kabir",
    "Yash", "Dhruv", "Harsh", "Jay", "Meet", "Parth", "Rahul", "Karan",
    "Aanya", "Diya", "Ananya", "Isha", "Kavya", "Riya", "Priya", "Neha",
    "Pooja", "Sneha", "Tanvi", "Zoya", "Mira", "Nisha", "Hetal", "Khushi",
]
LAST_NAMES = [
    "Patel", "Shah", "Sharma", "Mehta", "Desai", "Joshi", "Trivedi", "Pandya",
    "Gupta", "Singh", "Verma", "Reddy", "Nair", "Iyer", "Kulkarni", "Chauhan",
    "Solanki", "Parmar", "Rathod", "Thakkar", "Bhatt", "Vyas", "Modi", "Jain",
]

DEPARTMENT_SUBJECTS = {
    "IT": ["Data Structures", "Database Systems", "Web Technologies",
           "Computer Networks", "Operating Systems"],
    "Computer Science": ["Algorithms", "Theory of Computation", "Compiler Design",
                         "Software Engineering", "Discrete Mathematics"],
    "AI": ["Machine Learning", "Deep Learning", "Data Engineering",
           "Natural Language Processing", "Statistics for AI"],
    "Commerce": ["Financial Accounting", "Business Law", "Cost Accounting",
                 "Taxation", "Corporate Finance"],
    "Management": ["Marketing Management", "Human Resources", "Operations Management",
                   "Business Analytics", "Organisational Behaviour"],
}
DEPT_CODES = {"IT": "IT", "Computer Science": "CS", "AI": "AI",
              "Commerce": "CM", "Management": "MG"}
ACADEMIC_YEARS = ["2022-23", "2023-24", "2024-25", "2025-26"]
SUBJECTS_PER_STUDENT = 5

DEPT_DIRTY_VARIANTS = {
    "IT": ["it", "I.T.", "Information Technology", " IT "],
    "Computer Science": ["CS", "Comp Sci", "computer science", "COMPUTER SCIENCE"],
    "AI": ["A.I.", "ai", "Artificial Intelligence"],
    "Commerce": ["commerce", "COMMERCE", "B.Com"],
    "Management": ["management", "MGMT", "Mgmt"],
}

RAW_COLUMNS = ["Student_ID", "Student_Name", "Department", "Semester",
               "Subject", "Marks", "Attendance", "Academic_Year"]


def generate_student_data(n_records=1000, seed=42, inject_issues=True):
    """Return a DataFrame with exactly ``n_records`` rows."""
    if not isinstance(n_records, (int, np.integer)) or n_records < 1:
        raise ValueError("n_records must be a positive integer")

    rng = np.random.default_rng(seed)
    n_dups = int(round(n_records * 0.03)) if inject_issues else 0
    n_base = n_records - n_dups
    n_students = int(np.ceil(n_base / SUBJECTS_PER_STUDENT))

    dept_names = list(DEPARTMENT_SUBJECTS)
    rows = []
    for i in range(n_students):
        dept = dept_names[rng.integers(len(dept_names))]
        year = ACADEMIC_YEARS[rng.integers(len(ACADEMIC_YEARS))]
        semester = int(rng.integers(1, 7))
        name = (f"{FIRST_NAMES[rng.integers(len(FIRST_NAMES))]} "
                f"{LAST_NAMES[rng.integers(len(LAST_NAMES))]}")
        sid = f"S{year[:4]}{DEPT_CODES[dept]}{i + 1:05d}"
        ability = rng.normal(62, 14)
        attend_base = rng.normal(78, 12)
        for subject in DEPARTMENT_SUBJECTS[dept]:
            marks = float(np.clip(rng.normal(ability, 9), 0, 100))
            attendance = float(np.clip(rng.normal(attend_base, 7), 40, 100))
            rows.append([sid, name, dept, semester, subject,
                         round(marks, 1), round(attendance, 1), year])

    df = pd.DataFrame(rows[:n_base], columns=RAW_COLUMNS)
    if inject_issues and n_base > 0:
        df = _inject_issues(df, rng, n_dups)
    return df.reset_index(drop=True)


def _inject_issues(df, rng, n_dups):
    """Add realistic data-quality problems (about 1-3% each)."""
    n = len(df)
    df = df.copy()
    df["Department"] = df["Department"].astype(object)
    df["Student_Name"] = df["Student_Name"].astype(object)

    def pick(frac):
        return rng.choice(n, size=max(1, int(n * frac)), replace=False)

    df.loc[pick(0.02), "Marks"] = np.nan
    df.loc[pick(0.02), "Attendance"] = np.nan
    df.loc[pick(0.005), "Student_Name"] = np.nan
    df.loc[pick(0.01), "Marks"] = 105.0
    df.loc[pick(0.01), "Attendance"] = 110.0
    for idx in pick(0.12):
        canonical = df.at[idx, "Department"]
        if canonical in DEPT_DIRTY_VARIANTS:
            df.at[idx, "Department"] = str(rng.choice(DEPT_DIRTY_VARIANTS[canonical]))
    if n_dups > 0:
        dup_rows = df.iloc[rng.choice(n, size=n_dups, replace=True)]
        df = pd.concat([df, dup_rows], ignore_index=True)
        df = df.sample(frac=1, random_state=int(rng.integers(1_000_000)))
    return df.reset_index(drop=True)


def save_raw_dataset(df, path="data/raw/student_data.csv"):
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    df.to_csv(path, index=False)
    return path


def get_column_descriptions():
    """Plain-language description of each dataset column."""
    return pd.DataFrame({
        "Column": RAW_COLUMNS,
        "Data Type": ["Text", "Text", "Text", "Integer", "Text",
                      "Decimal (0-100)", "Decimal (0-100)", "Text"],
        "Purpose": [
            "Unique code identifying a student (links records to a student)",
            "Full name of the student (synthetic Indian names)",
            "Academic department (IT, Computer Science, AI, Commerce, Management)",
            "Semester number (1-6) in which the subject was studied",
            "Name of the subject / course",
            "Marks obtained out of 100",
            "Attendance percentage for that subject",
            "Academic year such as 2024-25",
        ],
    })


if __name__ == "__main__":
    data = generate_student_data(1000)
    print(save_raw_dataset(data), data.shape)
