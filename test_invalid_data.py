import pandas as pd
from src.validation import validate_expenses

# Create deliberately incorrect test data
test_data = pd.DataFrame({
    "Date": [
        "2026-11-26",
        "2026-15-40",
        "2026-11-28",
        "2026-11-29"
    ],
    "Category": [
        "Food",
        "Travel",
        "Shopping",
        "Bills"
    ],
    "Amount": [
        200,
        -500,
        None,
        "hello"
    ],
    "Description": [
        "Lunch",
        "Bus",
        "Shoes",
        "Electricity"
    ]
})

# Run validation
cleaned, report = validate_expenses(test_data)

print("VALIDATION REPORT")
print("-----------------")

for key, value in report.items():
    print(f"{key}: {value}")

print("\nCLEANED TEST DATA")
print(cleaned.to_string(index=False))