
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

# PAGE CONFIGURATION
st.set_page_config(
    page_title="CogniStream | Developer Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = PROJECT_ROOT / "data" / "raw" / "developer_activity.csv"

# CUSTOM STYLING
st.markdown("""
<style>
.stApp {
    background: #0b1020;
}
[data-testid="stSidebar"] {
    background: #111a2e;
}
[data-testid="stMetric"] {
    background: linear-gradient(145deg, #17243a, #121c30);
    border: 1px solid #2b3b56;
    padding: 18px;
    border-radius: 14px;
}
[data-testid="stMetricLabel"] {
    color: #a9bad2;
}
[data-testid="stMetricValue"] {
    color: #ffffff;
}
h1, h2, h3 {
    color: #f1f5f9;
}
.subtitle {
    color: #9fb0c8;
    font-size: 16px;
}
</style>
""", unsafe_allow_html=True)

# LOAD DATA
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
        raise ValueError(f"Missing columns: {missing}")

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

# SIDEBAR FILTERS
st.sidebar.title("⚙️ Dashboard Controls")
st.sidebar.caption("Customize your analytics")

developers = sorted(df["developer_id"].dropna().unique())

selected_developers = st.sidebar.multiselect(
    "Select Developers",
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

# HEADER
st.title("📊 CogniStream")
st.markdown(
    '<p class="subtitle">Developer Activity & Productivity Analytics</p>',
    unsafe_allow_html=True
)

st.info(
    "This dashboard uses a synthetic developer activity dataset. "
    "Metrics are descriptive and not definitive productivity measures."
)

if filtered_df.empty:
    st.warning("No records match your selected filters.")
    st.stop()

# KPI CALCULATIONS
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

# NAVIGATION
overview, workflow, developer_tab, records = st.tabs([
    "📈 Overview",
    "🎯 Focus & Workflow",
    "👥 Developers",
    "🗂️ Session Records"
])

# OVERVIEW
with overview:

    st.subheader("Dashboard Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Sessions", f"{total_sessions:,}")
    col2.metric("Active Developers", f"{total_developers:,}")
    col3.metric("Coding Hours", f"{coding_hours:.1f}")
    col4.metric("Task Completion", f"{completion_rate:.1f}%")

    st.divider()

    left, right = st.columns(2)

    with left:
        st.markdown("### Session Type Distribution")

        session_counts = (
            filtered_df["session_type"]
            .value_counts()
            .reset_index()
        )

        session_counts.columns = ["Session Type", "Sessions"]

        fig = px.pie(
            session_counts,
            names="Session Type",
            values="Sessions",
            hole=0.55,
            template="plotly_dark"
        )

        st.plotly_chart(fig, use_container_width=True)

    with right:
        st.markdown("### Daily Activity")

        daily = (
            filtered_df.groupby(
                filtered_df["session_date"].dt.date
            )
            .size()
            .reset_index(name="Sessions")
        )

        daily.columns = ["Date", "Sessions"]

        fig = px.line(
            daily,
            x="Date",
            y="Sessions",
            markers=True,
            template="plotly_dark"
        )

        st.plotly_chart(fig, use_container_width=True)

    st.markdown("### Seven-Day Activity Trend")

    daily["7-Day Average"] = (
        daily["Sessions"].rolling(7, min_periods=1).mean()
    )

    fig = px.line(
        daily,
        x="Date",
        y=["Sessions", "7-Day Average"],
        markers=True,
        template="plotly_dark"
    )

    st.plotly_chart(fig, use_container_width=True)

    if planned_tasks > 0:
        st.markdown("### Task Delivery")

        task_data = pd.DataFrame({
            "Status": ["Completed", "Remaining"],
            "Tasks": [
                completed_tasks,
                max(planned_tasks - completed_tasks, 0)
            ]
        })

        fig = px.bar(
            task_data,
            x="Status",
            y="Tasks",
            color="Status",
            template="plotly_dark"
        )

        st.plotly_chart(fig, use_container_width=True)

# FOCUS AND WORKFLOW
with workflow:

    st.subheader("Focus & Workflow Analysis")

    left, right = st.columns(2)

    with left:
        if "self_reported_focus" in filtered_df.columns:

            st.markdown("### Average Focus")

            avg_focus = filtered_df[
                "self_reported_focus"
            ].mean()

            st.metric(
                "Focus Score",
                f"{avg_focus:.2f} / 10"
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
                template="plotly_dark"
            )

            st.plotly_chart(fig, use_container_width=True)

    with right:
        if "interruptions" in filtered_df.columns:

            st.markdown("### Interruptions")

            avg_interruptions = filtered_df[
                "interruptions"
            ].mean()

            st.metric(
                "Average Interruptions",
                f"{avg_interruptions:.2f}"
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
                template="plotly_dark"
            )

            st.plotly_chart(fig, use_container_width=True)

# DEVELOPER INSIGHTS
with developer_tab:

    st.subheader("Developer Performance Comparison")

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
        developer_summary,
        x="developer_id",
        y=metric,
        color=metric,
        template="plotly_dark",
        title=f"Developer Comparison: {metric}"
    )

    st.plotly_chart(fig, use_container_width=True)

# SESSION RECORDS
with records:

    st.subheader("Session Records")

    search = st.text_input(
        "Search session records",
        placeholder="Enter developer, session ID or session type"
    )

    display_df = filtered_df.copy()

    if search:
        searchable = display_df.astype(str).agg(" ".join, axis=1)
        display_df = display_df[
            searchable.str.contains(
                search, case=False, na=False
            )
        ]

    st.caption(f"Showing {len(display_df):,} records")

    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True
    )

    csv_data = display_df.to_csv(index=False).encode("utf-8")

    st.download_button(
        "⬇️ Download CSV",
        data=csv_data,
        file_name="cognistream_activity.csv",
        mime="text/csv"
    )

# FOOTER
st.divider()

st.caption(
    "CogniStream | Developer Analytics | "
    "Python • Streamlit • Pandas • Plotly"
)
