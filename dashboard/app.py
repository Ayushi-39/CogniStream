

from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="CogniStream | Intelligence Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "raw" / "developer_activity.csv"

# --------------------------------------------------
# CUSTOM THEME
# --------------------------------------------------

st.markdown("""
<style>
.stApp {
    background:
        radial-gradient(ellipse at top left, #18234a 0%, transparent 38%),
        #080d1b;
    color: #f1f5f9;
}
[data-testid="stSidebar"] {
    background: #10182b;
    border-right: 1px solid #263451;
}
.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
}
h1, h2, h3 {
    color: #f8fafc !important;
}
p, label {
    color: #c1cde0;
}
[data-testid="stMetric"] {
    background: linear-gradient(135deg,#192747,#171b39);
    border: 1px solid #35466d;
    padding: 20px;
    border-radius: 16px;
    box-shadow: 0 8px 25px rgba(0,0,0,.18);
}
[data-testid="stMetricLabel"] {
    color: #aebed8 !important;
}
[data-testid="stMetricValue"] {
    color: #ffffff !important;
}
[data-testid="stMetricDelta"] {
    color: #67e8c0 !important;
}
div[data-testid="stTabs"] button {
    color: #c4b5fd;
}
div[data-testid="stTabs"] button[aria-selected="true"] {
    color: #ffffff;
    border-bottom-color: #a78bfa;
}
.stButton button, .stDownloadButton button {
    background: linear-gradient(90deg,#7657e8,#3986d9);
    color: white;
    border: 0;
    border-radius: 9px;
    font-weight: 600;
}
div[data-testid="stDataFrame"] {
    border: 1px solid #2c3c5c;
    border-radius: 12px;
}
.hero {
    background: linear-gradient(110deg,#202b55,#28204f,#153451);
    border: 1px solid #3a4774;
    border-radius: 18px;
    padding: 25px 28px;
    margin-bottom: 25px;
}
.hero p {
    color: #c3d0e6;
    margin-bottom: 0;
}
.small-note {
    color: #91a4c2;
    font-size: 13px;
}
</style>
""", unsafe_allow_html=True)

# --------------------------------------------------
# DATA LOADING
# --------------------------------------------------

@st.cache_data
def load_data():
    if not DATA_PATH.exists():
        raise FileNotFoundError(f"Dataset not found: {DATA_PATH}")

    data = pd.read_csv(DATA_PATH)

    required = [
        "developer_id",
        "session_id",
        "session_date",
        "session_type"
    ]

    missing = [c for c in required if c not in data.columns]

    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    data["session_date"] = pd.to_datetime(
        data["session_date"], errors="coerce"
    )

    numeric_columns = [
        "coding_minutes",
        "planned_tasks",
        "completed_tasks",
        "self_reported_focus",
        "interruptions"
    ]

    for column in numeric_columns:
        if column in data.columns:
            data[column] = pd.to_numeric(
                data[column], errors="coerce"
            )

    return data.dropna(subset=["session_date"])


try:
    df = load_data()
except Exception as error:
    st.error(f"Unable to load dataset: {error}")
    st.stop()

if df.empty:
    st.warning("No valid session records found.")
    st.stop()

# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

st.sidebar.markdown("## ◈ CogniStream")
st.sidebar.caption("Developer Intelligence Platform")
st.sidebar.divider()

st.sidebar.markdown("### Dashboard Filters")

developers = sorted(df["developer_id"].dropna().unique())

selected_developers = st.sidebar.multiselect(
    "Developers",
    developers,
    default=list(developers)
)

session_types = sorted(df["session_type"].dropna().unique())

selected_types = st.sidebar.multiselect(
    "Session Types",
    session_types,
    default=list(session_types)
)

min_date = df["session_date"].min().date()
max_date = df["session_date"].max().date()

