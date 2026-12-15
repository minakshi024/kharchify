
import pandas as pd
from src.database import get_connection


COLUMNS = [
    "Expense_ID",
    "Date",
    "Category",
    "Amount",
    "Description",
    "Transaction_Type"
]


# -----------------------------------------
# EXPENSE FUNCTIONS
# -----------------------------------------

def load_expenses():
    """Load expenses from Oracle."""

    connection = get_connection()

    if connection is None:
        raise ConnectionError("Oracle connection failed.")

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                EXPENSE_ID,
                TRANSACTION_DATE,
                CATEGORY,
                AMOUNT,
                DESCRIPTION,
                TRANSACTION_TYPE
            FROM KHARCHIFY_EXPENSES
            ORDER BY TRANSACTION_DATE DESC
        """)

        rows = cursor.fetchall()

        return pd.DataFrame(rows, columns=COLUMNS)

    finally:
        connection.close()


def save_expense(
    date,
    category,
    amount,
    description,
    transaction_type="Expense"
):
    """Insert an expense or refund."""

    connection = get_connection()

    if connection is None:
        raise ConnectionError("Oracle connection failed.")

    try:
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO KHARCHIFY_EXPENSES (
                TRANSACTION_DATE,
                CATEGORY,
                AMOUNT,
                DESCRIPTION,
                TRANSACTION_TYPE
            )
            VALUES (:1, :2, :3, :4, :5)
        """, [
            pd.to_datetime(date).to_pydatetime(),
            category,
            float(amount),
            description,
            transaction_type
        ])

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()

    return load_expenses()


def update_expense(
    expense_id,
    date,
    category,
    amount,
    description,
    transaction_type
):
    """Update an existing Oracle transaction."""

    connection = get_connection()

    if connection is None:
        raise ConnectionError("Oracle connection failed.")

    try:
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE KHARCHIFY_EXPENSES
            SET
                TRANSACTION_DATE = :1,
                CATEGORY = :2,
                AMOUNT = :3,
                DESCRIPTION = :4,
                TRANSACTION_TYPE = :5
            WHERE EXPENSE_ID = :6
        """, [
            pd.to_datetime(date).to_pydatetime(),
            category,
            float(amount),
            description,
            transaction_type,
            int(expense_id)
        ])

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def delete_expense(expense_id):
    """Delete a transaction from Oracle."""

    connection = get_connection()

    if connection is None:
        raise ConnectionError("Oracle connection failed.")

    try:
        cursor = connection.cursor()

        cursor.execute("""
            DELETE FROM KHARCHIFY_EXPENSES
            WHERE EXPENSE_ID = :1
        """, [int(expense_id)])

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


# -----------------------------------------
# BUDGET FUNCTIONS
# -----------------------------------------

def load_budgets():
    """Load monthly budgets from Oracle."""

    connection = get_connection()

    if connection is None:
        raise ConnectionError("Oracle connection failed.")

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                TO_CHAR(BUDGET_MONTH, 'YYYY-MM'),
                BUDGET_AMOUNT
            FROM KHARCHIFY_BUDGETS
            ORDER BY BUDGET_MONTH DESC
        """)

        rows = cursor.fetchall()

        return pd.DataFrame(
            rows,
            columns=["Month", "Budget"]
        )

    finally:
        connection.close()


def save_budget(month, amount):
    """Insert or update a monthly budget."""

    connection = get_connection()

    if connection is None:
        raise ConnectionError("Oracle connection failed.")

    try:
        cursor = connection.cursor()

        cursor.execute("""
            MERGE INTO KHARCHIFY_BUDGETS b
            USING (
                SELECT
                    TO_DATE(:month || '-01', 'YYYY-MM-DD') AS target_month
                FROM DUAL
            ) s
            ON (
                TRUNC(b.BUDGET_MONTH, 'MM') = s.target_month
            )
            WHEN MATCHED THEN
                UPDATE SET b.BUDGET_AMOUNT = :amount
            WHEN NOT MATCHED THEN
                INSERT (BUDGET_MONTH, BUDGET_AMOUNT)
                VALUES (s.target_month, :amount)
        """, {
            "month": str(month),
            "amount": float(amount)
        })

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()
