"""Interactive Plotly charts used by the Streamlit dashboard."""
import plotly.express as px

OS_COLOR = "#2E8B57"
PR_COLOR = "#2F6FDE"
STACK_COLORS = {"Open-Source": OS_COLOR, "Proprietary": PR_COLOR}


def _style(fig):
    fig.update_layout(template="plotly_white", font=dict(family="Segoe UI, Arial", size=13),
                      title_x=0.02, margin=dict(l=20, r=20, t=60, b=20))
    return fig


def total_cost_chart(totals):
    fig = px.bar(totals, x="Stack", y="Yearly_USD", color="Stack", text_auto=",.0f",
                 color_discrete_map=STACK_COLORS,
                 title="Estimated Total Yearly Cost (assumption-based)",
                 labels={"Yearly_USD": "Estimated cost per year (USD)", "Stack": "Technology stack"})
    return _style(fig)


def processing_time_chart(perf):
    fig = px.line(perf, x="Records", y="Total_Time_s", color="Stack", markers=True,
                  color_discrete_map=STACK_COLORS, log_x=True,
                  title="Processing Time vs Dataset Size (local prototype)",
                  labels={"Total_Time_s": "Total processing time (s)",
                          "Records": "Number of records"})
    return _style(fig)


def cost_breakdown_chart(cost_df):
    fig = px.bar(cost_df, x="Category", y="Monthly_USD", color="Stack", barmode="group",
                 color_discrete_map=STACK_COLORS,
                 title="Estimated Monthly Cost Breakdown by Category",
                 labels={"Monthly_USD": "Estimated cost per month (USD)",
                         "Category": "Cost category"})
    return _style(fig)


def department_marks_chart(dept_df):
    fig = px.bar(dept_df, x="Department", y="Average_Marks", color="Department",
                 text_auto=".1f", title="Department-wise Average Marks",
                 labels={"Average_Marks": "Average marks (out of 100)"})
    fig.update_yaxes(range=[0, 100])
    return _style(fig)


def semester_chart(sem_df):
    long = sem_df.melt(id_vars="Semester", value_vars=["Average_Marks", "Average_Attendance"],
                       var_name="Measure", value_name="Value")
    fig = px.line(long, x="Semester", y="Value", color="Measure", markers=True,
                  title="Semester-wise Student Performance",
                  labels={"Value": "Average value (marks / percent)"})
    fig.update_yaxes(range=[0, 100])
    fig.update_xaxes(dtick=1)
    return _style(fig)


def attendance_histogram(df):
    fig = px.histogram(df, x="Attendance", nbins=20, color_discrete_sequence=["#00A6A6"],
                       title="Attendance Distribution",
                       labels={"Attendance": "Attendance (%)", "count": "Number of records"})
    fig.add_vline(x=75, line_dash="dash", line_color="#D63031",
                  annotation_text="75% limit", annotation_position="top")
    fig.update_yaxes(title="Number of records")
    return _style(fig)


def stage_time_chart(perf, records):
    sub = perf[perf["Records"] == records].melt(
        id_vars="Stack", value_vars=["Ingestion_s", "Cleaning_s", "Storage_s", "Analytics_s"],
        var_name="Stage", value_name="Seconds")
    fig = px.bar(sub, x="Stage", y="Seconds", color="Stack", barmode="group",
                 color_discrete_map=STACK_COLORS,
                 title=f"Time by Pipeline Stage ({records:,} records)")
    return _style(fig)
