import pandas as pd

REQUIRED_COLUMNS = [
    "Date",
    "Category",
    "Amount",
    "Description"
]


def validate_expenses(df):
    """
    Validate expense records and return cleaned data
    along with a data-quality report.
    """

    cleaned = df.copy()
    issues = []

    # 1. Check required columns
    for column in REQUIRED_COLUMNS:
        if column not in cleaned.columns:
            cleaned[column] = pd.NA
            issues.append(f"Missing column: {column}")

    # 2. Validate dates
    original_dates = cleaned["Date"].copy()

    missing_dates = (
        original_dates.isna()
        | original_dates.astype("string").str.strip().eq("")
    )

    cleaned["Date"] = pd.to_datetime(
        cleaned["Date"],
        errors="coerce"
    )

    invalid_dates = (
        cleaned["Date"].isna() & ~missing_dates
    )

    # 3. Validate categories
    cleaned["Category"] = (
        cleaned["Category"]
        .astype("string")
        .str.strip()
    )

    missing_categories = (
        cleaned["Category"].isna()
        | cleaned["Category"].eq("")
    )

    # 4. Validate amounts
    original_amounts = cleaned["Amount"].copy()

    missing_amounts = (
        original_amounts.isna()
        | original_amounts.astype("string").str.strip().eq("")
    )

    cleaned["Amount"] = pd.to_numeric(
        cleaned["Amount"],
        errors="coerce"
    )

    invalid_amounts = (
        cleaned["Amount"].isna()
        & ~missing_amounts
    )

    negative_amounts = cleaned["Amount"] < 0

    # 5. Validate descriptions
    cleaned["Description"] = (
        cleaned["Description"]
        .astype("string")
        .str.strip()
    )

    missing_descriptions = (
        cleaned["Description"].isna()
        | cleaned["Description"].eq("")
    )

    # 6. Detect duplicates
    duplicate_records = cleaned.duplicated(
        subset=REQUIRED_COLUMNS,
        keep="first"
    )

    # 7. Detect unusually small transactions
    unusually_small = (
        cleaned["Amount"].notna()
        & cleaned["Amount"].gt(0)
        & cleaned["Amount"].lt(1)
    )

    # 8. Build issue report
    checks = {
        "missing_dates": missing_dates,
        "invalid_dates": invalid_dates,
        "missing_categories": missing_categories,
        "missing_amounts": missing_amounts,
        "invalid_amounts": invalid_amounts,
        "negative_amounts": negative_amounts,
        "missing_descriptions": missing_descriptions,
        "duplicate_records": duplicate_records,
        "unusually_small_transactions": unusually_small
    }

    for name, result in checks.items():
        count = int(result.sum())

        if count > 0:
            issues.append(f"{count} {name.replace('_', ' ')}")

    # 9. Final report
    report = {
        "total_records": len(cleaned),
        **{
            name: int(result.sum())
            for name, result in checks.items()
        },
        "issues": issues
    }

    return cleaned, report