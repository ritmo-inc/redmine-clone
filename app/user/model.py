from datetime import datetime

from flask_login import UserMixin

from app import db, login_manager
from app.timelog.model import TimeLog


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(64), unique=True, nullable=False)
    display_name = db.Column(db.String(64))
    email = db.Column(db.String(120), unique=True, nullable=True)
    password = db.Column(db.String(128), nullable=False)
    role_id = db.Column(db.Integer, default=5)
    run_task_id = db.Column(db.Integer, db.ForeignKey("task.id"), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(
        db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )
    time_logs = db.relationship("TimeLog", backref="user", lazy=True)

    def __repr__(self):
        return f"User('{self.name}', '{self.email}')"
