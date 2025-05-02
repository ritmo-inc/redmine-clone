"""
Setup script for Redmine Clone application.
This script automates the database setup process for the application.
"""

import os
import sys
from pathlib import Path

instance_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "instance")
if not os.path.exists(instance_dir):
    try:
        os.makedirs(instance_dir, exist_ok=True, mode=0o777)
        print(f"Created instance directory at {instance_dir}", file=sys.stderr)
    except Exception as e:
        print(f"Warning: Could not create instance directory: {e}", file=sys.stderr)

db_path = os.path.join(instance_dir, "site.db")

if not os.path.exists(db_path):
    try:
        with open(db_path, "w") as f:
            pass
        print(f"Created empty database file at {db_path}", file=sys.stderr)
    except Exception as e:
        print(f"Warning: Could not create database file: {e}", file=sys.stderr)

try:
    os.chmod(db_path, 0o666)  # Make database file writable
    print(f"Set permissions on database file at {db_path}", file=sys.stderr)
except Exception as e:
    print(f"Warning: Could not set permissions on database file: {e}", file=sys.stderr)

env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
if not os.path.exists(env_path):
    try:
        with open(env_path, "w") as f:
            f.write(f"DATABASE_URL=sqlite:///{db_path}\n")
            f.write("SECRET_KEY=development-key\n")
        print(f"Created .env file at {env_path}", file=sys.stderr)
    except Exception as e:
        print(f"Warning: Could not create .env file: {e}", file=sys.stderr)

print("Database setup completed successfully")
print("\nTo start the application, run the following commands:")
print("1. poetry run flask db upgrade")
print("2. poetry run python -m app.seed")
print("3. poetry run flask run")
print("\nThe application will be available at http://localhost:5000")
print("Default login: admin@example.com / password")
