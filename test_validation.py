import pandas as pd
from pathlib import Path

from src.storage import load_expenses

expenses = load_expenses()

print("\nKHARCHIFY DATA INVESTIGATION")
print("-" * 40)

print("File location:", Path("data/expenses.csv").resolve())
print("Total records:", len(expenses))

print("\nFIRST 15 RECORDS:")
print(expenses.head(15).to_string(index=False))

print("\nDUPLICATE RECORDS:")
duplicates = expenses[
    expenses.duplicated(
        subset=["Date", "Category", "Amount", "Description"],
        keep=False
    )
]

print(duplicates.to_string(index=False))

print("\nMISSING DESCRIPTIONS:")
missing = expenses[
    expenses["Description"].isna()
    | expenses["Description"].astype(str).str.strip().eq("")
]

print(missing.to_string(index=False))