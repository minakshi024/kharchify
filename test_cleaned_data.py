import pandas as pd

df = pd.read_csv("data/expenses_cleaned.csv")

print("CLEANED DATASET CHECK")
print("---------------------")

print("Total records:", len(df))
print("Total columns:", len(df.columns))

print("\nColumn names:")
print(df.columns.tolist())

print("\nRecords needing review:")
print(df["Needs_Review"].sum())

print("\nRecords passing review:")
print((~df["Needs_Review"]).sum())

print("\nMissing values:")
print(df.isnull().sum())