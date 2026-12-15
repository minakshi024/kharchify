import os
import oracledb
from dotenv import load_dotenv

load_dotenv()

def get_connection():
    """Connect to the Kharchify Oracle database."""
    try:
        connection = oracledb.connect(
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD"),
            dsn=os.getenv("DB_DSN")
        )
        return connection

    except oracledb.Error as e:
        print(f"Database connection failed: {e}")
        return None