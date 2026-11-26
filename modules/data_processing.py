"""
Module 3 - Data Processing
--------------------------
Turns the cleaned records into analytical results using Pandas.
"""
import pandas as pd

ATTENDANCE_LIMIT = 75.0


def student_summary(df):
    """One row per student: average marks and attendance."""
    out = (df.groupby(["Student_ID", "Student_Name", "Department", "Semester", "Academic_Year"],
                      as_index=False)
             .agg(Average_Marks=("Marks", "mean"),
                  Average_Attendance=("Attendance", "mean"),
                  Subjects=("Subject", "count")))
    out["Average_Marks"] = out["Average_Marks"].round(2)
    out["Average_Attendance"] = out["Average_Attendance"].round(2)
    return out


def top_students(df, n=10):
    """Top ``n`` students by average marks."""
    return (student_summary(df).sort_values("Average_Marks", ascending=False)
            .head(n).reset_index(drop=True))


def low_attendance_students(df, limit=ATTENDANCE_LIMIT):
    """Students whose average attendance is below ``limit`` percent."""
    s = student_summary(df)
    return (s[s["Average_Attendance"] < limit]
            .sort_values("Average_Attendance").reset_index(drop=True))


def overall_metrics(df):
    """Headline numbers for the whole dataset."""
    return {
        "total_records": int(len(df)),
        "total_students": int(df["Student_ID"].nunique()),
        "average_marks": round(float(df["Marks"].mean()), 2),
        "average_attendance": round(float(df["Attendance"].mean()), 2),
        "pass_percentage": round(float((df["Marks"] >= 40).mean() * 100), 2),
        "students_below_attendance": int(len(low_attendance_students(df))),
    }


def department_results(df):
    out = (df.groupby("Department", as_index=False)
             .agg(Students=("Student_ID", "nunique"),
                  Average_Marks=("Marks", "mean"),
                  Average_Attendance=("Attendance", "mean"),
                  Highest_Marks=("Marks", "max"),
                  Lowest_Marks=("Marks", "min")))
    return out.round(2).sort_values("Average_Marks", ascending=False).reset_index(drop=True)


def semester_results(df):
    out = (df.groupby("Semester", as_index=False)
             .agg(Students=("Student_ID", "nunique"),
                  Average_Marks=("Marks", "mean"),
                  Average_Attendance=("Attendance", "mean")))
    return out.round(2).sort_values("Semester").reset_index(drop=True)
