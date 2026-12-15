
import os
import pandas as pd
from src.database import get_connection


def export_powerbi_data():

    os.makedirs("powerbi_exports", exist_ok=True)

    connection = get_connection()

    if connection is None:
        raise ConnectionError("Oracle database connection failed.")

    try:
        expenses = pd.read_sql("""
            SELECT
                EXPENSE_ID,
                TRANSACTION_DATE,
                CATEGORY,
                AMOUNT,
                DESCRIPTION,
                TRANSACTION_TYPE
            FROM KHARCHIFY_EXPENSES
        """, connection)

        budgets = pd.read_sql("""
            SELECT
                BUDGET_ID,
                BUDGET_MONTH,
                BUDGET_AMOUNT
            FROM KHARCHIFY_BUDGETS
        """, connection)

        expenses["TRANSACTION_TYPE"] = (
            expenses["TRANSACTION_TYPE"]
            .fillna("Expense")
            .astype(str)
            .str.strip()
            .str.lower()
        )

        expenses["NET_AMOUNT"] = expenses.apply(
            lambda row: -row["AMOUNT"]
            if row["TRANSACTION_TYPE"] == "refund"
            else row["AMOUNT"],
            axis=1
        )

        expenses.to_csv(
            "powerbi_exports/expenses.csv",
            index=False
        )

        budgets.to_csv(
            "powerbi_exports/budgets.csv",
            index=False
        )

        print("Power BI CSV exports updated successfully!")

    finally:
        connection.close()


if __name__ == "__main__":
    export_powerbi_data()
