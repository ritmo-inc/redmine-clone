"""データベース初期化スクリプト"""
import os
import sys
from sqlalchemy import text
from app import create_app, db
from app.user.model import User
from werkzeug.security import generate_password_hash

app = create_app()

db_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "instance"))
if not os.path.exists(db_dir):
    os.makedirs(db_dir, exist_ok=True)
    print(f"Created database directory: {db_dir}")

os.chmod(db_dir, 0o777)
print(f"Set directory permissions: {oct(os.stat(db_dir).st_mode)[-3:]}")

with app.app_context():
    print("Dropping all tables...")
    db.drop_all()
    
    print("Creating all tables...")
    db.create_all()
    
    db_path = os.path.join(db_dir, "site.db")
    if os.path.exists(db_path):
        os.chmod(db_path, 0o777)
        print(f"Set database file permissions: {oct(os.stat(db_path).st_mode)[-3:]}")
    else:
        print(f"Warning: Database file not found at {db_path}")
    
    admin = User(
        name="admin",
        email="admin@example.com",
        is_admin=True
    )
    admin.password = generate_password_hash("admin123", method="pbkdf2:sha256:100000")
    
    print("Adding admin user...")
    db.session.add(admin)
    db.session.commit()
    
    try:
        result = db.session.execute(text("SELECT 1")).scalar()
        print(f"Database connection test: {result}")
        
        users = db.session.execute(text("SELECT * FROM user")).fetchall()
        print(f"Found {len(users)} users in database")
        
        print("Database connection successful!")
    except Exception as e:
        print(f"Database connection error: {e}")
        print(f"Error type: {type(e).__name__}")
    
    print(f"Database initialized successfully at {app.config['SQLALCHEMY_DATABASE_URI']}")
