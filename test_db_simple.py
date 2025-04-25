"""Simple script to test SQLite database connection"""
import os
import sqlite3

base_dir = os.path.abspath(os.path.dirname(__file__))
instance_dir = os.path.join(base_dir, "instance")
db_path = os.path.join(instance_dir, "site.db")

print(f"Database path: {db_path}")
print(f"Database exists: {os.path.exists(db_path)}")
print(f"Database permissions: {oct(os.stat(db_path).st_mode)[-3:]}")
print(f"Directory permissions: {oct(os.stat(instance_dir).st_mode)[-3:]}")

try:
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT 1")
    result = cursor.fetchone()
    print(f"Connection successful! Result: {result}")
    
    cursor.execute("CREATE TABLE IF NOT EXISTS test_connection (id INTEGER PRIMARY KEY, name TEXT)")
    print("Table created successfully")
    
    cursor.execute("INSERT INTO test_connection (name) VALUES (?)", ("test",))
    conn.commit()
    print("Data inserted successfully")
    
    cursor.execute("SELECT * FROM test_connection")
    result = cursor.fetchall()
    print(f"Query result: {result}")
    
    conn.close()
    print("Connection closed successfully")
except Exception as e:
    print(f"Error: {e}")
    print(f"Error type: {type(e).__name__}")
