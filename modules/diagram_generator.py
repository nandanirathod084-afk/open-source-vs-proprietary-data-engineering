"""Draws the three architecture diagrams as PNG files using Matplotlib."""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

OS_COLOR = "#2E8B57"
PR_COLOR = "#2F6FDE"


def _box(ax, x, y, w, h, text, color, fontsize=9):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.12",
                                fc=color, ec="white", lw=2))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", color="white",
            fontsize=fontsize, fontweight="bold", wrap=True)


def _arrow(ax, x1, y1, x2, y2):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="-|>", lw=2, color="#444"))


def _flow(ax, steps, color, y, x0=0.2, w=2.0, gap=0.55, h=1.0):
    for i, s in enumerate(steps):
        x = x0 + i * (w + gap)
        _box(ax, x, y, w, h, s, color)
        if i < len(steps) - 1:
            _arrow(ax, x + w, y + h / 2, x + w + gap, y + h / 2)
    return x0 + len(steps) * (w + gap) - gap


def draw_open_source(folder):
    steps = ["Student CSV\nDataset", "Python Data\nIngestion", "Pandas Data\nCleaning",
             "PostgreSQL /\nSQLite Storage", "SQL\nAnalytics", "Dashboard\n(Metabase / Streamlit)"]
    fig, ax = plt.subplots(figsize=(15, 4.2))
    end = _flow(ax, steps, OS_COLOR, 1.6)
    _box(ax, 3.1, 0.15, 3.6, 0.8, "Apache Airflow\n(scheduling & orchestration)", "#4F7F63", 9)
    _arrow(ax, 4.9, 0.95, 4.9, 1.6)
    ax.set_xlim(0, end + 0.2); ax.set_ylim(0, 3.3); ax.axis("off")
    ax.set_title("Stack A - Open-Source Architecture", fontsize=14, fontweight="bold")
    os.makedirs(folder, exist_ok=True)
    p = os.path.join(folder, "open_source_architecture.png")
    fig.tight_layout(); fig.savefig(p, dpi=150); plt.close(fig)
    return p


def draw_proprietary(folder):
    steps = ["Student CSV\nDataset", "Azure Data Factory\n(simulated ingestion)",
             "Azure Data Transformation\n(simulated processing)",
             "Azure SQL Database\n(simulated storage)", "Power BI\n(reporting architecture)"]
    fig, ax = plt.subplots(figsize=(15, 3.8))
    end = _flow(ax, steps, PR_COLOR, 1.0, w=2.4, gap=0.6)
    ax.text(end / 2, 0.3, "Everything above is SIMULATED locally in Python - no Azure service was deployed.",
            ha="center", fontsize=10, style="italic", color="#B00020")
    ax.set_xlim(0, end + 0.2); ax.set_ylim(0, 2.6); ax.axis("off")
    ax.set_title("Stack B - Proprietary (Microsoft Azure) Architecture - Simulation",
                 fontsize=14, fontweight="bold")
    os.makedirs(folder, exist_ok=True)
    p = os.path.join(folder, "proprietary_architecture.png")
    fig.tight_layout(); fig.savefig(p, dpi=150); plt.close(fig)
    return p


def draw_comparison(folder):
    fig, ax = plt.subplots(figsize=(15, 6.5))
    ax.text(0.2, 5.55, "Stack A - Open-Source", fontsize=13, fontweight="bold", color=OS_COLOR)
    ax.text(0.2, 2.55, "Stack B - Proprietary (simulated)", fontsize=13, fontweight="bold", color=PR_COLOR)
    a = ["Python\nIngestion", "Pandas\nCleaning", "PostgreSQL /\nSQLite", "SQL\nAnalytics", "Metabase /\nStreamlit"]
    b = ["Azure Data\nFactory", "Data\nTransformation", "Azure SQL\nDatabase", "Query\nLayer", "Power BI"]
    _box(ax, 0.2, 3.9, 1.7, 1.0, "Student CSV\nDataset", "#555")
    _box(ax, 0.2, 0.9, 1.7, 1.0, "Student CSV\nDataset", "#555")
    _flow(ax, a, OS_COLOR, 3.9, x0=2.5, w=2.0, gap=0.5)
    _flow(ax, b, PR_COLOR, 0.9, x0=2.5, w=2.0, gap=0.5)
    _arrow(ax, 1.9, 4.4, 2.5, 4.4); _arrow(ax, 1.9, 1.4, 2.5, 1.4)
    ax.text(7.5, 3.1, "SAME data  |  SAME analytical questions  |  compared on cost, time, scalability, support",
            ha="center", fontsize=10, style="italic")
    ax.set_xlim(0, 15.5); ax.set_ylim(0, 6); ax.axis("off")
    ax.set_title("Side-by-Side Architecture Comparison", fontsize=14, fontweight="bold")
    os.makedirs(folder, exist_ok=True)
    p = os.path.join(folder, "comparison_architecture.png")
    fig.tight_layout(); fig.savefig(p, dpi=150); plt.close(fig)
    return p


def draw_all(folder="diagrams"):
    return [draw_open_source(folder), draw_proprietary(folder), draw_comparison(folder)]
