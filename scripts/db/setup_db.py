"""Setup database file with proper permissions"""

import os
import sqlite3

base_dir = os.path.abspath(os.path.dirname(__file__))
instance_dir = os.path.join(base_dir, "instance")
db_path = os.path.join(instance_dir, "site.db")

print(f"Database path: {db_path}")

if not os.path.exists(instance_dir):
    os.makedirs(instance_dir, exist_ok=True)
    os.chmod(instance_dir, 0o777)  # Full permissions
    print(f"Created instance directory: {instance_dir}")

if not os.path.exists(db_path):
    with open(db_path, "w") as f:
        pass
    print(f"Created database file: {db_path}")

os.chmod(db_path, 0o777)  # Full permissions
print(f"Set database file permissions: {oct(os.stat(db_path).st_mode)[-3:]}")

try:
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='user'")
    if not cursor.fetchone():
        print("Creating user table...")
        cursor.execute(
            """
        CREATE TABLE user (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL,
            department TEXT,
            is_admin BOOLEAN DEFAULT 0,
            is_active BOOLEAN DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            last_login TIMESTAMP
        )
        """
        )

        from werkzeug.security import generate_password_hash

        admin_password = generate_password_hash(
            "admin123", method="pbkdf2:sha256:100000"
        )
        cursor.execute(
            """
        INSERT INTO user (name, email, password, is_admin)
        VALUES (?, ?, ?, ?)
        """,
            ("admin", "admin@example.com", admin_password, True),
        )

        conn.commit()
        print("Created admin user: admin@example.com / admin123")
    else:
        print("User table already exists")

    conn.close()
    print("Database setup completed successfully")
except Exception as e:
    print(f"Error setting up database: {e}")
    print(f"Error type: {type(e).__name__}")
