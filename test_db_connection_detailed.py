"""Detailed database connection test script"""

import os
import sys
import time

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import NullPool

base_dir = os.path.abspath(os.path.dirname(__file__))
instance_dir = os.path.join(base_dir, "instance")
db_path = os.path.join(instance_dir, "site.db")

print(f"Current working directory: {os.getcwd()}")
print(f"Database directory: {instance_dir}")
print(f"Database path: {db_path}")
print(f"Database file exists: {os.path.exists(db_path)}")

if os.path.exists(instance_dir):
    print(f"Database directory permissions: {oct(os.stat(instance_dir).st_mode)[-3:]}")
    print(f"Database directory owner: {os.stat(instance_dir).st_uid}")

    if os.path.exists(db_path):
        print(f"Database file permissions: {oct(os.stat(db_path).st_mode)[-3:]}")
        print(f"Database file owner: {os.stat(db_path).st_uid}")

        try:
            os.chmod(db_path, 0o666)  # rw-rw-rw-
            print(
                f"Updated database file permissions: {oct(os.stat(db_path).st_mode)[-3:]}"
            )
        except Exception as e:
            print(f"Error setting database file permissions: {e}")
    else:
        print("Database file does not exist!")
else:
    print("Database directory does not exist!")

print("\n=== Testing direct SQLite connection ===")
try:
    import sqlite3

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT 1")
    result = cursor.fetchone()
    print(f"Direct SQLite connection successful: {result}")
    cursor.execute("SELECT COUNT(*) FROM user")
    user_count = cursor.fetchone()
    print(f"User count: {user_count}")
    conn.close()
except Exception as e:
    print(f"Direct SQLite connection failed: {e}")
    print(f"Error type: {type(e).__name__}")

print("\n=== Testing SQLAlchemy connection with NullPool ===")
try:
    engine = create_engine(f"sqlite:///{db_path}", poolclass=NullPool)
    conn = engine.connect()
    result = conn.execute(text("SELECT 1")).scalar()
    print(f"SQLAlchemy connection (NullPool) successful: {result}")
    user_count = conn.execute(text("SELECT COUNT(*) FROM user")).scalar()
    print(f"User count: {user_count}")
    conn.close()
except Exception as e:
    print(f"SQLAlchemy connection (NullPool) failed: {e}")
    print(f"Error type: {type(e).__name__}")

print("\n=== Testing SQLAlchemy connection with default pool ===")
try:
    engine = create_engine(f"sqlite:///{db_path}")
    conn = engine.connect()
    result = conn.execute(text("SELECT 1")).scalar()
    print(f"SQLAlchemy connection (default pool) successful: {result}")
    user_count = conn.execute(text("SELECT COUNT(*) FROM user")).scalar()
    print(f"User count: {user_count}")
    conn.close()
except Exception as e:
    print(f"SQLAlchemy connection (default pool) failed: {e}")
    print(f"Error type: {type(e).__name__}")

print("\n=== Testing SQLAlchemy Session ===")
try:
    engine = create_engine(f"sqlite:///{db_path}")
    Session = sessionmaker(bind=engine)
    session = Session()
    result = session.execute(text("SELECT 1")).scalar()
    print(f"SQLAlchemy Session connection successful: {result}")
    user_count = session.execute(text("SELECT COUNT(*) FROM user")).scalar()
    print(f"User count: {user_count}")
    session.close()
except Exception as e:
    print(f"SQLAlchemy Session connection failed: {e}")
    print(f"Error type: {type(e).__name__}")

print("\n=== Testing with URI parameters ===")
try:
    engine = create_engine(f"sqlite:///{db_path}?mode=rwc")
    conn = engine.connect()
    result = conn.execute(text("SELECT 1")).scalar()
    print(f"SQLAlchemy connection with URI parameters successful: {result}")
    conn.close()
except Exception as e:
    print(f"SQLAlchemy connection with URI parameters failed: {e}")
    print(f"Error type: {type(e).__name__}")

print("\n=== Process Information ===")
print(f"Process ID: {os.getpid()}")
print(f"Process user ID: {os.getuid()}")
print(f"Process group ID: {os.getgid()}")

print("\n=== Testing database file creation ===")
test_db_path = os.path.join(instance_dir, "test_connection.db")
try:
    if os.path.exists(test_db_path):
        os.remove(test_db_path)

    engine = create_engine(f"sqlite:///{test_db_path}")
    conn = engine.connect()
    conn.execute(text("CREATE TABLE test (id INTEGER PRIMARY KEY, value TEXT)"))
    conn.execute(text("INSERT INTO test (value) VALUES ('test')"))
    result = conn.execute(text("SELECT * FROM test")).fetchall()
    print(f"Test database creation successful: {result}")
    conn.close()

    if os.path.exists(test_db_path):
        print(f"Test database file created successfully: {test_db_path}")
        print(
            f"Test database file permissions: {oct(os.stat(test_db_path).st_mode)[-3:]}"
        )
except Exception as e:
    print(f"Test database creation failed: {e}")
    print(f"Error type: {type(e).__name__}")
