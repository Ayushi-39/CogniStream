import streamlit as st
from src.analytics.flow_state import (
    classify_flow_states,
    get_flow_state_summary,
)
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


# ==========================================================
# CONFIGURATION
# ==========================================================

st.set_page_config(
    page_title="CogniStream | Intelligence Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "raw" / "developer_activity.csv"


# ==========================================================
# CUSTOM THEME
# ==========================================================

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
    background: linear-gradient(135deg, #192747, #171b39);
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
    background: linear-gradient(90deg, #7657e8, #3986d9);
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
    background: linear-gradient(110deg, #202b55, #28204f, #153451);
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


# ==========================================================
# DATA LOADING
# ==========================================================

@st.cache_data
def load_data():

    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"Dataset not found: {DATA_PATH}"
        )

    data = pd.read_csv(DATA_PATH)

    required_columns = [
        "developer_id",
        "session_id",
        "session_date",
        "session_type"
    ]

    missing = [
        column for column in required_columns
        if column not in data.columns
    ]

    if missing:
        raise ValueError(
            f"Missing required columns: {missing}"
        )

    data["session_date"] = pd.to_datetime(
        data["session_date"],
        errors="coerce"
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
                data[column],
                errors="coerce"
            )

    data = data.dropna(
        subset=["session_date", "developer_id"]
    )

    return data


try:
    df = load_data()

except Exception as error:
    st.error(f"Unable to load dataset: {error}")
    st.stop()


if df.empty:
    st.warning("No valid session records found.")
    st.stop()


# ==========================================================
# SIDEBAR
# ==========================================================

st.sidebar.markdown("## ◈ CogniStream")
st.sidebar.caption("Developer Intelligence Platform")
st.sidebar.divider()

st.sidebar.markdown("### Dashboard Filters")

developers = sorted(
    df["developer_id"].dropna().unique().tolist(),
    key=str
)

selected_developers = st.sidebar.multiselect(
    "Select Developers",
    developers,
    default=developers
)

session_types = sorted(
    df["session_type"].dropna().unique().tolist(),
    key=str
)

selected_types = st.sidebar.multiselect(
    "Select Session Types",
    session_types,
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

st.sidebar.divider()

st.sidebar.caption("CogniStream Analytics v3.0")
st.sidebar.caption("Interactive Developer Analytics")


# ==========================================================
# FILTER DATA
# ==========================================================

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
            start_date,
            end_date
        )
    ]


# ==========================================================
# HEADER
# ==========================================================

st.markdown("""
<div class="hero">
    <h1>◈ CogniStream Intelligence</h1>
    <p>
        Understand developer activity, discover workflow patterns,
        and explore data-driven productivity insights.
    </p>
</div>
""", unsafe_allow_html=True)

st.caption(
    "Analytics are based on recorded developer activity data. "
    "Productivity scores are comparative indicators, not "
    "definitive measures of individual performance."
)

if filtered_df.empty:
    st.warning("No records match your selected filters.")
    st.stop()


# ==========================================================
# KPI CALCULATIONS
# ==========================================================

total_sessions = len(filtered_df)

total_developers = filtered_df[
    "developer_id"
].nunique()

coding_hours = (
    filtered_df["coding_minutes"].sum() / 60
    if "coding_minutes" in filtered_df.columns
    else 0
)

planned_tasks = (
    filtered_df["planned_tasks"].sum()
    if "planned_tasks" in filtered_df.columns
    else 0
)

completed_tasks = (
    filtered_df["completed_tasks"].sum()
    if "completed_tasks" in filtered_df.columns
    else 0
)

completion_rate = (
    completed_tasks / planned_tasks * 100
    if planned_tasks > 0
    else 0
)

avg_focus = (
    filtered_df["self_reported_focus"].mean()
    if "self_reported_focus" in filtered_df.columns
    else None
)


# ==========================================================
# KPI SECTION
# ==========================================================

st.markdown("### Performance Overview")

c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "Total Sessions",
    f"{total_sessions:,}"
)

c2.metric(
    "Active Developers",
    f"{total_developers:,}"
)

c3.metric(
    "Coding Hours",
    f"{coding_hours:,.1f}"
)

c4.metric(
    "Task Completion",
    f"{completion_rate:.1f}%"
)

st.divider()


# ==========================================================
# NAVIGATION
# ==========================================================

overview, workflow, developers_tab, records = st.tabs([
    "📈 Overview",
    "🎯 Focus & Workflow",
    "👥 Developer Insights",
    "🗂️ Session Records"
])


# ==========================================================
# OVERVIEW TAB
# ==========================================================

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

        st.plotly_chart(
            fig,
            width="stretch"
        )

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

        st.plotly_chart(
            fig,
            width="stretch"
        )

    st.markdown("#### Seven-Day Activity Trend")

    daily["7-Day Average"] = (
        daily["Sessions"].rolling(
            7,
            min_periods=1
        ).mean()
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

    st.plotly_chart(
        trend,
        width="stretch"
    )

    if planned_tasks > 0:

        st.markdown("#### Task Delivery")

        remaining = max(
            planned_tasks - completed_tasks,
            0
        )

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

        st.plotly_chart(
            task_fig,
            width="stretch"
        )


# ==========================================================
# FOCUS AND WORKFLOW TAB
# ==========================================================

with workflow:

    st.subheader("Focus & Workflow Intelligence")

    left, right = st.columns(2)

    with left:

        if "self_reported_focus" in filtered_df.columns:

            focus_values = (
                filtered_df["self_reported_focus"].dropna()
            )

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
                    color_continuous_scale="Purples",
                    title="Average Focus by Session Type"
                )

                fig.update_layout(
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)"
                )

                st.plotly_chart(
                    fig,
                    width="stretch"
                )

            else:
                st.info("No focus values available.")

        else:
            st.info("Focus data is not available.")

    with right:

        if "interruptions" in filtered_df.columns:

            interruption_values = (
                filtered_df["interruptions"].dropna()
            )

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
                    color_continuous_scale="Blues",
                    title="Average Interruptions by Session Type"
                )

                fig.update_layout(
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)"
                )

                st.plotly_chart(
                    fig,
                    width="stretch"
                )

            else:
                st.info("No interruption values available.")

        else:
            st.info("Interruption data is not available.")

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
            color_discrete_sequence=["#8b7cf6"],
            title="Average Coding Time"
        )

        fig.update_layout(
            yaxis_title="Average Coding Minutes",
            xaxis_title="Session Type",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)"
        )

        st.plotly_chart(
            fig,
            width="stretch"
        )

    else:
        st.info("Coding-time data is not available.")

    # ------------------------------------------------------
    # NEW FEATURE: DEVELOPER FLOW-STATE ANALYTICS
    # ------------------------------------------------------

    st.divider()

    st.markdown("### 🧠 Developer Flow-State Analytics")

    st.caption(
        "Session classifications based on self-reported focus, "
        "interruptions and context switches."
    )

    flow_state_df = classify_flow_states(filtered_df)

    flow_summary = get_flow_state_summary(flow_state_df)

    deep_count = int(
        flow_summary.loc[
            flow_summary["Flow State"] == "Deep Focus",
            "Sessions"
        ].iloc[0]
    )

    moderate_count = int(
        flow_summary.loc[
            flow_summary["Flow State"] == "Moderate Focus",
            "Sessions"
        ].iloc[0]
    )

    interrupted_count = int(
        flow_summary.loc[
            flow_summary["Flow State"] == "Interrupted",
            "Sessions"
        ].iloc[0]
    )

    metric1, metric2, metric3 = st.columns(3)

    metric1.metric("🟢 Deep Focus", deep_count)
    metric2.metric("🟡 Moderate Focus", moderate_count)
    metric3.metric("🔴 Interrupted", interrupted_count)

    left, right = st.columns(2)

    with left:

        st.markdown("#### Flow-State Distribution")

        fig = px.pie(
            flow_summary,
            names="Flow State",
            values="Sessions",
            hole=0.58,
            template="plotly_dark",
            color="Flow State",
            color_discrete_map={
                "Deep Focus": "#22c55e",
                "Moderate Focus": "#eab308",
                "Interrupted": "#ef4444"
            }
        )

        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)"
        )

        st.plotly_chart(
            fig,
            width="stretch"
        )

    with right:

        st.markdown("#### Flow-State Summary")

        st.dataframe(
            flow_summary,
            width="stretch",
            hide_index=True
        )

        insufficient = int(
            (
                flow_state_df["flow_state"]
                == "Insufficient Data"
            ).sum()
        )

        st.metric(
            "Sessions with Insufficient Data",
            insufficient
        )

    st.markdown("#### Session-Level Flow-State Records")

    st.dataframe(
        flow_state_df[
            [
                "developer_id",
                "session_id",
                "session_date",
                "self_reported_focus",
                "interruptions",
                "context_switches",
                "flow_state"
            ]
        ],
        width="stretch",
        hide_index=True
    )

    st.caption(
        "Note: These are heuristic classifications for exploratory "
        "analytics, not scientifically validated measurements "
        "or diagnoses of mental states."
    )
