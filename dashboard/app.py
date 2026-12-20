from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="CogniStream | Developer Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --------------------------------------------------
# PROJECT PATHS
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = PROJECT_ROOT / "data" / "raw" / "developer_activity.csv"

# --------------------------------------------------
# CUSTOM STYLING
# --------------------------------------------------

st.markdown("""
<style>
    .stApp {
        background-color: #0e1117;
    }

    [data-testid="stMetric"] {
        background-color: #1b2333;
        border: 1px solid #303b50;
        padding: 18px;
        border-radius: 12px;
    }

    [data-testid="stMetricLabel"] {
        color: #aab8cc;
    }

    [data-testid="stMetricValue"] {
        color: #ffffff;
    }

    h1, h2, h3 {
        color: #f1f5f9;
    }

    .subtitle {
        color: #9caec4;
        font-size: 15px;
    }
</style>
""", unsafe_allow_html=True)

# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

@st.cache_data
def load_data():
    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"Dataset not found: {DATA_PATH}"
        )

    df = pd.read_csv(DATA_PATH)

    required_columns = [
        "developer_id",
        "session_id",
        "session_date",
        "session_type"
    ]

    missing_columns = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    df["session_date"] = pd.to_datetime(
        df["session_date"], errors="coerce"
    )

    return df.dropna(subset=["session_date"])


try:
    df = load_data()
except Exception as error:
    st.error(f"Unable to load dataset: {error}")
    st.stop()

# --------------------------------------------------
# SIDEBAR FILTERS
# --------------------------------------------------

st.sidebar.title("⚙️ Dashboard Filters")
st.sidebar.caption("Customize your analytics view")

developers = sorted(df["developer_id"].dropna().unique())

selected_developers = st.sidebar.multiselect(
    "Select Developers",
    options=developers,
    default=developers
)

session_types = sorted(df["session_type"].dropna().unique())

selected_types = st.sidebar.multiselect(
    "Session Types",
    options=session_types,
    default=session_types
)

min_date = df["session_date"].min().date()
max_date = df["session_date"].max().date()

selected_dates = st.sidebar.date_input(
    "Select Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

# --------------------------------------------------
# APPLY FILTERS
# --------------------------------------------------

filtered_df = df.copy()

filtered_df = filtered_df[
    filtered_df["developer_id"].isin(selected_developers)
]

filtered_df = filtered_df[
    filtered_df["session_type"].isin(selected_types)
]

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
        (filtered_df["session_date"].dt.date >= start_date)
        & (filtered_df["session_date"].dt.date <= end_date)
    ]
# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.title("📊 CogniStream")
st.markdown(
    '<p class="subtitle">Developer Activity & Productivity Analytics Dashboard</p>',
    unsafe_allow_html=True
)

st.info(
    "This dashboard uses a synthetic developer activity dataset. "
    "Activity metrics are descriptive and should not be treated "
    "as definitive measures of individual productivity."
)

if filtered_df.empty:
    st.warning("No records match the selected filters.")
    st.stop()

# --------------------------------------------------
# KPI CALCULATIONS
# --------------------------------------------------

total_sessions = len(filtered_df)

total_developers = filtered_df["developer_id"].nunique()

if "coding_minutes" in filtered_df.columns:
    total_coding_hours = (
        filtered_df["coding_minutes"].sum() / 60
    )
else:
    total_coding_hours = 0

if (
    "planned_tasks" in filtered_df.columns
    and "completed_tasks" in filtered_df.columns
):
    planned_tasks = filtered_df["planned_tasks"].sum()
    completed_tasks = filtered_df["completed_tasks"].sum()

    completion_rate = (
        completed_tasks / planned_tasks * 100
        if planned_tasks > 0 else 0
    )
else:
    completion_rate = 0

# --------------------------------------------------
# KPI CARDS
# --------------------------------------------------

st.subheader("Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Sessions",
    f"{total_sessions:,}"
)

col2.metric(
    "Active Developers",
    f"{total_developers:,}"
)

col3.metric(
    "Coding Hours",
    f"{total_coding_hours:,.1f} hrs"
)

col4.metric(
    "Task Completion",
    f"{completion_rate:.1f}%"
)

st.divider()

# --------------------------------------------------
# SESSION ANALYSIS
# --------------------------------------------------

st.subheader("Session Analysis")

