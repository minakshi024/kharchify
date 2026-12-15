from src.database import get_connection

connection = get_connection()

if connection:
    print("SUCCESS! Connected to Oracle Database!")

    cursor = connection.cursor()
    cursor.execute("SELECT 'Kharchify Connected!' FROM dual")

    print(cursor.fetchone()[0])

    cursor.close()
    connection.close()
else:
    print("Connection failed!")
    