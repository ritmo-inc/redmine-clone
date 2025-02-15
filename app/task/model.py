from datetime import datetime
from enum import Enum

from app import db


class TaskStatus(Enum):
    NOT_STARTED = 1
    WAITING = 2
    IN_PROGRESS = 3
    COMPLETED = 4

    @property
    def label(self):
        return {
            self.NOT_STARTED: "未着手",
            self.WAITING: "待機中",
            self.IN_PROGRESS: "進行中",
            self.COMPLETED: "完了",
        }[self]

    @property
    def css_class(self):
        return {
            self.NOT_STARTED: "secondary",
            self.WAITING: "warning",
            self.IN_PROGRESS: "primary",
            self.COMPLETED: "success",
        }[self]

    @classmethod
    def choices(cls):
        return [(status.value, status.label) for status in cls]


class TaskPriority(Enum):
    LOW = 1
    MEDIUM = 2
    HIGH = 3

    @property
    def label(self):
        return {self.LOW: "低", self.MEDIUM: "中", self.HIGH: "高"}[self]

    @property
    def css_class(self):
        return {self.LOW: "success", self.MEDIUM: "warning", self.HIGH: "danger"}[self]

    @classmethod
    def choices(cls):
        return [(priority.value, priority.label) for priority in cls]


class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(128), nullable=False)
    content = db.Column(db.Text, nullable=True)
    project_id = db.Column(db.Integer, db.ForeignKey("project.id"), nullable=True)
    status_id = db.Column(db.Integer, default=TaskStatus.NOT_STARTED.value)
    priority_id = db.Column(db.Integer, default=TaskPriority.MEDIUM.value)
    due_at = db.Column(db.DateTime, nullable=True)
    start_at = db.Column(db.DateTime, nullable=True)
    time = db.Column(db.Integer, default=0)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(
        db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    # 新しい機能: 依存関係
    parent_id = db.Column(db.Integer, db.ForeignKey("task.id"), nullable=True)
    children = db.relationship(
        "Task", backref=db.backref("parent", remote_side=[id]), foreign_keys=[parent_id]
    )

    # 新しい機能: 前後のタスク
    depends_on_id = db.Column(db.Integer, db.ForeignKey("task.id"), nullable=True)
    dependent_tasks = db.relationship(
        "Task",
        backref=db.backref("depends_on", remote_side=[id]),
        foreign_keys=[depends_on_id],
    )

    # 新しい機能: テンプレートフラグ
    is_template = db.Column(db.Boolean, default=False)
    template_name = db.Column(db.String(128), nullable=True)

    # 新しい機能: 進捗
    progress = db.Column(db.Integer, default=0)
    estimated_hours = db.Column(db.Float, default=0)

    # パフォーマンスモニタリング用
    last_activity_at = db.Column(db.DateTime, nullable=True)
    total_time_spent = db.Column(db.Integer, default=0)  # 合計作業時間（分）
    actual_hours = db.Column(db.Float, default=0)  # 実際の作業時間
    performance_index = db.Column(db.Float, default=1.0)  # パフォーマンス指標

    STATUS_CHOICES = [
        (TaskStatus.NOT_STARTED.value, TaskStatus.NOT_STARTED.label),
        (TaskStatus.WAITING.value, TaskStatus.WAITING.label),
        (TaskStatus.IN_PROGRESS.value, TaskStatus.IN_PROGRESS.label),
        (TaskStatus.COMPLETED.value, TaskStatus.COMPLETED.label),
    ]

    PRIORITY_CHOICES = [
        (TaskPriority.LOW.value, TaskPriority.LOW.label),
        (TaskPriority.MEDIUM.value, TaskPriority.MEDIUM.label),
        (TaskPriority.HIGH.value, TaskPriority.HIGH.label),
    ]

    def __repr__(self):
        return f"Task('{self.title}', status='{self.status.label}', priority='{self.priority.label}')"

    @property
    def status(self):
        return TaskStatus(self.status_id)

    @property
    def priority(self):
        return TaskPriority(self.priority_id)

    def get_status_label(self):
        return self.status.label

    def get_priority_label(self):
        return self.priority.label

    def get_status_class(self):
        return self.status.css_class

    def get_priority_class(self):
        return self.priority.css_class

    def update_performance_metrics(self):
        """パフォーマンス指標を更新"""
        if self.estimated_hours > 0 and self.actual_hours > 0:
            self.performance_index = self.estimated_hours / self.actual_hours

        if self.last_activity_at:
            time_diff = (
                datetime.utcnow() - self.last_activity_at
            ).total_seconds() / 3600
            self.actual_hours += time_diff

        self.last_activity_at = datetime.utcnow()

    def start_work(self):
        """作業開始時の処理"""
        if not self.start_at:
            self.start_at = datetime.utcnow()
            self.last_activity_at = datetime.utcnow()
            self.status_id = TaskStatus.IN_PROGRESS.value

    def stop_work(self):
        """作業終了時の処理"""
        if self.start_at:
            time_spent = (datetime.utcnow() - self.start_at).total_seconds() / 60
            self.total_time_spent += int(time_spent)
            self.actual_hours += time_spent / 60
            self.start_at = None
            self.update_performance_metrics()

    def calculate_efficiency(self):
        """タスクの効率性を計算"""
        if self.estimated_hours > 0 and self.actual_hours > 0:
            return (self.estimated_hours / self.actual_hours) * 100
        return 0

    def get_all_subtasks(self):
        """全てのサブタスクを再帰的に取得"""
        result = []
        for child in self.children:
            result.append(child)
            result.extend(child.get_all_subtasks())
        return result

    def calculate_total_progress(self):
        """タスクとサブタスクの合計進捗を計算"""
        if not self.children:
            return self.progress

        subtasks = self.get_all_subtasks()
        if not subtasks:
            return self.progress

        total_progress = self.progress
        for subtask in subtasks:
            total_progress += subtask.progress

        return total_progress / (len(subtasks) + 1)

    def can_start(self):
        """タスクが開始可能かどうかをチェック"""
        if self.depends_on and self.depends_on.status_id != self.STATUS_COMPLETED:
            return False
        return True

    def update_parent_progress(self):
        """親タスクの進捗を更新"""
        if self.parent:
            self.parent.progress = self.parent.calculate_total_progress()
            db.session.add(self.parent)

    @classmethod
    def get_status_choices(cls):
        return TaskStatus.choices()

    @classmethod
    def get_priority_choices(cls):
        return TaskPriority.choices()

    def create_from_template(template_id):
        """テンプレートからタスクを作成"""
        template = Task.query.filter_by(id=template_id, is_template=True).first()
        if not template:
            return None

        new_task = Task(
            title=template.title,
            content=template.content,
            priority_id=template.priority_id,
            estimated_hours=template.estimated_hours,
            project_id=template.project_id,
        )
        return new_task
