"""Matplotlib graphs saved as PNG files (used in the report and presentation)."""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

OS_COLOR = "#2E8B57"     # open-source
PR_COLOR = "#2F6FDE"     # proprietary
COLORS = {"Open-Source": OS_COLOR, "Proprietary": PR_COLOR}


def _save(fig, folder, name):
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, name)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


def graph_total_cost(totals, folder):
    fig, ax = plt.subplots(figsize=(7, 4.5))
    bars = ax.bar(totals["Stack"], totals["Yearly_USD"],
                  color=[COLORS[s] for s in totals["Stack"]], label=None)
    for b, v in zip(bars, totals["Yearly_USD"]):
        ax.text(b.get_x() + b.get_width() / 2, v, f"${v:,.0f}", ha="center", va="bottom")
    ax.set_title("Estimated Total Yearly Cost (assumption-based)")
    ax.set_xlabel("Technology Stack")
    ax.set_ylabel("Estimated cost per year (USD)")
    return _save(fig, folder, "graph1_total_cost.png")


def graph_processing_time(perf, folder):
    fig, ax = plt.subplots(figsize=(7.5, 4.5))
    for stack, g in perf.groupby("Stack"):
        ax.plot(g["Records"], g["Total_Time_s"], marker="o", label=stack, color=COLORS[stack])
    ax.set_title("Processing Time vs Dataset Size (local prototype)")
    ax.set_xlabel("Number of records")
    ax.set_ylabel("Total processing time (seconds)")
    ax.set_xscale("log")
    ax.grid(alpha=0.3)
    ax.legend(title="Stack")
    return _save(fig, folder, "graph2_processing_time.png")


def graph_cost_breakdown(cost_df, folder):
    pivot = cost_df.pivot(index="Category", columns="Stack", values="Monthly_USD")
    pivot = pivot.reindex(["Software / Licensing", "Infrastructure", "Storage",
                           "Maintenance", "Technical Support"])
    x = np.arange(len(pivot))
    w = 0.38
    fig, ax = plt.subplots(figsize=(8.5, 4.8))
    ax.bar(x - w / 2, pivot["Open-Source"], w, label="Open-Source", color=OS_COLOR)
    ax.bar(x + w / 2, pivot["Proprietary"], w, label="Proprietary", color=PR_COLOR)
    ax.set_xticks(x)
    ax.set_xticklabels(pivot.index, rotation=15)
    ax.set_title("Estimated Monthly Cost Breakdown by Category")
    ax.set_xlabel("Cost category")
    ax.set_ylabel("Estimated cost per month (USD)")
    ax.legend(title="Stack")
    return _save(fig, folder, "graph3_cost_breakdown.png")


def graph_department_marks(dept_df, folder):
    fig, ax = plt.subplots(figsize=(7.5, 4.5))
    bars = ax.bar(dept_df["Department"], dept_df["Average_Marks"], color="#6C5CE7")
    for b, v in zip(bars, dept_df["Average_Marks"]):
        ax.text(b.get_x() + b.get_width() / 2, v, f"{v:.1f}", ha="center", va="bottom")
    ax.set_title("Department-wise Average Marks")
    ax.set_xlabel("Department")
    ax.set_ylabel("Average marks (out of 100)")
    ax.set_ylim(0, 100)
    return _save(fig, folder, "graph4_department_marks.png")


def graph_semester_performance(sem_df, folder):
    fig, ax = plt.subplots(figsize=(7.5, 4.5))
    ax.plot(sem_df["Semester"], sem_df["Average_Marks"], marker="o", color="#6C5CE7",
            label="Average marks")
    ax.plot(sem_df["Semester"], sem_df["Average_Attendance"], marker="s", color="#E17055",
            label="Average attendance (%)")
    ax.set_title("Semester-wise Student Performance")
    ax.set_xlabel("Semester")
    ax.set_ylabel("Average value (marks / percent)")
    ax.set_xticks(sem_df["Semester"])
    ax.set_ylim(0, 100)
    ax.grid(alpha=0.3)
    ax.legend()
    return _save(fig, folder, "graph5_semester_performance.png")


def graph_attendance_distribution(df, folder):
    fig, ax = plt.subplots(figsize=(7.5, 4.5))
    ax.hist(df["Attendance"], bins=20, color="#00A6A6", edgecolor="white",
            label="Student-subject records")
    ax.axvline(75, color="#D63031", linestyle="--", label="75% attendance limit")
    ax.set_title("Attendance Distribution")
    ax.set_xlabel("Attendance (%)")
    ax.set_ylabel("Number of records")
    ax.legend()
    return _save(fig, folder, "graph6_attendance_distribution.png")


def make_all_graphs(cleaned, dept_df, sem_df, cost_df, totals, perf, folder="results/graphs"):
    return [graph_total_cost(totals, folder), graph_processing_time(perf, folder),
            graph_cost_breakdown(cost_df, folder), graph_department_marks(dept_df, folder),
            graph_semester_performance(sem_df, folder),
            graph_attendance_distribution(cleaned, folder)]
