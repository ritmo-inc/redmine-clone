"""Check simple.db file and connection status"""

import os
import sqlite3

base_dir = os.path.abspath(os.path.dirname(__file__))
db_path = os.path.join(base_dir, "simple.db")

print(f"Base directory: {base_dir}")
print(f"Database path: {db_path}")
print(f"Database exists: {os.path.exists(db_path)}")

if not os.path.exists(db_path):
    print("Creating empty database file...")
    with open(db_path, "w"):
        pass
    os.chmod(db_path, 0o777)  # rwxrwxrwx
    print(
        f"Database file created with permissions: {oct(os.stat(db_path).st_mode)[-3:]}"
    )
else:
    print(f"Database permissions: {oct(os.stat(db_path).st_mode)[-3:]}")
    print(f"Database file size: {os.path.getsize(db_path)} bytes")

    if oct(os.stat(db_path).st_mode)[-3:] != "777":
        try:
            os.chmod(db_path, 0o777)  # rwxrwxrwx
            print(f"Updated permissions to: {oct(os.stat(db_path).st_mode)[-3:]}")
        except Exception as e:
            print(f"Failed to update permissions: {e}")

try:
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = cursor.fetchall()
    print(f"Tables in database: {tables}")

    if not tables:
        print("Creating test table...")
        cursor.execute(
            "CREATE TABLE test_connection (id INTEGER PRIMARY KEY, name TEXT)"
        )
        cursor.execute("INSERT INTO test_connection (name) VALUES (?)", ("test",))
        conn.commit()
        print("Test table created and data inserted")

    cursor.execute("SELECT * FROM test_connection")
    result = cursor.fetchall()
    print(f"Test table data: {result}")

    conn.close()
    print("Database connection and query successful")
except Exception as e:
    print(f"Database connection error: {e}")
    print(f"Error type: {type(e).__name__}")
