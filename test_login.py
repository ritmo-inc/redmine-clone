"""
Test script to verify login functionality with admin credentials.
"""

import os
import sys

from flask import Flask
from flask_login import login_user
from werkzeug.security import check_password_hash, generate_password_hash

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db
from app.user.model import User


def test_admin_login():
    """Test login with admin credentials."""
    app = create_app()

    with app.app_context():
        print("Checking database tables...")
        from sqlalchemy import inspect

        inspector = inspect(db.engine)
        tables = inspector.get_table_names()
        print(f"Tables in database: {tables}")

        print("\nChecking admin user...")
        admin = User.query.filter_by(email="admin@example.com").first()
        if admin:
            print(
                f"Admin user found: {admin.name}, {admin.email}, role_id={admin.role_id}"
            )
            print(f"Admin user is_admin: {admin.is_admin}")
            print(f"Admin user is_active: {admin.is_active}")

            test_password = "password"
            password_valid = check_password_hash(admin.password, test_password)
            print(f"Password verification for 'password': {password_valid}")

            try:
                login_result = login_user(admin)
                print(f"login_user result: {login_result}")
            except Exception as e:
                print(f"Error during login_user: {str(e)}")
        else:
            print("Admin user not found. Creating admin user...")
            try:
                admin = User(
                    name="admin",
                    email="admin@example.com",
                    password=generate_password_hash("password"),
                    role_id=1,  # Admin role
                )
                db.session.add(admin)
                db.session.commit()
                print("Admin user created successfully.")
            except Exception as e:
                print(f"Error creating admin user: {str(e)}")


if __name__ == "__main__":
    test_admin_login()
