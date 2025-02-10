from datetime import datetime

from app import db


class Project(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(128), nullable=False)
    time = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(
        db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )
    tasks = db.relationship("Task", backref="project", lazy=True)
    time_logs = db.relationship("TimeLog", backref="project", lazy=True)

    def __repr__(self):
        return f"Project('{self.title}')"
