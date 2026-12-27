
import pandas as pd

REQUIRED_COLUMNS = [
    "developer_id",
    "self_reported_focus",
    "interruptions",
    "context_switches",
    "planned_tasks",
    "completed_tasks",
]


def calculate_productivity_scores(df):
    """
    Calculate a productivity score for each developer session.

    Score components:
    - Focus: 40%
    - Task completion: 30%
    - Low interruptions: 20%
    - Low context switching: 10%
    """

    missing_columns = [
        column for column in REQUIRED_COLUMNS
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    result = df.copy()

    numeric_columns = [
        "self_reported_focus",
        "interruptions",
        "context_switches",
        "planned_tasks",
        "completed_tasks",
    ]

    for column in numeric_columns:
        result[column] = pd.to_numeric(
            result[column],
            errors="coerce"
        )

    valid = (
        result["self_reported_focus"].between(0, 10)
        & result["interruptions"].ge(0)
        & result["context_switches"].ge(0)
        & result["planned_tasks"].ge(0)
        & result["completed_tasks"].ge(0)
        & result["completed_tasks"].le(result["planned_tasks"])
    )

    result["focus_score"] = (
        result["self_reported_focus"] / 10
    ) * 100

    result["task_completion_score"] = (
        result["completed_tasks"]
        .div(result["planned_tasks"].replace(0, pd.NA))
        .mul(100)
    )

    result.loc[
        result["planned_tasks"] == 0,
        "task_completion_score"
    ] = 0

    result["interruption_score"] = (
        100 / (1 + result["interruptions"])
    )

    result["context_switch_score"] = (
        100 / (1 + result["context_switches"])
    )

    result["productivity_score"] = (
        result["focus_score"] * 0.40
        + result["task_completion_score"] * 0.30
        + result["interruption_score"] * 0.20
        + result["context_switch_score"] * 0.10
    ).round(2)

    result["productivity_level"] = "Insufficient Data"

    result.loc[
        valid & (result["productivity_score"] >= 75),
        "productivity_level"
    ] = "High"

    result.loc[
        valid
        & (result["productivity_score"] >= 50)
        & (result["productivity_score"] < 75),
        "productivity_level"
    ] = "Moderate"

    result.loc[
        valid & (result["productivity_score"] < 50),
        "productivity_level"
    ] = "Low"

    result.loc[
        ~valid,
        "productivity_score"
    ] = pd.NA

    return result


def get_productivity_summary(df):
    """Generate developer-level productivity statistics."""

    if "productivity_score" not in df.columns:
        raise ValueError(
            "Calculate productivity scores before generating summary."
        )

    valid_data = df.dropna(subset=["productivity_score"])

    if valid_data.empty:
        return pd.DataFrame(
            columns=[
                "developer_id",
                "Average Productivity",
                "Sessions",
            ]
        )

    summary = (
        valid_data.groupby("developer_id")
        .agg(
            **{
                "Average Productivity": (
                    "productivity_score", "mean"
                ),
                "Sessions": (
                    "productivity_score", "count"
                ),
            }
        )
        .reset_index()
    )

    summary["Average Productivity"] = (
        summary["Average Productivity"].round(2)
    )

    return summary.sort_values(
        by="Average Productivity",
        ascending=False
    )
