"""Generate reproducible synthetic developer activity data for CogniStream."""

import argparse
import random
from datetime import date, datetime, time, timedelta
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[2]
OUTPUT_FILE = PROJECT_ROOT / "data" / "raw" / "developer_activity.csv"

SESSION_TYPES = [
    "feature_development",
    "bug_fixing",
    "code_review",
    "testing",
    "learning",
]


def generate_activity(
    developers: int = 20,
    days: int = 30,
    seed: int = 42,
    start_date: date = date(2026, 11, 16),
) -> pd.DataFrame:
    """Create synthetic daily coding-session records."""

    rng = random.Random(seed)
    records = []

    for developer_number in range(1, developers + 1):
        developer_id = f"DEV_{developer_number:03d}"

        for day_number in range(days):
            session_date = start_date + timedelta(days=day_number)
            session_count = rng.randint(1, 3)
            current_time = datetime.combine(
                session_date,
                time(hour=rng.randint(9, 10), minute=rng.choice([0, 15, 30, 45])),
            )

            for session_number in range(1, session_count + 1):
                coding_minutes = rng.randint(25, 120)
                break_minutes = rng.randint(0, 20)
                total_minutes = coding_minutes + break_minutes

                session_end = current_time + timedelta(minutes=total_minutes)

                records.append(
                    {
                        "developer_id": developer_id,
                        "session_id": (
                            f"{developer_id}_{session_date:%Y%m%d}_"
                            f"S{session_number:02d}"
                        ),
                        "session_date": session_date.isoformat(),
                        "session_start": current_time.strftime("%H:%M:%S"),
                        "session_end": session_end.strftime("%H:%M:%S"),
                        "session_type": rng.choice(SESSION_TYPES),
                        "task_complexity": rng.randint(1, 5),
                        "coding_minutes": coding_minutes,
                        "break_minutes": break_minutes,
                        "interruptions": rng.randint(0, 8),
                        "context_switches": rng.randint(0, 12),
                        "planned_tasks": (planned_tasks := rng.randint(1, 4)),
                        "completed_tasks": rng.randint(0, planned_tasks),
                        "self_reported_focus": rng.randint(1, 10),
                    }
                )

                # Leave a gap before the next session.
                current_time = session_end + timedelta(
                    minutes=rng.randint(15, 60)
                )

                if current_time.hour >= 18:
                    break

    return pd.DataFrame(records)


def validate_dataset(data: pd.DataFrame) -> None:
    """Check essential data-quality rules before saving."""

    required_columns = {
        "developer_id",
        "session_id",
        "session_date",
        "session_start",
        "session_end",
        "session_type",
        "task_complexity",
        "coding_minutes",
        "break_minutes",
        "interruptions",
        "context_switches",
        "planned_tasks",
        "completed_tasks",
        "self_reported_focus",
    }

    missing_columns = required_columns.difference(data.columns)
    if missing_columns:
        raise ValueError(f"Missing columns: {sorted(missing_columns)}")

    if data.empty:
        raise ValueError("Generated dataset is empty.")

    if data["session_id"].duplicated().any():
        raise ValueError("Duplicate session IDs detected.")

    if data[list(required_columns)].isnull().any().any():
        raise ValueError("Missing values detected.")

    if not data["task_complexity"].between(1, 5).all():
        raise ValueError("Task complexity must be between 1 and 5.")

    if not data["self_reported_focus"].between(1, 10).all():
        raise ValueError("Self-reported focus must be between 1 and 10.")

    if (data["coding_minutes"] <= 0).any():
        raise ValueError("Coding duration must be greater than zero.")

    if (data["break_minutes"] < 0).any():
        raise ValueError("Break duration cannot be negative.")

    if (data["completed_tasks"] > data["planned_tasks"]).any():
        raise ValueError("Completed tasks cannot exceed planned tasks.")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate CogniStream synthetic developer activity data."
    )
    parser.add_argument("--developers", type=int, default=20)
    parser.add_argument("--days", type=int, default=30)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--start-date", default="2026-11-16")
    args = parser.parse_args()

    if args.developers < 1 or args.days < 1:
        parser.error("--developers and --days must both be at least 1.")

    parsed_start_date = date.fromisoformat(args.start_date)

    data = generate_activity(
        developers=args.developers,
        days=args.days,
        seed=args.seed,
        start_date=parsed_start_date,
    )

    validate_dataset(data)

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    data.to_csv(OUTPUT_FILE, index=False)

    print("=" * 60)
    print("COGNISTREAM - SYNTHETIC DATA GENERATION")
    print("=" * 60)
    print(f"Developers:       {data['developer_id'].nunique()}")
    print(f"Sessions:         {len(data)}")
    print(f"Date range:       {data['session_date'].min()} to {data['session_date'].max()}")
    print(f"Columns:          {len(data.columns)}")
    print(f"Missing values:   {int(data.isnull().sum().sum())}")
    print(f"Duplicate IDs:    {int(data['session_id'].duplicated().sum())}")
    print(f"Output file:      {OUTPUT_FILE}")
    print("\nSample records:")
    print(data.head(5).to_string(index=False))
    print("\nDataset validation: PASSED")


if __name__ == "__main__":
    main()
