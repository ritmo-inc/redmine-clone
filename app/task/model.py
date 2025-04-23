"""Task and TaskStatus models for the application."""

from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional

from sqlalchemy import Enum as SQLAlchemyEnum
from sqlalchemy.ext.hybrid import hybrid_property
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates

from app import db
from app.core.exceptions import ValidationError
from app.timelog.model import TimeLog


class TaskStatus(str, Enum):
    """Task status enum class"""

    TODO = "todo"
    IN_PROGRESS = "in_progress"
    IN_REVIEW = "in_review"
    DONE = "done"

    @property
    def label(self) -> str:
        return {
            self.TODO: "未対応",
            self.IN_PROGRESS: "進行中",
            self.IN_REVIEW: "レビュー中",
            self.DONE: "完了",
        }[self]

    @property
    def badge_color(self) -> str:
        return {
            self.TODO: "secondary",
            self.IN_PROGRESS: "primary",
            self.IN_REVIEW: "warning",
            self.DONE: "success",
        }[self]

    def __str__(self) -> str:
        return self.value


class TaskPriority(int, Enum):
    """タスク優先度の列挙型クラス"""

    LOW = 1
    MEDIUM = 2
    HIGH = 3

    @property
    def label(self) -> str:
        return {
            self.LOW: "低",
            self.MEDIUM: "中",
            self.HIGH: "高",
        }[self]

    @property
    def badge_color(self) -> str:
        return {
            self.LOW: "info",
            self.MEDIUM: "warning",
            self.HIGH: "danger",
        }[self]


