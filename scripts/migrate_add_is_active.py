import sqlite3

DATABASE = "../currencies.db"

connection = sqlite3.connect(DATABASE)
cursor = connection.cursor()

try:
    cursor.execute("""
        ALTER TABLE currencies
        ADD COLUMN is_active BOOLEAN DEFAULT 1
    """)

    connection.commit()
    print("Migration completed successfully.")

except sqlite3.OperationalError as error:
    print(f"Migration skipped: {error}")

finally:
    connection.close()