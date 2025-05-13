"""
Database initialization script for Redmine Clone.
This script ensures the database is properly initialized during deployment.
"""

import logging
import os
import sqlite3
import sys
import time
from pathlib import Path

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

sys.path.append(os.path.dirname(os.path.abspath(__file__)))


def init_database():
    """Initialize the database with tables and seed data."""
    logger.info("Starting database initialization...")

    db_path = "/opt/render/project/src/instance/site.db"

    instance_dir = Path("/opt/render/project/src/instance")
    instance_dir.mkdir(exist_ok=True)

    if not os.path.exists(db_path):
        Path(db_path).touch()

    os.chmod(db_path, 0o666)

    logger.info(f"Database file created at {db_path} with permissions 666")

    try:
        from werkzeug.security import generate_password_hash

        from app import create_app, db
        from app.user.model import User

        logger.info("Initializing database using Flask-SQLAlchemy")
        app = create_app()

        with app.app_context():
            db.create_all()
            logger.info("Database tables created using Flask-SQLAlchemy")

            admin = User.query.filter_by(email="admin@example.com").first()
            if not admin:
                logger.info("Creating test users")
                admin = User(
                    name="admin",
                    email="admin@example.com",
                    password=generate_password_hash("password"),
                    role_id=1,  # Admin role
                )
                db.session.add(admin)

                user1 = User(
                    name="user1",
                    email="user1@example.com",
                    password=generate_password_hash("password"),
                    role_id=0,  # Regular user role
                )
                db.session.add(user1)

                user2 = User(
                    name="user2",
                    email="user2@example.com",
                    password=generate_password_hash("password"),
                    role_id=0,  # Regular user role
                )
                db.session.add(user2)

                db.session.commit()
                logger.info("Test users created successfully")
            else:
                logger.info("Admin user already exists, skipping user creation")

        logger.info("Database initialization completed successfully")
        return True
    except Exception as e:
        logger.error(f"Error initializing database with Flask-SQLAlchemy: {str(e)}")

    try:
        logger.info("Falling back to direct SQLite commands")
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        cursor.execute(
            """
        CREATE TABLE IF NOT EXISTS user (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            display_name TEXT,
            role_id INTEGER NOT NULL DEFAULT 0,
            run_task_id INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
        )

        cursor.execute(
            "SELECT COUNT(*) FROM user WHERE email = ?", ("admin@example.com",)
        )
        admin_exists = cursor.fetchone()[0] > 0

        if not admin_exists:
            from werkzeug.security import generate_password_hash

            cursor.execute(
                """
            INSERT INTO user (name, email, password, role_id)
            VALUES (?, ?, ?, ?)
            """,
                ("admin", "admin@example.com", generate_password_hash("password"), 1),
            )

            cursor.execute(
                """
            INSERT INTO user (name, email, password, role_id)
            VALUES (?, ?, ?, ?)
            """,
                ("user1", "user1@example.com", generate_password_hash("password"), 0),
            )

            cursor.execute(
                """
            INSERT INTO user (name, email, password, role_id)
            VALUES (?, ?, ?, ?)
            """,
                ("user2", "user2@example.com", generate_password_hash("password"), 0),
            )

            logger.info("Test users created successfully using direct SQLite commands")
        else:
            logger.info("Admin user already exists, skipping user creation")

        cursor.execute(
            """
        CREATE TABLE IF NOT EXISTS project (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            status TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
        )

        cursor.execute(
            """
        CREATE TABLE IF NOT EXISTS project_members (
            project_id INTEGER,
            user_id INTEGER,
            PRIMARY KEY (project_id, user_id),
            FOREIGN KEY (project_id) REFERENCES project (id),
            FOREIGN KEY (user_id) REFERENCES user (id)
        )
        """
        )

        cursor.execute(
            """
        CREATE TABLE IF NOT EXISTS task (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            status TEXT NOT NULL,
            priority TEXT NOT NULL,
            due_date DATE,
            time_spent INTEGER DEFAULT 0,
            start_at TIMESTAMP,
            project_id INTEGER,
            user_id INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (project_id) REFERENCES project (id),
            FOREIGN KEY (user_id) REFERENCES user (id)
        )
        """
        )

        cursor.execute(
            """
        CREATE TABLE IF NOT EXISTS time_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            minutes INTEGER NOT NULL,
            activity_type TEXT NOT NULL,
            comment TEXT,
            task_id INTEGER,
            user_id INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (task_id) REFERENCES task (id),
            FOREIGN KEY (user_id) REFERENCES user (id)
        )
        """
        )

        conn.commit()
        conn.close()
        logger.info(
            "Database initialization completed successfully using direct SQLite commands"
        )
        return True
    except Exception as e:
        logger.error(
            f"Error initializing database with direct SQLite commands: {str(e)}"
        )
        return False


if __name__ == "__main__":
    max_attempts = 3
    for attempt in range(1, max_attempts + 1):
        try:
            logger.info(f"Database initialization attempt {attempt}/{max_attempts}")
            success = init_database()
            if success:
                logger.info("Database initialization successful!")
                break
            else:
                logger.error(
                    f"Database initialization failed (attempt {attempt}/{max_attempts})"
                )
                if attempt < max_attempts:
                    logger.info(f"Retrying in 5 seconds...")
                    time.sleep(5)
        except Exception as e:
            logger.error(
                f"Error during database initialization (attempt {attempt}/{max_attempts}): {str(e)}"
            )
            if attempt < max_attempts:
                logger.info(f"Retrying in 5 seconds...")
                time.sleep(5)
            else:
                logger.error(
                    "All attempts failed. Database initialization unsuccessful."
                )
                raise
