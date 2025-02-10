from datetime import datetime

from app import db


class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(128), nullable=False)
    project_id = db.Column(db.Integer, db.ForeignKey("project.id"), nullable=True)
    status_id = db.Column(db.Integer, default=1)
    priority_id = db.Column(db.Integer, nullable=True)
    due_at = db.Column(db.DateTime, nullable=True)
    start_at = db.Column(db.DateTime, nullable=True)
    time = db.Column(db.Integer, default=0)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=True)
    time_logs = db.relationship("TimeLog", backref="task", lazy=True)

    def __repr__(self):
        return f"Task('{self.title}', '{self.due_at}')"
