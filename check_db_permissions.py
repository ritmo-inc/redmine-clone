"""Check database file permissions and location"""
import os
import sys

base_dir = os.path.abspath(os.path.dirname(__file__))
print(f"Base directory: {base_dir}")

simple_db_path = os.path.join(base_dir, "simple.db")
print(f"simple.db path: {simple_db_path}")
print(f"simple.db exists: {os.path.exists(simple_db_path)}")

if os.path.exists(simple_db_path):
    print(f"simple.db permissions: {oct(os.stat(simple_db_path).st_mode)[-3:]}")
    print(f"simple.db directory permissions: {oct(os.stat(base_dir).st_mode)[-3:]}")

instance_dir = os.path.join(base_dir, "instance")
site_db_path = os.path.join(instance_dir, "site.db")
print(f"\nInstance directory: {instance_dir}")
print(f"Instance directory exists: {os.path.exists(instance_dir)}")

if os.path.exists(instance_dir):
    print(f"Instance directory permissions: {oct(os.stat(instance_dir).st_mode)[-3:]}")
    print(f"site.db path: {site_db_path}")
    print(f"site.db exists: {os.path.exists(site_db_path)}")
    
    if os.path.exists(site_db_path):
        print(f"site.db permissions: {oct(os.stat(site_db_path).st_mode)[-3:]}")

print("\nEnvironment variables:")
print(f"DATABASE_URL: {os.environ.get('DATABASE_URL', 'Not set')}")

try:
    import sqlite3
    print("\nTrying to connect to simple.db directly:")
    conn = sqlite3.connect(simple_db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT 1")
    result = cursor.fetchone()
    print(f"Connection successful! Result: {result}")
    conn.close()
except Exception as e:
    print(f"Error connecting to simple.db: {e}")
    print(f"Error type: {type(e).__name__}")

try:
    print("\nTrying to connect to site.db directly:")
    if os.path.exists(site_db_path):
        conn = sqlite3.connect(site_db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT 1")
        result = cursor.fetchone()
        print(f"Connection successful! Result: {result}")
        conn.close()
    else:
        print("site.db does not exist, skipping connection test")
except Exception as e:
    print(f"Error connecting to site.db: {e}")
    print(f"Error type: {type(e).__name__}")
