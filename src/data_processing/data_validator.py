import pandas as pd


REQUIRED_COLUMNS = [
    "developer_id",
    "session_id",
    "session_date",
    "session_type",
]


def validate_developer_activity(df):
    """Validate developer activity dataset and report data quality."""

    print("\n" + "=" * 55)
    print("       COGNISTREAM - DATA QUALITY VALIDATION")
    print("=" * 55)

    errors = []

    # Check required columns
    missing_columns = [
        col for col in REQUIRED_COLUMNS if col not in df.columns
    ]

    if missing_columns:
        errors.append(f"Missing required columns: {missing_columns}")
        print("[FAIL] Required columns")
    else:
        print("[PASS] Required columns")

    if missing_columns:
        print("\nValidation failed.")
        return False

    # Check empty dataset
    if df.empty:
        errors.append("Dataset is empty.")
        print("[FAIL] Dataset is not empty")
        return False

    print("[PASS] Dataset is not empty")

    # Check missing values
    missing_values = df.isnull().sum().sum()

    if missing_values:
        errors.append(f"Missing values found: {missing_values}")
        print(f"[FAIL] Missing values: {missing_values}")
    else:
        print("[PASS] No missing values")

    # Check duplicate session IDs
    duplicates = df["session_id"].duplicated().sum()

    if duplicates:
        errors.append(f"Duplicate session IDs: {duplicates}")
        print(f"[FAIL] Duplicate session IDs: {duplicates}")
    else:
        print("[PASS] Unique session IDs")

    # Check developer IDs
    if df["developer_id"].isnull().any():
        errors.append("Missing developer IDs.")
        print("[FAIL] Developer IDs")
    else:
        print("[PASS] Developer IDs")

    # Check date format
    dates = pd.to_datetime(df["session_date"], errors="coerce")

    if dates.isnull().any():
        errors.append("Invalid session dates.")
        print("[FAIL] Session dates")
    else:
        print("[PASS] Session dates")

    print("\n" + "-" * 55)
    print(f"Total records: {len(df)}")
    print(f"Total columns: {len(df.columns)}")
    print(f"Missing values: {missing_values}")
    print(f"Duplicate sessions: {duplicates}")
    print("-" * 55)

    if errors:
        print("\nVALIDATION FAILED")
        for error in errors:
            print(f"- {error}")
        return False

    print("\nVALIDATION PASSED")
    return True


if __name__ == "__main__":
    from data_loader import load_developer_activity

    dataset = load_developer_activity()
    validate_developer_activity(dataset)