# ==========================================================
# DEVELOPER INSIGHTS TAB
# ==========================================================

with developers_tab:

    st.subheader("Developer Performance Insights")

    # Build developer-level summary.

    aggregations = {
        "Total Sessions": ("session_id", "count")
    }

    if "coding_minutes" in filtered_df.columns:

        aggregations["Coding Minutes"] = (
            "coding_minutes",
            "sum"
        )

        aggregations["Average Coding Minutes"] = (
            "coding_minutes",
            "mean"
        )

    if "planned_tasks" in filtered_df.columns:

        aggregations["Planned Tasks"] = (
            "planned_tasks",
            "sum"
        )

    if "completed_tasks" in filtered_df.columns:

        aggregations["Completed Tasks"] = (
            "completed_tasks",
            "sum"
        )

    if "self_reported_focus" in filtered_df.columns:

        aggregations["Average Focus"] = (
            "self_reported_focus",
            "mean"
        )

    developer_summary = (
        filtered_df.groupby("developer_id")
        .agg(**aggregations)
        .reset_index()
    )

    # Convert coding minutes into hours.

    if "Coding Minutes" in developer_summary.columns:

        developer_summary["Coding Hours"] = (
            developer_summary["Coding Minutes"] / 60
        ).round(2)

    # Calculate task completion rate.

    if (
        "Planned Tasks" in developer_summary.columns
        and "Completed Tasks" in developer_summary.columns
    ):

        developer_summary["Completion Rate"] = (
            developer_summary["Completed Tasks"]
            / developer_summary["Planned Tasks"].replace(0, float("nan"))
            * 100
        ).fillna(0).round(2)

    # ------------------------------------------------------
    # NEW FEATURE: PRODUCTIVITY SCORE
    # ------------------------------------------------------

    st.markdown("### ⭐ Developer Productivity Analytics")

    st.caption(
        "A comparative score from 0 to 100 using the available "
        "coding-time, task-completion and session-activity data."
    )

    # Build score components only when their data is available.

    score_components = []

    if "Coding Minutes" in developer_summary.columns:

        max_coding = developer_summary["Coding Minutes"].max()

        if max_coding > 0:

            developer_summary["Coding Score"] = (
                developer_summary["Coding Minutes"]
                / max_coding * 100
            )

            score_components.append("Coding Score")

    if "Completion Rate" in developer_summary.columns:

        developer_summary["Task Score"] = (
            developer_summary["Completion Rate"].clip(0, 100)
        )

        score_components.append("Task Score")

    max_sessions = developer_summary["Total Sessions"].max()

    if max_sessions > 0:

        developer_summary["Activity Score"] = (
            developer_summary["Total Sessions"]
            / max_sessions * 100
        )

        score_components.append("Activity Score")

    # Equal weighting across available score components.

    if score_components:

        developer_summary["Productivity Score"] = (
            developer_summary[score_components]
            .mean(axis=1)
            .round(1)
        )

        developer_summary = developer_summary.sort_values(
            "Productivity Score",
            ascending=False
        )

        developer_summary["Rank"] = range(
            1,
            len(developer_summary) + 1
        )

        score_col1, score_col2, score_col3 = st.columns(3)

        score_col1.metric(
            "Top Developer",
            str(developer_summary.iloc[0]["developer_id"])
        )

        score_col2.metric(
            "Highest Score",
            f"{developer_summary.iloc[0]['Productivity Score']:.1f}/100"
        )

        score_col3.metric(
            "Average Score",
            f"{developer_summary['Productivity Score'].mean():.1f}/100"
        )

        st.markdown("#### Productivity Ranking")

        fig = px.bar(
            developer_summary.sort_values(
                "Productivity Score",
                ascending=True
            ),
            x="Productivity Score",
            y="developer_id",
            orientation="h",
            color="Productivity Score",
            text="Productivity Score",
            range_x=[0, 100],
            template="plotly_dark",
            color_continuous_scale="Purples"
        )

        fig.update_layout(
            xaxis_title="Comparative Score",
            yaxis_title="Developer",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)"
        )

        st.plotly_chart(
            fig,
            width="stretch"
        )

        st.markdown("#### Score Component Comparison")

        available_components = [
            component for component in score_components
            if component in developer_summary.columns
        ]

        if available_components:

            component_data = developer_summary[
                ["developer_id"] + available_components
            ].melt(
                id_vars="developer_id",
                var_name="Metric",
                value_name="Score"
            )

            fig = px.bar(
                component_data,
                x="developer_id",
                y="Score",
                color="Metric",
                barmode="group",
                template="plotly_dark",
                title="Developer Score Components"
            )

            fig.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                yaxis_title="Score"
            )

            st.plotly_chart(
                fig,
                width="stretch"
            )

    else:

        st.info(
            "Not enough numeric information is available "
            "to calculate a comparative score."
        )

    st.divider()

    # ------------------------------------------------------
    # DEVELOPER LEADERBOARD
    # ------------------------------------------------------

    st.markdown("#### Developer Leaderboard")

    st.dataframe(
        developer_summary,
        width="stretch",
        hide_index=True
    )

    # ------------------------------------------------------
    # DEVELOPER COMPARISON
    # ------------------------------------------------------

    metric = (
        "Coding Minutes"
        if "Coding Minutes" in developer_summary.columns
        else "Total Sessions"
    )

    st.markdown("#### Developer Activity Comparison")

    fig = px.bar(
        developer_summary.sort_values(
            metric,
            ascending=True
        ),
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

    st.plotly_chart(
        fig,
        width="stretch"
    )

    # ------------------------------------------------------
    # CODING TIME DISTRIBUTION
    # ------------------------------------------------------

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

        st.plotly_chart(
            fig,
            width="stretch"
        )


# ==========================================================
# SESSION RECORDS TAB
# ==========================================================

with records:

    st.subheader("Explore Session Records")

    search = st.text_input(
        "Search Records",
        placeholder="Search developer, session ID or session type..."
    )

    display_df = filtered_df.copy()

    if search:

        searchable = display_df.astype(str).agg(
            " ".join,
            axis=1
        )

        display_df = display_df[
            searchable.str.contains(
                search,
                case=False,
                na=False,
                regex=False
            )
        ]

    st.caption(
        f"{len(display_df):,} matching records"
    )

    st.dataframe(
        display_df,
        width="stretch",
        hide_index=True
    )

    csv_data = display_df.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        "⬇️ Download Filtered CSV",
        data=csv_data,
        file_name="cognistream_activity.csv",
        mime="text/csv"
    )


# ==========================================================
# FOOTER
# ==========================================================

st.divider()

st.markdown("""
<div style="text-align:center;color:#8294b2;padding:12px">
    ◈ <b>CogniStream</b> · Developer Intelligence Platform<br>
    <span style="font-size:12px">
        Built with Python · Streamlit · Pandas · Plotly
    </span>
</div>
""", unsafe_allow_html=True)



# CogniStream dashboard maintenance update

# CogniStream dashboard development update
