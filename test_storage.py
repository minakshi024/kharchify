from src.storage import save_expense, load_expenses

save_expense(
    date="2026-12-14",
    category="Other",
    amount=50,
    description="Oracle refund test",
    transaction_type="Refund"
)

print("Refund inserted successfully!")

expenses = load_expenses()
print(expenses.tail())