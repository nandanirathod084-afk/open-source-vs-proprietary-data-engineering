"""
Streamlit dashboard - Open-Source vs Proprietary Data Engineering Stack
Run:  streamlit run app.py
"""
import os
import sys

import pandas as pd
import streamlit as st

BASE = os.path.dirname(os.path.abspath(__file__))
os.chdir(BASE)
sys.path.insert(0, BASE)

from modules import charts
from modules.data_generator import get_column_descriptions
from modules.data_cleaning import detect_missing_values
from modules.data_processing import (overall_metrics, top_students, low_attendance_students,
                                     department_results, semester_results)
from modules.database_manager import DatabaseManager, SQL_QUERIES
from modules.cost_comparison import (estimate_costs, total_costs, cost_breakdown_table,
                                     break_even_note, build_comparison_table,
                                     get_default_assumptions, get_default_workload)
from modules.performance_testing import run_performance_tests, DATASET_SIZES

st.set_page_config(page_title="Open-Source vs Proprietary Stack", page_icon="🎓", layout="wide")

st.markdown("""
<style>
html, body, [class*="css"] { font-family: 'Segoe UI', Arial, sans-serif; }
.hero { background: linear-gradient(90deg,#1f3c88,#2E8B57); padding: 22px 28px; border-radius: 14px;
        color: white; margin-bottom: 18px; }
.hero h1 { margin: 0; font-size: 1.9rem; color: white; }
.hero p { margin: 4px 0 0 0; opacity: .92; }
.card { background:#fff; border:1px solid #e3e8ef; border-left:6px solid #2F6FDE; border-radius:12px;
        padding:14px 18px; box-shadow:0 1px 4px rgba(0,0,0,.06); }
.card.green { border-left-color:#2E8B57; } .card.purple { border-left-color:#6C5CE7; }
.card.orange { border-left-color:#E17055; }
.card .v { font-size:1.7rem; font-weight:700; color:#1b2a41; } .card .l { color:#5b6b7f; font-size:.9rem; }
.notice { background:#fff7e0; border:1px solid #f0d27a; border-radius:10px; padding:10px 14px; color:#5c4500; }
</style>""", unsafe_allow_html=True)


def card(label, value, color=""):
    st.markdown(f'<div class="card {color}"><div class="v">{value}</div>'
                f'<div class="l">{label}</div></div>', unsafe_allow_html=True)


def notice(text):
    st.markdown(f'<div class="notice">⚠️ {text}</div>', unsafe_allow_html=True)


SIM_NOTE = ("Stack B (Azure Data Factory, Azure SQL Database, Power BI) is a <b>local Python "
            "simulation</b>. No Azure service was deployed or tested. Timings are prototype "
            "benchmarks, and costs are assumption-based estimates, not vendor prices.")


# ------------------------------------------------------------------ data loading
@st.cache_data(show_spinner=False)
def load_csv(path):
    return pd.read_csv(path)


def ensure_pipeline():
    needed = ["data/raw/student_data.csv", "data/processed/cleaned_student_data.csv",
              "results/performance_results.csv", "database/student_database.db"]
    if not all(os.path.exists(p) for p in needed):
        with st.spinner("First run: building dataset, database and benchmarks (about 20 seconds)..."):
            from main import run_pipeline
            run_pipeline(quick=True, run_tests=False)
            load_csv.clear()


ensure_pipeline()
raw = load_csv("data/raw/student_data.csv")
cleaned = load_csv("data/processed/cleaned_student_data.csv")

# ------------------------------------------------------------------ sidebar
PAGES = ["1. Project Overview", "2. Dataset Preview", "3. Data Cleaning Results",
         "4. Student Analytics", "5. Open-Source vs Proprietary", "6. Cost Analysis",
         "7. Performance Analysis", "8. Charts and Visualizations", "9. Final Recommendation"]
st.sidebar.title("🎓 Navigation")
page = st.sidebar.radio("Go to section", PAGES)
st.sidebar.markdown("---")
st.sidebar.caption("M.Sc. IT (AI) – Semester 1 · Data Engineering\n\nGroup: Damn-duo · Group No. 12\n\n"
                   "Enrolment: 26PG100127, 26PG100097")

st.markdown('<div class="hero"><h1>Open-Source vs Proprietary Data Engineering Stack</h1>'
            '<p>College Student Academic Data Management System · Data Engineering Tiny Project</p></div>',
            unsafe_allow_html=True)