class Task(db.Model):  # type: ignore
    """Task model definition"""

    __tablename__ = "task"

    id: Mapped[int] = mapped_column(db.Integer, primary_key=True)
    title: Mapped[str] = mapped_column(db.String(100), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(db.Text)
    status: Mapped[TaskStatus] = mapped_column(
        SQLAlchemyEnum(TaskStatus), nullable=False, default=TaskStatus.TODO
    )
    priority: Mapped[int] = mapped_column(db.Integer, default=0)
    estimated_hours: Mapped[Optional[float]] = mapped_column(db.Float)
    user_id: Mapped[Optional[int]] = mapped_column(
        db.Integer, db.ForeignKey("user.id", ondelete="SET NULL")
    )
    assignee_id: Mapped[Optional[int]] = mapped_column(
        db.Integer, db.ForeignKey("user.id", ondelete="SET NULL")
    )
    project_id: Mapped[int] = mapped_column(
        db.Integer, db.ForeignKey("project.id", ondelete="CASCADE"), nullable=False
    )
    created_by: Mapped[int] = mapped_column(
        db.Integer, db.ForeignKey("user.id", ondelete="CASCADE"), nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        db.DateTime, nullable=False, default=datetime.utcnow
    )
    updated_at: Mapped[datetime] = mapped_column(
        db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow
    )
    # タスク進捗管理用のフィールド
    progress: Mapped[int] = mapped_column(db.Integer, default=0)
    start_at: Mapped[Optional[datetime]] = mapped_column(db.DateTime, nullable=True)
    time_spent: Mapped[float] = mapped_column(db.Float, default=0)
    # タスク依存関係のフィールド
    depends_on_id: Mapped[Optional[int]] = mapped_column(
        db.Integer, db.ForeignKey("task.id", ondelete="SET NULL"), nullable=True
    )
    parent_id: Mapped[Optional[int]] = mapped_column(
        db.Integer, db.ForeignKey("task.id", ondelete="SET NULL"), nullable=True
    )

    # Relationships
    assignee = relationship(
        "User", foreign_keys=[assignee_id], backref="assigned_tasks"
    )
    user = relationship("User", foreign_keys=[user_id], back_populates="tasks")
    creator = relationship(
        "User", foreign_keys=[created_by], back_populates="created_tasks"
    )
    project = relationship("Project")
    parent = relationship(
        "Task", remote_side=[id], foreign_keys=[parent_id], backref="children"
    )
    depends_on = relationship(
        "Task",
        remote_side=[id],
        foreign_keys=[depends_on_id],
        backref="dependent_tasks",
    )

    def __repr__(self) -> str:
        return f"<Task {self.id} {self.title}>"

    @validates("title")
    def validate_title(self, key: str, value: str) -> str:
        """タイトルの長さを検証する"""
        if len(value.strip()) == 0:
            raise ValidationError("タイトルは必須です")
        if len(value) > 100:
            raise ValidationError("タイトルは100文字以内で入力してください")
        return value

    @validates("description")
    def validate_description(self, key: str, value: Optional[str]) -> Optional[str]:
        """説明の長さを検証する"""
        if value and len(value) > 1000:
            raise ValidationError("説明は1000文字以内で入力してください")
        return value

    @validates("estimated_hours")
    def validate_estimated_hours(
        self, key: str, value: Optional[float]
    ) -> Optional[float]:
        """見積もり時間を検証する"""
        if value is not None and value < 0:
            raise ValidationError("見積もり時間は0以上の値を入力してください")
        if value is not None and value > 1000:
            raise ValidationError("見積もり時間は1000時間以内で入力してください")
        return value

    @property
    def status_label(self) -> str:
        """ステータスのラベルを取得"""
        return TaskStatus(self.status).label

    @property
    def status_badge_color(self) -> str:
        """ステータスに対応するバッジの色を取得"""
        return TaskStatus(self.status).badge_color

    @property
    def total_logged_hours(self) -> float:
        """タスクの合計作業時間を取得"""
        return TimeLog.get_total_hours_by_task(self.id)

    def is_assignee(self, user_id: int) -> bool:
        """指定されたユーザーが担当者かどうかを判定"""
        return self.assignee_id == user_id

    def is_creator(self, user_id: int) -> bool:
        """指定されたユーザーが作成者かどうかを判定"""
        return self.created_by == user_id

    @hybrid_property
    def progress_percentage(self) -> int:
        """タスクの進捗率を計算"""
        if not self.estimated_hours or self.estimated_hours <= 0:
            if self.status == TaskStatus.DONE:
                return 100
            return 0

        total_hours = self.total_logged_hours
        if total_hours <= 0:
            return 0

        percentage = min(int((total_hours / self.estimated_hours) * 100), 100)

        # ステータスが完了の場合は100%を返す
        if self.status == TaskStatus.DONE:
            return 100

        return percentage

    def to_dict(self) -> Dict:
        """Convert task to dictionary"""
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "status": self.status,
            "status_label": self.status_label,
            "priority": self.priority,
            "estimated_hours": self.estimated_hours,
            "total_logged_hours": self.total_logged_hours,
            "progress_percentage": self.progress_percentage,
            "assignee_id": self.assignee_id,
            "assignee": self.assignee.to_dict() if self.assignee else None,
            "project_id": self.project_id,
            "created_by": self.created_by,
            "creator": self.creator.to_dict() if self.creator else None,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }

    @staticmethod
    def get_tasks_by_status(project_id: int) -> Dict[str, List]:
        """ステータス別にタスクを取得"""
        tasks = Task.query.filter_by(project_id=project_id).all()
        result: Dict[str, List] = {status.value: [] for status in TaskStatus}

        for task in tasks:
            result[task.status].append(task.to_dict())

        return result

    @property
    def status_name(self) -> str:
        """タスクのステータス名を取得する"""
        return self.status.name.lower()

    @status_name.setter
    def status_name(self, name: str) -> None:
        """タスクのステータスを名前で設定する"""
        try:
            # nameが大文字小文字を問わずTaskStatusのいずれかの名前と一致する場合、そのステータスをセットする
            name = name.upper()
            # 'OPEN'をTODOとして処理する特別な互換性対応
            if name == "OPEN":
                self.status = TaskStatus.TODO
            else:
                self.status = TaskStatus[name]
        except KeyError:
            # 一致するステータスがない場合はValueErrorを発生させる
            valid_names = [status.name.lower() for status in TaskStatus]
            valid_names.append(
                "open"
            )  # 互換性のために'open'も有効なステータス名として表示
            raise ValueError(
                f"Invalid status name: {name.lower()}. Valid names are: {valid_names}"
            )

    @property
    def status_id(self) -> str:
        """タスクのステータスIDを取得する"""
        return self.status.value

    @status_id.setter
    def status_id(self, id_value) -> None:
        """タスクのステータスをIDで設定する"""
        # 文字列が渡された場合
        if isinstance(id_value, str):
            # 直接TaskStatusの値と比較を試みる
            for status in TaskStatus:
                if status.value == id_value:
                    self.status = status
                    return

            # status_nameとして処理を試みる
            try:
                self.status_name = id_value
                return
            except ValueError:
                # 値が見つからない場合
                valid_values = [status.value for status in TaskStatus]
                raise ValueError(
                    f"Invalid status value: {id_value}. "
                    f"Valid values are: {valid_values}"
                )
        else:
            raise TypeError(
                f"status_id must be a string, got {type(id_value).__name__}"
            )

    @property
    def priority_id(self) -> int:
        """priority_idプロパティへのアクセス互換性のため"""
        return self.priority

    @priority_id.setter
    def priority_id(self, value: int) -> None:
        """priority_idプロパティへの代入互換性のため"""
        self.priority = value

    @property
    def content(self) -> Optional[str]:
        """contentプロパティへのアクセス互換性のため"""
        return self.description

    @content.setter
    def content(self, value: Optional[str]) -> None:
        """contentプロパティへの代入互換性のため"""
        self.description = value

    # タスク進捗管理機能
    def update_progress(self, progress: int) -> None:
        """進捗率を更新する"""
        if 0 <= progress <= 100:
            self.progress = progress

    def start_work(self) -> bool:
        """タスク作業を開始する"""
        from datetime import datetime

        # 既に開始している場合
        start_at = getattr(self, "start_at", None)
        if start_at is not None:
            return False
        self.start_at = datetime.utcnow()
        # ステータスを進行中に変更
        self.status = TaskStatus.IN_PROGRESS
        return True

    def stop_work(self) -> bool:
        """タスク作業を停止する"""
        from datetime import datetime

        # 開始していない場合
        start_at = getattr(self, "start_at", None)
        if start_at is None:
            return False
        # 作業時間を計算して追加
        time_spent = (datetime.utcnow() - start_at).total_seconds() / 60  # 分単位
        self.time_spent = getattr(self, "time_spent", 0) + time_spent
        self.start_at = None
        return True

    def complete(self) -> bool:
        """タスクを完了としてマークする"""
        self.status = TaskStatus.DONE
        self.progress = 100
        return True

    def can_start(self) -> bool:
        """タスクが開始可能かどうかを判定する"""
        # 依存するタスクが存在し、完了していない場合は開始不可
        if self.depends_on_id is not None and self.depends_on is not None:
            if self.depends_on.status != TaskStatus.DONE:
                return False
        return True

    @property
    def is_completed(self) -> bool:
        """タスクが完了しているかどうか"""
        return self.status == TaskStatus.DONE