left, right = st.columns(2)

with left:
    st.markdown("#### Session Type Distribution")

    session_counts = (
        filtered_df["session_type"]
        .value_counts()
        .reset_index()
    )

    session_counts.columns = ["Session Type", "Sessions"]

    fig_sessions = px.pie(
        session_counts,
        names="Session Type",
        values="Sessions",
        hole=0.55,
        template="plotly_dark"
    )

    fig_sessions.update_layout(
        margin=dict(t=20, b=20, l=10, r=10),
        legend_title_text="Session Type"
    )

    st.plotly_chart(
        fig_sessions,
        width="stretch"
    )

with right:
    st.markdown("#### Daily Session Activity")

    daily_activity = (
        filtered_df.groupby(
            filtered_df["session_date"].dt.date
        )
        .size()
        .reset_index(name="Sessions")
    )

    daily_activity.columns = ["Date", "Sessions"]

    fig_daily = px.line(
        daily_activity,
        x="Date",
        y="Sessions",
        markers=True,
        template="plotly_dark"
    )

    fig_daily.update_layout(
        margin=dict(t=20, b=20, l=10, r=10)
    )

    st.plotly_chart(
        fig_daily,
        width="stretch"
    )

st.divider()

# --------------------------------------------------
# DEVELOPER ANALYSIS
# --------------------------------------------------

st.subheader("Developer Activity Analysis")

if "coding_minutes" in filtered_df.columns:

    developer_summary = (
        filtered_df.groupby("developer_id")
        .agg(
            Sessions=("session_id", "count"),
            Coding_Minutes=("coding_minutes", "sum")
        )
        .reset_index()
        .sort_values("Coding_Minutes", ascending=False)
    )

    fig_developers = px.bar(
        developer_summary,
        x="developer_id",
        y="Coding_Minutes",
        color="Coding_Minutes",
        template="plotly_dark",
        labels={
            "developer_id": "Developer",
            "Coding_Minutes": "Coding Minutes"
        }
    )

    fig_developers.update_layout(
        margin=dict(t=20, b=20, l=10, r=10),
        coloraxis_showscale=False
    )

    st.plotly_chart(
        fig_developers,
        width="stretch"
    )

st.divider()

# --------------------------------------------------
# FOCUS AND INTERRUPTIONS
# --------------------------------------------------

st.subheader("Focus & Interruption Analysis")

focus_col, interruption_col = st.columns(2)

with focus_col:
    if "self_reported_focus" in filtered_df.columns:
        st.markdown("#### Average Focus Score")

        avg_focus = filtered_df["self_reported_focus"].mean()

        st.metric(
            "Average Focus",
            f"{avg_focus:.2f} / 10"
        )

        focus_data = (
            filtered_df.groupby("session_type")
            ["self_reported_focus"]
            .mean()
            .reset_index()
        )

        fig_focus = px.bar(
            focus_data,
            x="session_type",
            y="self_reported_focus",
            template="plotly_dark",
            labels={
                "session_type": "Session Type",
                "self_reported_focus": "Average Focus"
            }
        )

        st.plotly_chart(
            fig_focus,
            width="stretch"
        )

with interruption_col:
    if "interruptions" in filtered_df.columns:
        st.markdown("#### Interruption Analysis")

        avg_interruptions = filtered_df["interruptions"].mean()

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

        fig_interruptions = px.bar(
            interruption_data,
            x="session_type",
            y="interruptions",
            template="plotly_dark",
            labels={
                "session_type": "Session Type",
                "interruptions": "Average Interruptions"
            }
        )

        st.plotly_chart(
            fig_interruptions,
            width="stretch"
        )

st.divider()

# --------------------------------------------------
# DATA TABLE
# --------------------------------------------------

st.subheader("Developer Activity Records")

st.caption(
    f"Showing {len(filtered_df):,} records after applying filters."
)

st.dataframe(
    filtered_df,
    width="stretch",
    hide_index=True
)

csv_data = filtered_df.to_csv(index=False).encode("utf-8")

st.download_button(
    label="⬇️ Download Filtered Data",
    data=csv_data,
    file_name="cognistream_filtered_activity.csv",
    mime="text/csv"
)

# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "CogniStream | Developer Activity Analytics | "
    "Built with Python, Streamlit, Pandas and Plotly"
)




