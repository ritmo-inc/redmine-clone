from datetime import datetime

from app import db
from app.timelog.model import TimeLog


class Project(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    time = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(
        db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )
    task = db.relationship("Task", backref="project", lazy=True)
    time_logs = db.relationship("TimeLog", backref="project", lazy=True)

    def __repr__(self):
        return f"Project('{self.title}')"
