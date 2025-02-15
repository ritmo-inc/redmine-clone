from datetime import datetime

from app import db


class Task(db.Model):
    # Status constants
    STATUS_NOT_STARTED = 1
    STATUS_WAITING = 2
    STATUS_IN_PROGRESS = 3
    STATUS_COMPLETED = 4

    STATUS_CHOICES = {
        STATUS_NOT_STARTED: "未着手",
        STATUS_WAITING: "待機中",
        STATUS_IN_PROGRESS: "進行中",
        STATUS_COMPLETED: "完了",
    }

    # Priority constants
    PRIORITY_LOW = 1
    PRIORITY_MEDIUM = 2
    PRIORITY_HIGH = 3

    PRIORITY_CHOICES = {PRIORITY_LOW: "低", PRIORITY_MEDIUM: "中", PRIORITY_HIGH: "高"}

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(128), nullable=False)
    content = db.Column(db.Text, nullable=True)
    project_id = db.Column(db.Integer, db.ForeignKey("project.id"), nullable=True)
    status_id = db.Column(db.Integer, default=1)
    priority_id = db.Column(db.Integer, default=2)
    due_at = db.Column(db.DateTime, nullable=True)
    start_at = db.Column(db.DateTime, nullable=True)
    time = db.Column(db.Integer, default=0)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(
        db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )
    time_logs = db.relationship("TimeLog", backref="task", lazy=True)
    start_date = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    end_date = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    def __repr__(self):
        return f"Task('{self.title}', '{self.status_id}', '{self.priority_id}')"

    def get_status_label(self):
        return self.STATUS_CHOICES.get(self.status_id, "不明")

    def get_priority_label(self):
        return self.PRIORITY_CHOICES.get(self.priority_id, "不明")
