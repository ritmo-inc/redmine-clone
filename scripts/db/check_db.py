"""Check database file and connection status"""

import os
import sqlite3

instance_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "instance")
db_path = os.path.join(instance_dir, "site.db")

print(f"Instance directory: {instance_dir}")
print(f"Database path: {db_path}")
print(f"Instance directory exists: {os.path.exists(instance_dir)}")
print(f"Database file exists: {os.path.exists(db_path)}")

if os.path.exists(db_path):
    print(f"Database file permissions: {oct(os.stat(db_path).st_mode)[-3:]}")
    print(f"Database file size: {os.path.getsize(db_path)} bytes")

try:
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = cursor.fetchall()
    print(f"Connection successful. Tables: {tables}")
    conn.close()
    print("Database connection and query successful")
except Exception as e:
    print(f"Database connection error: {e}")
    print(f"Error type: {type(e).__name__}")