# ================================================================== 1 overview
if page == PAGES[0]:
    m = overall_metrics(cleaned)
    c = st.columns(4)
    with c[0]: card("Cleaned records", f"{m['total_records']:,}")
    with c[1]: card("Unique students", f"{m['total_students']:,}", "green")
    with c[2]: card("Average marks", f"{m['average_marks']}", "purple")
    with c[3]: card("Average attendance", f"{m['average_attendance']}%", "orange")
    st.write("")
    st.subheader("Case study")
    st.write("A college keeps thousands of student academic records (ID, name, department, semester, "
             "subject, marks, attendance, academic year). It wants to **process, clean, store and "
             "analyse** them. This project compares two data-engineering stacks for that job.")
    a, b = st.columns(2)
    with a:
        st.markdown("#### 🟢 Stack A – Open-Source")
        st.write("Python · Pandas · PostgreSQL / SQLite · Apache Airflow (architecture level) · Metabase (option)")
        st.caption("Prototype implemented and executed locally with Python, Pandas and SQLite.")
    with b:
        st.markdown("#### 🔵 Stack B – Proprietary (simulated)")
        st.write("Azure Data Factory · Azure SQL Database · Microsoft Power BI")
        st.caption("Simulated locally in Python. Not deployed on Azure.")
    notice(SIM_NOTE)
    st.write("")
    st.subheader("Objectives")
    st.write("Compare the stacks on licensing, infrastructure, technical support, interoperability, "
             "scalability, cost and performance, and explain the trade-offs in technology selection.")

# ================================================================== 2 dataset
elif page == PAGES[1]:
    st.header("Dataset Preview")
    which = st.radio("Dataset", ["Cleaned", "Raw (with issues)"], horizontal=True)
    base = cleaned if which == "Cleaned" else raw
    f1, f2, f3 = st.columns(3)
    depts = f1.multiselect("Department", sorted(base["Department"].dropna().unique()))
    sems = f2.multiselect("Semester", sorted(base["Semester"].dropna().unique()))
    years = f3.multiselect("Academic year", sorted(base["Academic_Year"].dropna().unique()))
    view = base
    if depts: view = view[view["Department"].isin(depts)]
    if sems: view = view[view["Semester"].isin(sems)]
    if years: view = view[view["Academic_Year"].isin(years)]
    st.caption(f"Showing {len(view):,} of {len(base):,} rows")
    st.dataframe(view, width="stretch", height=380)
    d1, d2 = st.columns(2)
    d1.download_button("⬇️ Download cleaned CSV (all rows)", cleaned.to_csv(index=False).encode(),
                       "cleaned_student_data.csv", "text/csv")
    d2.download_button("⬇️ Download filtered view", view.to_csv(index=False).encode(),
                       "filtered_student_data.csv", "text/csv")
    st.subheader("Column descriptions")
    st.dataframe(get_column_descriptions(), width="stretch", hide_index=True)

# ================================================================== 3 cleaning
elif page == PAGES[2]:
    st.header("Data Cleaning Results")
    import json
    rep = json.load(open("results/cleaning_report.json")) if os.path.exists("results/cleaning_report.json") else {}
    if rep:
        c = st.columns(4)
        with c[0]: card("Rows before", rep["rows_before"])
        with c[1]: card("Duplicates removed", rep["duplicates_removed"], "orange")
        with c[2]: card("Invalid values fixed", rep["invalid_marks"] + rep["invalid_attendance"], "purple")
        with c[3]: card("Rows after", rep["rows_after"], "green")
        st.write("")
        st.subheader("Cleaning steps")
        steps = pd.DataFrame({"Step": [
            "Department spellings standardised", "Invalid marks (outside 0–100) removed",
            "Invalid attendance (outside 0–100) removed", "Exact / key duplicates removed",
            "Rows dropped (essential field missing)", "Attendance filled with department median",
            "Missing values left after cleaning"],
            "Count": [rep["department_values_standardized"], rep["invalid_marks"],
                      rep["invalid_attendance"], rep["duplicates_removed"],
                      rep["rows_dropped_missing_essential"], rep["attendance_filled_with_median"],
                      rep["missing_after"]]})
        st.dataframe(steps, width="stretch", hide_index=True)
    x, y = st.columns(2)
    x.subheader("Missing values – raw data")
    x.dataframe(detect_missing_values(raw), width="stretch")
    y.subheader("Missing values – cleaned data")
    y.dataframe(detect_missing_values(cleaned), width="stretch")
    st.subheader("Department names: before vs after")
    st.write("**Before:**", ", ".join(sorted(raw["Department"].dropna().astype(str).unique())))
    st.write("**After:**", ", ".join(sorted(cleaned["Department"].unique())))

