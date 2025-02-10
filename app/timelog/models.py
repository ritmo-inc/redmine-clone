from datetime import datetime

from app import db


class TimeLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(128), nullable=False)
    start_at = db.Column(db.DateTime, nullable=True)
    time = db.Column(db.Integer, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    project_id = db.Column(db.Integer, db.ForeignKey("project.id"), nullable=True)
    task_id = db.Column(db.Integer, db.ForeignKey("task.id"), nullable=True)

    def __repr__(self):
        return f"TimeLog('{self.title}', '{self.start_at}', '{self.time}')"
