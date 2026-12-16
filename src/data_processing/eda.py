import pandas as pd
from pathlib import Path

from data_loader import load_developer_activity


def run_eda(df):
    """Perform exploratory data analysis on developer activity."""

    print("\n" + "=" * 65)
    print("             COGNISTREAM - EXPLORATORY DATA ANALYSIS")
    print("=" * 65)

    # Overall dataset summary
    print("\n1. DATASET OVERVIEW")
    print("-" * 45)
    print(f"Total sessions: {len(df)}")
    print(f"Unique developers: {df['developer_id'].nunique()}")
    print(f"Date range: {df['session_date'].min()} to {df['session_date'].max()}")

    # Session distribution
    print("\n2. SESSION TYPE DISTRIBUTION")
    print("-" * 45)
    print(df["session_type"].value_counts().to_string())

    # Session metrics
    metrics = [
        "coding_minutes",
        "break_minutes",
        "interruptions",
        "context_switches",
        "planned_tasks",
        "completed_tasks",
        "self_reported_focus",
    ]

    print("\n3. ACTIVITY STATISTICS")
    print("-" * 45)
    print(df[metrics].describe().round(2).to_string())

    # Task completion analysis
    planned = df["planned_tasks"].sum()
    completed = df["completed_tasks"].sum()

    completion_rate = (
        completed / planned * 100 if planned > 0 else 0
    )

    print("\n4. TASK COMPLETION ANALYSIS")
    print("-" * 45)
    print(f"Planned tasks: {planned}")
    print(f"Completed tasks: {completed}")
    print(f"Task completion rate: {completion_rate:.2f}%")

    # Developer-wise analysis
    developer_summary = (
        df.groupby("developer_id")
        .agg(
            total_sessions=("session_id", "count"),
            total_coding_minutes=("coding_minutes", "sum"),
            avg_focus=("self_reported_focus", "mean"),
            total_completed_tasks=("completed_tasks", "sum"),
            total_interruptions=("interruptions", "sum"),
        )
        .round(2)
        .sort_values("total_coding_minutes", ascending=False)
    )

    print("\n5. DEVELOPER-WISE ACTIVITY")
    print("-" * 65)
    print(developer_summary.to_string())

    # Save summary
    output_dir = Path(__file__).resolve().parents[2] / "reports"
    output_dir.mkdir(exist_ok=True)

    output_file = output_dir / "developer_summary.csv"
    developer_summary.to_csv(output_file)

    print("\n6. OUTPUT")
    print("-" * 45)
    print(f"Developer summary saved to: {output_file}")

    print("\nEDA COMPLETED SUCCESSFULLY")

    return developer_summary


if __name__ == "__main__":
    dataset = load_developer_activity()
    run_eda(dataset)