# ================================================================== 4 analytics
elif page == PAGES[3]:
    st.header("Student Analytics")
    dept_sel = st.multiselect("Filter by department", sorted(cleaned["Department"].unique()))
    data = cleaned[cleaned["Department"].isin(dept_sel)] if dept_sel else cleaned
    m = overall_metrics(data)
    c = st.columns(4)
    with c[0]: card("Students", m["total_students"])
    with c[1]: card("Average marks", m["average_marks"], "purple")
    with c[2]: card("Pass percentage", f"{m['pass_percentage']}%", "green")
    with c[3]: card("Attendance < 75%", m["students_below_attendance"], "orange")
    st.write("")
    n = st.slider("Top-performing students to show", 5, 30, 10)
    t1, t2 = st.columns(2)
    t1.subheader("🏆 Top students")
    t1.dataframe(top_students(data, n), width="stretch", hide_index=True)
    low = low_attendance_students(data)
    t2.subheader("⚠️ Attendance below 75%")
    t2.dataframe(low, width="stretch", hide_index=True)
    t2.download_button("⬇️ Download this list", low.to_csv(index=False).encode(),
                       "low_attendance_students.csv", "text/csv")
    dr, sr = department_results(data), semester_results(data)
    r1, r2 = st.columns(2)
    r1.subheader("Department-wise results"); r1.dataframe(dr, width="stretch", hide_index=True)
    r2.subheader("Semester-wise results"); r2.dataframe(sr, width="stretch", hide_index=True)
    st.subheader("SQL analytics on the SQLite database")
    q = st.selectbox("Choose a query", list(SQL_QUERIES))
    st.code(SQL_QUERIES[q].strip(), language="sql")
    try:
        db = DatabaseManager("database/student_database.db")
        st.dataframe(db.run_query(SQL_QUERIES[q]), width="stretch", hide_index=True)
        db.close()
    except Exception as exc:
        st.error(f"Could not run query: {exc}")

# ================================================================== 5 comparison
elif page == PAGES[4]:
    st.header("Open-Source vs Proprietary Comparison")
    notice(SIM_NOTE)
    perf = load_csv("results/performance_results.csv")
    totals = total_costs(estimate_costs())
    st.dataframe(build_comparison_table(totals, perf), width="stretch", hide_index=True)
    st.caption("1–5 scores are the team's judgement for discussion – not measured values.")
    for img, cap in [("diagrams/open_source_architecture.png", "Open-source architecture"),
                     ("diagrams/proprietary_architecture.png", "Proprietary architecture (simulated)"),
                     ("diagrams/comparison_architecture.png", "Side-by-side comparison")]:
        if os.path.exists(img):
            st.image(img, caption=cap, width="stretch")

# ================================================================== 6 cost
elif page == PAGES[5]:
    st.header("Cost Analysis")
    notice("All prices below are <b>editable planning assumptions</b>, not official vendor prices or real expenses. "
           "Check the vendor's official pricing page before any real decision.")
    defaults, wl_defaults = get_default_assumptions(), get_default_workload()
    if st.button("↺ Reset assumptions"):
        for k in [k for k in st.session_state if k.startswith("as_") or k.startswith("wl_")]:
            del st.session_state[k]
        st.rerun()
    with st.expander("Common workload (same for both stacks)", expanded=True):
        cols = st.columns(3)
        workload = {}
        for i, (k, v) in enumerate(wl_defaults.items()):
            workload[k] = cols[i % 3].number_input(k.replace("_", " ").title(), min_value=0.0,
                                                   value=float(v), key=f"wl_{k}")
    assumptions = {}
    cA, cB = st.columns(2)
    for col, stack in [(cA, "Open-Source"), (cB, "Proprietary")]:
        with col:
            with st.expander(f"{stack} assumptions (USD)", expanded=True):
                assumptions[stack] = {}
                for k, v in defaults[stack].items():
                    assumptions[stack][k] = st.number_input(k.replace("_", " ").title(), min_value=0.0,
                                                            value=float(v), step=1.0, key=f"as_{stack}_{k}")
    cost_df = estimate_costs(assumptions, workload)
    totals = total_costs(cost_df, workload)
    t = totals.set_index("Stack")
    c = st.columns(4)
    with c[0]: card("Open-Source – monthly", f"${t.loc['Open-Source','Monthly_USD']:,.2f}", "green")
    with c[1]: card("Open-Source – yearly", f"${t.loc['Open-Source','Yearly_USD']:,.2f}", "green")
    with c[2]: card("Proprietary – monthly", f"${t.loc['Proprietary','Monthly_USD']:,.2f}")
    with c[3]: card("Proprietary – yearly", f"${t.loc['Proprietary','Yearly_USD']:,.2f}")
    st.info(break_even_note(totals))
    st.subheader("Totals")
    st.dataframe(totals, width="stretch", hide_index=True)
    st.subheader("Breakdown by category (monthly, USD)")
    st.dataframe(cost_breakdown_table(cost_df), width="stretch")
    g1, g2 = st.columns(2)
    g1.plotly_chart(charts.total_cost_chart(totals), width="stretch")
    g2.plotly_chart(charts.cost_breakdown_chart(cost_df), width="stretch")

