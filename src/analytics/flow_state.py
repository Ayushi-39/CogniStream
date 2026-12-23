import pandas as pd

REQUIRED_COLUMNS = [
    "self_reported_focus",
    "interruptions",
    "context_switches",
]

FLOW_STATES = [
    "Deep Focus",
    "Moderate Focus",
    "Interrupted",
]


def classify_flow_states(df):
    """Classify developer sessions using rule-based indicators."""

    missing_columns = [
        column for column in REQUIRED_COLUMNS
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(f"Missing required columns: {missing_columns}")

    result = df.copy()

    for column in REQUIRED_COLUMNS:
        result[column] = pd.to_numeric(
            result[column], errors="coerce"
        )

    focus = result["self_reported_focus"]
    interruptions = result["interruptions"]
    context_switches = result["context_switches"]

    valid = (
        focus.between(0, 10)
        & interruptions.ge(0)
        & context_switches.ge(0)
    )

    deep_focus = (
        valid
        & (focus >= 8)
        & (interruptions <= 2)
        & (context_switches <= 5)
    )

    moderate_focus = (
        valid
        & ~deep_focus
        & (focus >= 5)
        & (interruptions <= 5)
    )

    interrupted = valid & ~deep_focus & ~moderate_focus

    result["flow_state"] = "Insufficient Data"

    result.loc[deep_focus, "flow_state"] = "Deep Focus"
    result.loc[moderate_focus, "flow_state"] = "Moderate Focus"
    result.loc[interrupted, "flow_state"] = "Interrupted"

    return result


def get_flow_state_summary(df):
    """Generate flow-state counts and percentages."""

    if "flow_state" not in df.columns:
        raise ValueError("Classify sessions before generating the summary.")

    valid_sessions = df[df["flow_state"].isin(FLOW_STATES)]

    counts = (
        valid_sessions["flow_state"]
        .value_counts()
        .reindex(FLOW_STATES, fill_value=0)
    )

    total = counts.sum()

    percentages = (
        counts / total * 100
        if total > 0
        else counts.astype(float)
    )

    return pd.DataFrame({
        "Flow State": FLOW_STATES,
        "Sessions": counts.values,
        "Percentage": percentages.round(2).values,
    })