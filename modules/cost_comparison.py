"""
Module 5 / 7 - Stack Comparison and Cost Estimation
---------------------------------------------------
IMPORTANT
All money values below are ILLUSTRATIVE PLANNING ASSUMPTIONS chosen by the
project team. They are NOT official vendor prices and NOT real expenses.
Before using them for a real decision, check current prices on the vendor's
official pricing page / calculator and replace the numbers.
Currency: US dollars (USD) with an editable INR conversion rate.

Both stacks are costed for the SAME workload (see COMMON_WORKLOAD).
"""
import copy
import pandas as pd

COMMON_WORKLOAD = {
    "students": 5000,              # students in the college
    "records_per_year": 250_000,   # student-subject records stored per year
    "storage_gb": 20,              # database + backups + raw files
    "pipeline_runs_per_month": 30, # one daily batch pipeline
    "dashboard_users": 25,         # staff who view the dashboard
    "years": 3,                    # planning horizon
    "inr_per_usd": 85.0,           # editable conversion assumption
}

# Every number is an editable assumption (USD per month unless stated).
DEFAULT_ASSUMPTIONS = {
    "Open-Source": {
        "licensing_per_user": 0.0,          # Python, Pandas, PostgreSQL, Airflow, Metabase OSS
        "server_vm_per_month": 40.0,        # one self-managed Linux VM / on-prem server share
        "storage_per_gb": 0.10,
        "admin_hours_per_month": 20.0,      # DBA / engineer time to patch, back up, monitor
        "admin_hourly_rate": 10.0,
        "support_per_month": 15.0,          # optional paid consultant / community-help budget
        "per_pipeline_run": 0.0,
    },
    "Proprietary": {
        "licensing_per_user": 10.0,         # Power BI-style per-user licence (placeholder)
        "server_vm_per_month": 25.0,        # managed database tier (placeholder)
        "storage_per_gb": 0.12,
        "admin_hours_per_month": 6.0,       # vendor manages patching & backups
        "admin_hourly_rate": 10.0,
        "support_per_month": 30.0,          # vendor support plan (placeholder)
        "per_pipeline_run": 0.05,           # orchestration charge per run (placeholder)
    },
}

CATEGORIES = ["Software / Licensing", "Infrastructure", "Storage",
              "Maintenance", "Technical Support"]


def get_default_assumptions():
    return copy.deepcopy(DEFAULT_ASSUMPTIONS)


def get_default_workload():
    return dict(COMMON_WORKLOAD)


def _validate(assumptions, workload):
    for stack, values in assumptions.items():
        for key, val in values.items():
            if val < 0:
                raise ValueError(f"Assumption '{key}' for {stack} cannot be negative")
    for key, val in workload.items():
        if val < 0:
            raise ValueError(f"Workload value '{key}' cannot be negative")


def estimate_costs(assumptions=None, workload=None):
    """Monthly and yearly estimated cost per category for each stack.

    Returns a DataFrame: Stack, Category, Monthly_USD, Yearly_USD.
    """
    assumptions = assumptions or get_default_assumptions()
    workload = workload or get_default_workload()
    _validate(assumptions, workload)

    rows = []
    for stack, a in assumptions.items():
        monthly = {
            "Software / Licensing": a["licensing_per_user"] * workload["dashboard_users"]
                                    + a["per_pipeline_run"] * workload["pipeline_runs_per_month"],
            "Infrastructure": a["server_vm_per_month"],
            "Storage": a["storage_per_gb"] * workload["storage_gb"],
            "Maintenance": a["admin_hours_per_month"] * a["admin_hourly_rate"],
            "Technical Support": a["support_per_month"],
        }
        for cat in CATEGORIES:
            rows.append({"Stack": stack, "Category": cat,
                         "Monthly_USD": round(monthly[cat], 2),
                         "Yearly_USD": round(monthly[cat] * 12, 2)})
    return pd.DataFrame(rows)


