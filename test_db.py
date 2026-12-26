
from app.extensions import get_db_connection

try:
    connection = get_db_connection()

    if connection.is_connected():
        print("MySQL Connected Successfully!")

        cursor = connection.cursor()
        cursor.execute("SHOW TABLES")

        for table in cursor.fetchall():
            print(table[0])

        cursor.close()
        connection.close()

except Exception as e:
    print("Database connection failed:", e)
