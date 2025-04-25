"""Test database connection directly"""
import os
import sys
from sqlalchemy import create_engine, text

db_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "instance"))
db_path = os.path.join(db_dir, "site.db")

print(f"Testing connection to database at: {db_path}")
print(f"Database file exists: {os.path.exists(db_path)}")
print(f"Database file permissions: {oct(os.stat(db_path).st_mode)[-3:]}")
print(f"Database directory permissions: {oct(os.stat(db_dir).st_mode)[-3:]}")

db_uri = f"sqlite:///{db_path}"
print(f"Database URI: {db_uri}")

try:
    engine = create_engine(db_uri)
    
    with engine.connect() as conn:
        result = conn.execute(text("SELECT 1")).scalar()
        print(f"Connection test result: {result}")
        
        try:
            users = conn.execute(text("SELECT * FROM user")).fetchall()
            print(f"Found {len(users)} users in the database")
            for user in users:
                print(f"User: {user}")
        except Exception as e:
            print(f"Error querying users: {e}")
    
    print("Database connection successful!")
except Exception as e:
    print(f"Database connection error: {e}")
    print(f"Error type: {type(e).__name__}")
    sys.exit(1)
