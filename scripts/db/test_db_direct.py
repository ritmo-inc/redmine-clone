"""Direct database connection test with SQLAlchemy"""

import os
import sys

from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.pool import NullPool

app = Flask(__name__)

base_dir = os.path.abspath(os.path.dirname(__file__))
instance_dir = os.path.join(base_dir, "instance")
db_path = os.path.join(instance_dir, "site.db")

print(f"Database path: {db_path}")
print(f"Database exists: {os.path.exists(db_path)}")

if os.path.exists(db_path):
    print(f"Database permissions: {oct(os.stat(db_path).st_mode)[-3:]}")

app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{db_path}"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
    "poolclass": NullPool,
    "connect_args": {"check_same_thread": False},
}

db = SQLAlchemy(app)


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)


with app.app_context():
    try:
        users = User.query.all()
        print(f"Successfully queried the database. Found {len(users)} users.")
        for user in users:
            print(f"User: {user.id}, {user.name}, {user.email}")
    except Exception as e:
        print(f"Error connecting to database: {e}")
        print(f"Error type: {type(e).__name__}")
        sys.exit(1)

print("Database connection test completed successfully.")