def total_costs(cost_df, workload=None):
    """Totals per stack: monthly, yearly, multi-year and INR."""
    workload = workload or get_default_workload()
    t = cost_df.groupby("Stack", as_index=False)[["Monthly_USD", "Yearly_USD"]].sum()
    t["Multi_Year_USD"] = (t["Yearly_USD"] * workload["years"]).round(2)
    t["Yearly_INR"] = (t["Yearly_USD"] * workload["inr_per_usd"]).round(0)
    t["Cost_Per_Student_Per_Year_USD"] = (
        t["Yearly_USD"] / max(workload["students"], 1)).round(3)
    return t.round(2)


def cost_breakdown_table(cost_df):
    """Pivot: categories as rows, stacks as columns (monthly)."""
    return cost_df.pivot(index="Category", columns="Stack", values="Monthly_USD").reindex(CATEGORIES)


def break_even_note(totals):
    """Plain-language statement of which stack is cheaper under current assumptions."""
    t = totals.set_index("Stack")["Yearly_USD"]
    cheaper = t.idxmin()
    diff = abs(t.iloc[0] - t.iloc[1])
    return (f"Under the current ASSUMPTIONS, the {cheaper} stack is estimated to be cheaper by "
            f"about ${diff:,.2f} per year. This is an estimate, not a vendor quote.")


# ------------------------------------------------------------------ qualitative
# 1 (weak) - 5 (strong). Team judgement based on typical characteristics.
# These are opinions for discussion, NOT measured values.
QUALITATIVE_SCORES = {
    "Licensing": {"Open-Source": "Free open licences (e.g. Apache 2.0, PostgreSQL licence)",
                  "Proprietary": "Commercial licence / subscription; vendor terms apply"},
    "Infrastructure requirement": {"Open-Source": "Must provision & manage own server(s)",
                                   "Proprietary": "Cloud managed services; needs internet & subscription"},
    "Technical support": {"Open-Source": "Community forums; paid support optional",
                          "Proprietary": "Vendor SLA-backed support plans"},
}
SCORES_1_TO_5 = {
    "Scalability": {"Open-Source": 3, "Proprietary": 5},
    "Interoperability": {"Open-Source": 5, "Proprietary": 3},
    "Ease of maintenance": {"Open-Source": 2, "Proprietary": 4},
    "Vendor independence": {"Open-Source": 5, "Proprietary": 2},
    "Setup speed for beginners": {"Open-Source": 3, "Proprietary": 4},
}


def build_comparison_table(cost_totals=None, perf_df=None):
    """Combined comparison table (rows = criteria)."""
    rows = []
    for crit, v in QUALITATIVE_SCORES.items():
        rows.append([crit, v["Open-Source"], v["Proprietary"], "Descriptive"])
    for crit, v in SCORES_1_TO_5.items():
        rows.append([crit, f'{v["Open-Source"]} / 5', f'{v["Proprietary"]} / 5',
                     "Team judgement (1-5)"])
    if cost_totals is not None:
        t = cost_totals.set_index("Stack")
        rows.append(["Estimated total cost (per year)",
                     f'${t.loc["Open-Source", "Yearly_USD"]:,.0f}',
                     f'${t.loc["Proprietary", "Yearly_USD"]:,.0f}', "Estimate (assumption-based)"])
    if perf_df is not None and len(perf_df):
        last = perf_df[perf_df["Records"] == perf_df["Records"].max()].set_index("Stack")
        n = int(perf_df["Records"].max())
        rows.append([f"Processing time ({n:,} records)",
                     f'{last.loc["Open-Source", "Total_Time_s"]:.3f} s',
                     f'{last.loc["Proprietary", "Total_Time_s"]:.3f} s',
                     "Local prototype timing (simulation)"])
    return pd.DataFrame(rows, columns=["Criteria", "Open-Source Stack",
                                       "Proprietary Stack (simulated)", "Basis"])