selected_dates = st.sidebar.date_input(
    "Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

st.sidebar.divider()
st.sidebar.caption("CogniStream Analytics v2.0")

# --------------------------------------------------
# FILTER DATA
# --------------------------------------------------

filtered_df = df[
    df["developer_id"].isin(selected_developers)
    & df["session_type"].isin(selected_types)
].copy()

if isinstance(selected_dates, (tuple, list)):
    if len(selected_dates) == 2:
        start_date, end_date = selected_dates
    elif len(selected_dates) == 1:
        start_date = end_date = selected_dates[0]
    else:
        start_date = end_date = None
else:
    start_date = end_date = selected_dates

if start_date is not None and end_date is not None:
    filtered_df = filtered_df[
        filtered_df["session_date"].dt.date.between(
            start_date, end_date
        )
    ]

# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.markdown("""
<div class="hero">
    <h1>◈ CogniStream Intelligence</h1>
    <p>Explore developer activity, understand workflow patterns,
    and discover meaningful productivity insights.</p>
</div>
""", unsafe_allow_html=True)

st.caption(
    "Analytics are based on synthetic developer activity data. "
    "They describe recorded patterns and are not definitive "
    "measures of individual productivity."
)

if filtered_df.empty:
    st.warning("No records match the selected filters.")
    st.stop()

# --------------------------------------------------
# KPI CALCULATIONS
# --------------------------------------------------

total_sessions = len(filtered_df)
total_developers = filtered_df["developer_id"].nunique()

coding_hours = (
    filtered_df["coding_minutes"].sum() / 60
    if "coding_minutes" in filtered_df.columns else 0
)

planned_tasks = (
    filtered_df["planned_tasks"].sum()
    if "planned_tasks" in filtered_df.columns else 0
)

completed_tasks = (
    filtered_df["completed_tasks"].sum()
    if "completed_tasks" in filtered_df.columns else 0
)

completion_rate = (
    completed_tasks / planned_tasks * 100
    if planned_tasks > 0 else 0
)

avg_focus = (
    filtered_df["self_reported_focus"].mean()
    if "self_reported_focus" in filtered_df.columns else None
)

# --------------------------------------------------
# KPI SECTION
# --------------------------------------------------

st.markdown("### Performance Overview")

c1, c2, c3, c4 = st.columns(4)

c1.metric("Total Sessions", f"{total_sessions:,}")
c2.metric("Active Developers", f"{total_developers:,}")
c3.metric("Coding Hours", f"{coding_hours:,.1f}")
c4.metric("Task Completion", f"{completion_rate:.1f}%")

st.divider()

# --------------------------------------------------
# NAVIGATION
# --------------------------------------------------

overview, workflow, developers_tab, records = st.tabs([
    "📈 Overview",
    "🎯 Focus & Workflow",
    "👥 Developer Insights",
    "🗂️ Session Records"
])

# --------------------------------------------------
# OVERVIEW
# --------------------------------------------------

with overview:

    st.subheader("Activity Overview")

    left, right = st.columns(2)

    with left:
        st.markdown("#### Session Distribution")

        session_counts = (
            filtered_df["session_type"]
            .value_counts()
            .rename_axis("Session Type")
            .reset_index(name="Sessions")
        )

        fig = px.pie(
            session_counts,
            names="Session Type",
            values="Sessions",
            hole=0.62,
            template="plotly_dark",
            color_discrete_sequence=px.colors.sequential.Purples_r
        )

        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            legend_title_text="Session Type"
        )

        st.plotly_chart(fig, use_container_width=True)

    with right:
        st.markdown("#### Daily Activity")

        daily = (
            filtered_df.groupby(
                filtered_df["session_date"].dt.date
            )
            .size()
            .reset_index(name="Sessions")
        )

        daily.columns = ["Date", "Sessions"]

        fig = px.area(
            daily,
            x="Date",
            y="Sessions",
            markers=True,
            template="plotly_dark",
            color_discrete_sequence=["#8b7cf6"]
        )

        fig.update_traces(
            line_width=3,
            fillcolor="rgba(139,124,246,0.15)"
        )

        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)"
        )

        st.plotly_chart(fig, use_container_width=True)

    st.markdown("#### Seven-Day Activity Trend")

    daily["7-Day Average"] = (
        daily["Sessions"].rolling(7, min_periods=1).mean()
    )

    trend = px.line(
        daily,
        x="Date",
        y=["Sessions", "7-Day Average"],
        markers=True,
        template="plotly_dark",
        color_discrete_sequence=["#60a5fa", "#c084fc"]
    )

    trend.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        legend_title_text="Activity"
    )

    st.plotly_chart(trend, use_container_width=True)

    if planned_tasks > 0:
        st.markdown("#### Task Delivery")

        remaining = max(planned_tasks - completed_tasks, 0)

        task_data = pd.DataFrame({
            "Status": ["Completed", "Remaining"],
            "Tasks": [completed_tasks, remaining]
        })

        task_fig = px.bar(
            task_data,
            x="Status",
            y="Tasks",
            color="Status",
            text="Tasks",
            template="plotly_dark",
            color_discrete_map={
                "Completed": "#8b7cf6",
                "Remaining": "#3b82f6"
            }
        )

        task_fig.update_layout(
            showlegend=False,
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)"
        )

        st.plotly_chart(task_fig, use_container_width=True)

# --------------------------------------------------
# FOCUS AND WORKFLOW
# --------------------------------------------------

with workflow:

    st.subheader("Focus & Workflow Intelligence")

    left, right = st.columns(2)

    with left:
        if "self_reported_focus" in filtered_df.columns:

            focus_values = filtered_df["self_reported_focus"].dropna()

            if not focus_values.empty:
                st.metric(
                    "Average Focus Score",
                    f"{focus_values.mean():.2f} / 10"
                )

                focus_data = (
                    filtered_df.groupby("session_type")
                    ["self_reported_focus"]
                    .mean()
                    .reset_index()
                )

                fig = px.bar(
                    focus_data,
                    x="session_type",
                    y="self_reported_focus",
                    color="self_reported_focus",
                    template="plotly_dark",
                    color_continuous_scale="Purples"
                )

                fig.update_layout(
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)"
                )

                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No focus values available.")

    with right:
        if "interruptions" in filtered_df.columns:

            interruption_values = filtered_df["interruptions"].dropna()

            if not interruption_values.empty:
                st.metric(
                    "Average Interruptions",
                    f"{interruption_values.mean():.2f}"
                )

                interruption_data = (
                    filtered_df.groupby("session_type")
                    ["interruptions"]
                    .mean()
                    .reset_index()
                )

                fig = px.bar(
                    interruption_data,
                    x="session_type",
                    y="interruptions",
                    color="interruptions",
                    template="plotly_dark",
                    color_continuous_scale="Blues"
                )

                fig.update_layout(
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)"
                )

                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No interruption values available.")

    st.markdown("#### Coding Time by Session Type")

    if "coding_minutes" in filtered_df.columns:

        coding_data = (
            filtered_df.groupby("session_type")
            ["coding_minutes"]
            .mean()
            .reset_index()
        )

        fig = px.bar(
            coding_data,
            x="session_type",
            y="coding_minutes",
            text_auto=".1f",
            template="plotly_dark",
            color_discrete_sequence=["#8b7cf6"]
        )

        fig.update_layout(
            yaxis_title="Average Coding Minutes",
            xaxis_title="Session Type",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)"
        )

        st.plotly_chart(fig, use_container_width=True)

# --------------------------------------------------
# DEVELOPER INSIGHTS
# --------------------------------------------------

with developers_tab:

    st.subheader("Developer Performance Insights")

    aggregations = {
        "Sessions": ("session_id", "count")
    }

    if "coding_minutes" in filtered_df.columns:
        aggregations["Coding Minutes"] = (
            "coding_minutes", "sum"
        )

    if "completed_tasks" in filtered_df.columns:
        aggregations["Completed Tasks"] = (
            "completed_tasks", "sum"
        )

    developer_summary = (
        filtered_df.groupby("developer_id")
        .agg(**aggregations)
        .reset_index()
        .sort_values("Sessions", ascending=False)
    )

    if "Coding Minutes" in developer_summary.columns:
        developer_summary["Coding Hours"] = (
            developer_summary["Coding Minutes"] / 60
        ).round(2)

    st.markdown("#### Developer Leaderboard")

    st.dataframe(
        developer_summary,
        use_container_width=True,
        hide_index=True
    )

    metric = (
        "Coding Minutes"
        if "Coding Minutes" in developer_summary.columns
        else "Sessions"
    )

    fig = px.bar(
        developer_summary.sort_values(metric, ascending=True),
        x=metric,
        y="developer_id",
        orientation="h",
        color=metric,
        template="plotly_dark",
        color_continuous_scale="Purples",
        title=f"Developer Comparison by {metric}"
    )

    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        yaxis_title="Developer"
    )

    st.plotly_chart(fig, use_container_width=True)

    if "coding_minutes" in filtered_df.columns:
        st.markdown("#### Coding Time Distribution")

        fig = px.box(
            filtered_df,
            x="developer_id",
            y="coding_minutes",
            color="developer_id",
            template="plotly_dark",
            title="Coding Minutes Across Developers"
        )

        fig.update_layout(
            showlegend=False,
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)"
        )

        st.plotly_chart(fig, use_container_width=True)

# --------------------------------------------------
# SESSION RECORDS
# --------------------------------------------------

with records:

    st.subheader("Explore Session Records")

    search = st.text_input(
        "Search records",
        placeholder="Search developer, session ID or session type..."
    )

    display_df = filtered_df.copy()

    if search:
        searchable = display_df.astype(str).agg(" ".join, axis=1)

        display_df = display_df[
            searchable.str.contains(
                search,
                case=False,
                na=False,
                regex=False
            )
        ]

    st.caption(f"{len(display_df):,} matching records")

    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True
    )

    csv_data = display_df.to_csv(index=False).encode("utf-8")

    st.download_button(
        "⬇️ Download Filtered CSV",
        data=csv_data,
        file_name="cognistream_activity.csv",
        mime="text/csv"
    )

# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.markdown("""
<div style="text-align:center;color:#8294b2;padding:12px">
    ◈ <b>CogniStream</b> · Developer Intelligence Platform<br>
    <span style="font-size:12px">
    Built with Python · Streamlit · Pandas · Plotly
    </span>
</div>
""", unsafe_allow_html=True)
