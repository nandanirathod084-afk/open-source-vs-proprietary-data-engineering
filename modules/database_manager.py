"""
Module 4 - Data Storage (SQLite)
--------------------------------
SQLite is used for the local, runnable prototype. The same SQL works on
PostgreSQL with only small changes (e.g. AUTOINCREMENT -> SERIAL).
"""
import os
import sqlite3
import pandas as pd

SCHEMA = """
CREATE TABLE IF NOT EXISTS students (
    student_id    TEXT PRIMARY KEY,
    student_name  TEXT NOT NULL,
    department    TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS academic_records (
    record_id      INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id     TEXT NOT NULL,
    semester       INTEGER NOT NULL CHECK (semester BETWEEN 1 AND 8),
    subject        TEXT NOT NULL,
    marks          REAL NOT NULL CHECK (marks BETWEEN 0 AND 100),
    attendance     REAL NOT NULL CHECK (attendance BETWEEN 0 AND 100),
    academic_year  TEXT NOT NULL,
    FOREIGN KEY (student_id) REFERENCES students (student_id)
);
CREATE INDEX IF NOT EXISTS idx_records_student ON academic_records (student_id);
CREATE INDEX IF NOT EXISTS idx_records_semester ON academic_records (semester);
"""

# Demonstration SQL queries (name -> SQL text)
SQL_QUERIES = {
    "Department-wise average marks": """
        SELECT s.department, COUNT(DISTINCT s.student_id) AS students,
               ROUND(AVG(r.marks), 2) AS avg_marks,
               ROUND(AVG(r.attendance), 2) AS avg_attendance
        FROM academic_records r JOIN students s ON s.student_id = r.student_id
        GROUP BY s.department ORDER BY avg_marks DESC""",
    "Semester-wise average marks": """
        SELECT semester, COUNT(DISTINCT student_id) AS students,
               ROUND(AVG(marks), 2) AS avg_marks
        FROM academic_records GROUP BY semester ORDER BY semester""",
    "Top 10 students by average marks": """
        SELECT s.student_id, s.student_name, s.department,
               ROUND(AVG(r.marks), 2) AS avg_marks
        FROM academic_records r JOIN students s ON s.student_id = r.student_id
        GROUP BY s.student_id ORDER BY avg_marks DESC, s.student_id LIMIT 10""",
    "Students with attendance below 75%": """
        SELECT s.student_id, s.student_name, s.department,
               ROUND(AVG(r.attendance), 2) AS avg_attendance
        FROM academic_records r JOIN students s ON s.student_id = r.student_id
        GROUP BY s.student_id HAVING AVG(r.attendance) < 75
        ORDER BY avg_attendance""",
    "Subject-wise pass percentage (marks >= 40)": """
        SELECT subject, COUNT(*) AS records,
               ROUND(100.0 * SUM(CASE WHEN marks >= 40 THEN 1 ELSE 0 END) / COUNT(*), 2) AS pass_pct
        FROM academic_records GROUP BY subject ORDER BY pass_pct DESC""",
}


class DatabaseManager:
    """Small helper around sqlite3 (works with a file path or ':memory:')."""

    def __init__(self, db_path="database/student_database.db"):
        self.db_path = db_path
        if db_path != ":memory:":
            folder = os.path.dirname(db_path)
            if folder:
                os.makedirs(folder, exist_ok=True)
        self.conn = sqlite3.connect(db_path)
        self.conn.execute("PRAGMA foreign_keys = ON")

    def create_tables(self, reset=True):
        if reset:
            self.conn.executescript("DROP TABLE IF EXISTS academic_records;"
                                    "DROP TABLE IF EXISTS students;")
        self.conn.executescript(SCHEMA)
        self.conn.commit()

    def insert_dataframe(self, df, batch_size=None):
        """Insert cleaned rows. ``batch_size`` -> insert in batches (used by the
        simulated Azure SQL loader). Returns number of record rows inserted."""
        needed = {"Student_ID", "Student_Name", "Department", "Semester",
                  "Subject", "Marks", "Attendance", "Academic_Year"}
        if not needed.issubset(df.columns):
            raise KeyError(f"DataFrame must contain columns {sorted(needed)}")
        try:
            students = (df[["Student_ID", "Student_Name", "Department"]]
                        .drop_duplicates("Student_ID"))
            self.conn.executemany(
                "INSERT INTO students (student_id, student_name, department) VALUES (?,?,?)",
                list(students.itertuples(index=False, name=None)))
            records = [(r.Student_ID, int(r.Semester), r.Subject, float(r.Marks),
                        float(r.Attendance), r.Academic_Year)
                       for r in df.itertuples(index=False)]
            sql = ("INSERT INTO academic_records "
                   "(student_id, semester, subject, marks, attendance, academic_year) "
                   "VALUES (?,?,?,?,?,?)")
            if batch_size:
                for i in range(0, len(records), batch_size):
                    self.conn.executemany(sql, records[i:i + batch_size])
            else:
                self.conn.executemany(sql, records)
            self.conn.commit()
        except sqlite3.Error:
            self.conn.rollback()
            raise
        return len(records)

    def run_query(self, sql, params=()):
        return pd.read_sql_query(sql, self.conn, params=params)

    def run_all_demo_queries(self):
        return {name: self.run_query(sql) for name, sql in SQL_QUERIES.items()}

    def count_rows(self, table):
        if table not in ("students", "academic_records"):
            raise ValueError("Unknown table")
        return self.conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]

    def close(self):
        self.conn.close()
