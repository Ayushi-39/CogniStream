import pandas as pd
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = PROJECT_ROOT / "data" / "raw" / "developer_activity.csv"


def load_developer_activity(path=DATA_PATH):
    """Load developer activity data from a CSV file."""

    if not Path(path).exists():
        raise FileNotFoundError(f"Dataset not found: {path}")

    df = pd.read_csv(path)

    if df.empty:
        raise ValueError("The developer activity dataset is empty.")

    print("Developer activity dataset loaded successfully.")
    print(f"Records: {df.shape[0]}")
    print(f"Columns: {df.shape[1]}")

    return df


if __name__ == "__main__":
    data = load_developer_activity()
    print(data.head())
