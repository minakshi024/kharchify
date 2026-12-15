import pandas as pd
from src.storage import load_expenses

# 1. Load original data
expenses = load_expenses()

print("BEFORE CLEANING")
print("Total records:", len(expenses))

# 2. Remove exact duplicates
cleaned = expenses.drop_duplicates(
    subset=["Date", "Category", "Amount", "Description"],
    keep="first"
).copy()

print("\nAFTER CLEANING")
print("Total records:", len(cleaned))
print("Removed duplicates:", len(expenses) - len(cleaned))

# 3. Convert Amount to numeric
cleaned["Amount"] = pd.to_numeric(
    cleaned["Amount"], errors="coerce"
)

# 4. Identify missing descriptions
missing_descriptions = (
    cleaned["Description"].isna()
    | cleaned["Description"].astype(str).str.strip().eq("")
)

# 5. Identify unusually small transactions
small_transactions = cleaned["Amount"].between(
    0, 1, inclusive="right"
)

# 6. Add review flags
cleaned["Needs_Review"] = (
    missing_descriptions | small_transactions
)

cleaned["Review_Reason"] = ""

cleaned.loc[
    missing_descriptions,
    "Review_Reason"
] = "Missing description"

cleaned.loc[
    small_transactions,
    "Review_Reason"
] = cleaned.loc[
    small_transactions,
    "Review_Reason"
].apply(
    lambda reason: (
        reason + "; " if reason else ""
    ) + "Unusually small amount"
)

# Replace empty strings with No issues
cleaned["Review_Reason"] = cleaned["Review_Reason"].replace(
    "", "No issues"
)

# 7. Save final cleaned dataset
cleaned.to_csv(
    "data/expenses_cleaned.csv",
    index=False
)

print("\nCLEANED DATASET SAVED!")

# 8. Display reports
print("\nMISSING DESCRIPTION REPORT")
print("Records:", missing_descriptions.sum())

print("\nSMALL TRANSACTION REPORT")
print("Records:", small_transactions.sum())

print("\nREVIEW FLAGS ADDED")
print(
    cleaned[cleaned["Needs_Review"]].to_string(index=False)
)

print("\nFINAL DATASET SUMMARY")
print("Total records:", len(cleaned))
print("Records needing review:", cleaned["Needs_Review"].sum())
print("Records without issues:", (~cleaned["Needs_Review"]).sum())