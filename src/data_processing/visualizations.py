import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd
from pathlib import Path

from data_loader import load_developer_activity


def create_visualizations(df):

    output_dir = Path(__file__).resolve().parents[2] / "reports" / "figures"
    output_dir.mkdir(parents=True, exist_ok=True)

    print("\nCOGNISTREAM - DATA VISUALIZATIONS")
    print("=" * 50)

    # 1. Session type distribution
    session_counts = df["session_type"].value_counts()

    plt.figure(figsize=(9, 6))
    plt.pie(
        session_counts,
        labels=session_counts.index,
        autopct="%1.1f%%",
        startangle=90
    )
    plt.title("Developer Session Type Distribution")
    plt.tight_layout()
    plt.savefig(output_dir / "session_distribution.png", dpi=300)
    plt.close()

    print("[PASS] Session distribution chart")

    # 2. Coding time by developer (Top 10)
    coding = (
        df.groupby("developer_id")["coding_minutes"]
        .sum()
        .nlargest(10)
        .sort_values()
    )

    plt.figure(figsize=(10, 6))
    coding.plot(kind="barh")
    plt.title("Top 10 Developers by Recorded Coding Time")
    plt.xlabel("Coding Minutes")
    plt.ylabel("Developer")
    plt.tight_layout()
    plt.savefig(output_dir / "coding_time_by_developer.png", dpi=300)
    plt.close()

    print("[PASS] Coding time chart")

    # 3. Planned vs completed tasks by session type
    task_summary = df.groupby("session_type")[
        ["planned_tasks", "completed_tasks"]
    ].sum()

    task_summary.plot(kind="bar", figsize=(10, 6))
    plt.title("Planned vs Completed Tasks by Session Type")
    plt.xlabel("Session Type")
    plt.ylabel("Number of Tasks")
    plt.xticks(rotation=30, ha="right")
    plt.legend(["Planned Tasks", "Completed Tasks"])
    plt.tight_layout()
    plt.savefig(output_dir / "task_completion.png", dpi=300)
    plt.close()

    print("[PASS] Task completion chart")

    # 4. Average focus by session type
    focus = df.groupby("session_type")[
        "self_reported_focus"
    ].mean().sort_values()

    plt.figure(figsize=(9, 6))
    focus.plot(kind="bar")
    plt.title("Average Self-Reported Focus by Session Type")
    plt.xlabel("Session Type")
    plt.ylabel("Average Focus Score")
    plt.xticks(rotation=30, ha="right")
    plt.tight_layout()
    plt.savefig(output_dir / "focus_analysis.png", dpi=300)
    plt.close()

    print("[PASS] Focus analysis chart")

    # 5. Developer activity comparison
    activity = df.groupby("developer_id").agg(
        sessions=("session_id", "count"),
        coding_minutes=("coding_minutes", "sum")
    )

    plt.figure(figsize=(10, 6))
    plt.scatter(
        activity["sessions"],
        activity["coding_minutes"]
    )
    plt.title("Developer Activity Comparison")
    plt.xlabel("Total Sessions")
    plt.ylabel("Total Coding Minutes")

    for developer, row in activity.iterrows():
        plt.annotate(
            developer,
            (row["sessions"], row["coding_minutes"]),
            fontsize=7
        )

    plt.tight_layout()
    plt.savefig(output_dir / "developer_activity_comparison.png", dpi=300)
    plt.close()

    print("[PASS] Developer activity comparison")

    print("\n" + "=" * 50)
    print("ALL VISUALIZATIONS GENERATED SUCCESSFULLY")
    print(f"Output directory: {output_dir}")


if __name__ == "__main__":
    dataset = load_developer_activity()
    create_visualizations(dataset)
