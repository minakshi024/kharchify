from src.database import get_connection

connection = get_connection()
cursor = connection.cursor()

cursor.execute("""
    SELECT SEARCH_CONDITION
    FROM USER_CONSTRAINTS
    WHERE CONSTRAINT_NAME = 'CHK_EXPENSE_CATEGORY'
""")

result = cursor.fetchone()

print("Allowed category rule:")
print(result[0] if result else "Constraint not found")

cursor.close()
connection.close()