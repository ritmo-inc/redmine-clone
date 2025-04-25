"""Create and initialize the simple.db database with admin user"""

import os
import sqlite3

from werkzeug.security import generate_password_hash

db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "simple.db")
print(f"Creating database at {db_path}")

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

cursor.execute(
    """
CREATE TABLE IF NOT EXISTS user (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    password TEXT NOT NULL,
    is_admin BOOLEAN DEFAULT 0,
    is_active BOOLEAN DEFAULT 1,
    department TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
"""
)

cursor.execute("SELECT id FROM user WHERE email = ?", ("admin@example.com",))
admin = cursor.fetchone()

if not admin:
    cursor.execute(
        "INSERT INTO user (name, email, password, is_admin) VALUES (?, ?, ?, ?)",
        ("Admin User", "admin@example.com", generate_password_hash("admin123"), 1),
    )

    cursor.execute(
        "INSERT INTO user (name, email, password, is_admin) VALUES (?, ?, ?, ?)",
        ("Test User", "user1@example.com", generate_password_hash("password"), 0),
    )

conn.commit()
conn.close()

os.chmod(db_path, 0o777)  # rwxrwxrwx
print(f"Database created successfully at {db_path}")
print(f"Database permissions: {oct(os.stat(db_path).st_mode)[-3:]}")