# ================================================================== 7 performance
elif page == PAGES[6]:
    st.header("Performance Analysis")
    notice("Timings are <b>local prototype benchmarks</b> measured with Python's time module. "
           "They are NOT a benchmark of deployed Azure services. Stack B includes an assumed "
           "per-batch latency (see 'Simulated_Latency_s').")
    perf = load_csv("results/performance_results.csv")
    st.dataframe(perf, width="stretch", hide_index=True)
    p1, p2 = st.columns(2)
    p1.plotly_chart(charts.processing_time_chart(perf), width="stretch")
    size = p2.selectbox("Show stage breakdown for", sorted(perf["Records"].unique()),
                        index=len(perf["Records"].unique()) - 1)
    p2.plotly_chart(charts.stage_time_chart(perf, size), width="stretch")
    with st.expander("Re-run benchmark on this computer"):
        sizes = st.multiselect("Dataset sizes", DATASET_SIZES, default=[1000, 5000])
        reps = st.slider("Repeats per size", 1, 5, 1)
        if st.button("▶ Run benchmark") and sizes:
            with st.spinner("Running..."):
                new = run_performance_tests(sizes, repeats=reps)
            st.success("Done (results shown below; saved files are not overwritten).")
            st.dataframe(new, width="stretch", hide_index=True)

# ================================================================== 8 charts
elif page == PAGES[7]:
    st.header("Charts and Visualizations")
    perf = load_csv("results/performance_results.csv")
    cost_df = estimate_costs(); totals = total_costs(cost_df)
    tabs = st.tabs(["Total cost", "Processing time", "Cost breakdown", "Department marks",
                    "Semester performance", "Attendance"])
    with tabs[0]: st.plotly_chart(charts.total_cost_chart(totals), width="stretch")
    with tabs[1]: st.plotly_chart(charts.processing_time_chart(perf), width="stretch")
    with tabs[2]: st.plotly_chart(charts.cost_breakdown_chart(cost_df), width="stretch")
    with tabs[3]: st.plotly_chart(charts.department_marks_chart(department_results(cleaned)), width="stretch")
    with tabs[4]: st.plotly_chart(charts.semester_chart(semester_results(cleaned)), width="stretch")
    with tabs[5]: st.plotly_chart(charts.attendance_histogram(cleaned), width="stretch")

# ================================================================== 9 recommendation
else:
    st.header("Final Recommendation")
    notice("Neither stack is automatically 'better'. The right choice depends on the institution's size, "
           "budget, staff skills and growth plans. These conclusions rest on a local simulation and "
           "assumption-based costs.")
    rec = pd.DataFrame({
        "Institution": ["Small college", "Medium institution", "Large university"],
        "Suggested direction": ["Open-source (Stack A)", "Open-source core, or hybrid",
                                "Proprietary / managed cloud, or hybrid"],
        "Why": ["Low budget; small data volume; staff can manage one SQLite/PostgreSQL server.",
                "Growing data; mixed team. Open-source keeps cost low; add managed services where staff time is short.",
                "Very large data, many users, need for SLA support, high availability and less admin work."]})
    st.dataframe(rec, width="stretch", hide_index=True)
    a, b = st.columns(2)
    with a:
        st.subheader("🟢 Open-source")
        st.markdown("**Advantages:** no licence fee · avoids vendor lock-in · highly interoperable · full control\n\n"
                    "**Disadvantages:** you manage servers, patches and backups · community-based support · "
                    "needs skilled staff · scaling needs planning")
    with b:
        st.subheader("🔵 Proprietary")
        st.markdown("**Advantages:** managed infrastructure · easy scaling · vendor SLA support · integrated tools\n\n"
                    "**Disadvantages:** recurring subscription cost · vendor lock-in risk · "
                    "less control · cost can grow with usage")
    st.subheader("Summary by criterion")
    st.dataframe(pd.DataFrame({
        "Criterion": ["Cost", "Scalability", "Support", "Infrastructure", "Maintenance"],
        "Small college": ["Open-source favoured", "Either", "Open-source adequate", "Open-source (one server)", "Manageable"],
        "Medium": ["Open-source favoured", "Proprietary easier", "Depends on staff", "Either", "Proprietary reduces effort"],
        "Large university": ["Depends on scale", "Proprietary favoured", "Proprietary favoured", "Proprietary / cloud", "Proprietary reduces effort"]}),
        width="stretch", hide_index=True)
