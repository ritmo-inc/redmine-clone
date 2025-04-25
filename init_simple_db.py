"""Initialize the simple database with required schema and admin user"""
import os
import sys
from datetime import datetime

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db
from app.user.model import User

app = create_app()

with app.app_context():
    db.create_all()
    
    admin = User.query.filter_by(email="admin@example.com").first()
    
    if not admin:
        admin = User(
            name="Admin User",
            email="admin@example.com",
            password="admin123",  # This will be hashed by the model
            is_admin=True,
            created_at=datetime.now(),
            updated_at=datetime.now()
        )
        db.session.add(admin)
        
        user = User(
            name="Test User",
            email="user1@example.com",
            password="password",  # This will be hashed by the model
            is_admin=False,
            created_at=datetime.now(),
            updated_at=datetime.now()
        )
        db.session.add(user)
        
        db.session.commit()
        print("Admin and test users created successfully")
    else:
        print("Admin user already exists")
    
    from sqlalchemy import inspect
    inspector = inspect(db.engine)
    tables = inspector.get_table_names()
    print(f"Tables in database: {tables}")
    
    admin = User.query.filter_by(email="admin@example.com").first()
    if admin:
        print(f"Admin user exists: {admin.name} (ID: {admin.id})")
    else:
        print("Admin user does not exist")
