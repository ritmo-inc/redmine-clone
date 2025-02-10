import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from werkzeug.security import generate_password_hash

from app import create_app, db
from app.users.model import User

app = create_app()

with app.app_context():
    db.create_all()
    if not User.query.filter_by(username="admin").first():
        admin = User(
            username="admin",
            email="admin@example.com",
            password=generate_password_hash("password"),
            is_admin=True,
        )
        db.session.add(admin)
        db.session.commit()
        print("Admin user created.")
    else:
        print("Admin user already exists.")

    if not User.query.filter_by(username="user").first():
        user = User(
            username="user",
            email="user@example.com",
            password=generate_password_hash("password"),
            is_admin=False,
        )
        db.session.add(user)
        db.session.commit()
        print("Regular user created.")
    else:
        print("Regular user already exists.")
