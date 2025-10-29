"""Task and TaskStatus models for the application."""

from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional

from sqlalchemy import Enum as SQLAlchemyEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates

from app import db
from app.core.exceptions import ValidationError


class TaskStatus(str, Enum):
    """Task status enum class"""

    TODO = "todo"
    IN_PROGRESS = "in_progress"
    # IN_REVIEW status removed as it's not used in the application (YAGNI)
    DONE = "done"

    @property
    def label(self) -> str:
        return {
            self.TODO: "未対応",
            self.IN_PROGRESS: "進行中",
            self.DONE: "完了",
        }[self]

    @property
    def badge_color(self) -> str:
        return {
            self.TODO: "secondary",
            self.IN_PROGRESS: "primary",
            self.DONE: "success",
        }[self]

    @property
    def css_class(self) -> str:
        """CSS class for backward compatibility"""
        return self.badge_color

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

    @property
    def css_class(self) -> str:
        """CSS class for backward compatibility"""
        return self.badge_color


class Task(db.Model):  # type: ignore
    """Task model definition"""

    __tablename__ = "task"

    id: Mapped[int] = mapped_column(db.Integer, primary_key=True)
    title: Mapped[str] = mapped_column(db.String(100), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(db.Text)
    status: Mapped[TaskStatus] = mapped_column(
        SQLAlchemyEnum(TaskStatus), nullable=False, default=TaskStatus.TODO
    )
    priority: Mapped[int] = mapped_column(db.Integer, default=TaskPriority.MEDIUM.value)
    estimated_hours: Mapped[Optional[float]] = mapped_column(db.Float)
    user_id: Mapped[Optional[int]] = mapped_column(
        db.Integer, db.ForeignKey("user.id", ondelete="SET NULL", use_alter=True)
    )
    assignee_id: Mapped[Optional[int]] = mapped_column(
        db.Integer, db.ForeignKey("user.id", ondelete="SET NULL", use_alter=True)
    )
    project_id: Mapped[int] = mapped_column(
        db.Integer,
        db.ForeignKey("project.id", ondelete="CASCADE", use_alter=True),
        nullable=False,
    )
    created_by: Mapped[int] = mapped_column(
        db.Integer,
        db.ForeignKey("user.id", ondelete="CASCADE", use_alter=True),
        nullable=False,
    )
    created_at: Mapped[datetime] = mapped_column(
        db.DateTime, nullable=False, default=datetime.utcnow
    )
    updated_at: Mapped[datetime] = mapped_column(
        db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow
    )
    start_at: Mapped[Optional[datetime]] = mapped_column(db.DateTime, nullable=True)
    due_date: Mapped[Optional[datetime]] = mapped_column(db.DateTime, nullable=True)
    time_spent: Mapped[float] = mapped_column(db.Float, default=0)

    # Relationships
    assignee = relationship(
        "User", foreign_keys=[assignee_id], back_populates="assigned_tasks"
    )
    user = relationship("User", foreign_keys=[user_id], back_populates="tasks")
    creator = relationship(
        "User", foreign_keys=[created_by], back_populates="created_tasks"
    )
    project = relationship("Project", back_populates="tasks")

    # コメント機能のリレーションシップ
    comments = relationship("Comment", back_populates="task", lazy="dynamic")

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
    def priority_label(self) -> str:
        """優先度のラベルを取得"""
        return TaskPriority(self.priority).label

    @property
    def priority_badge_color(self) -> str:
        """優先度に対応するバッジの色を取得"""
        return TaskPriority(self.priority).badge_color

    @property
    def due_at(self) -> Optional[datetime]:
        """due_date の別名（後方互換性のため）"""
        return self.due_date

    @due_at.setter
    def due_at(self, value: Optional[datetime]) -> None:
        """due_date の別名セッター（後方互換性のため）"""
        self.due_date = value

    @property
    def total_logged_hours(self) -> float:
        """タスクの合計作業時間を取得（簡素化版）"""
        # 学習向けに簡素化：時間ログ機能は除外
        return 0.0

    def is_assignee(self, user_id: int) -> bool:
        """指定されたユーザーが担当者かどうかを判定"""
        return self.assignee_id == user_id

    def is_creator(self, user_id: int) -> bool:
        """指定されたユーザーが作成者かどうかを判定"""
        return self.created_by == user_id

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
    def status_id(self) -> str:
        """タスクのステータスIDを取得する"""
        return self.status.value

    @status_id.setter
    def status_id(self, id_value: str) -> None:
        """タスクのステータスをIDで設定する"""
        if isinstance(id_value, str):
            for status in TaskStatus:
                if status.value == id_value:
                    self.status = status
                    return
            valid_values = [status.value for status in TaskStatus]
            raise ValueError(
                f"Invalid status value: {id_value}. "
                f"Valid values are: {valid_values}"
            )
        else:
            raise TypeError(
                f"status_id must be a string, got {type(id_value).__name__}"
            )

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
        return True

    @property
    def is_done(self) -> bool:
        """タスクが完了しているかどうか"""
        return self.status == TaskStatus.DONE

    @property
    def status_display(self) -> str:
        """ステータスの表示用ラベルを取得（ダッシュボード用）"""
        return self.status_label

    def start_timer(self, user_id: int) -> None:
        """タイムトラッキング開始"""
        if self.start_at is None:
            self.start_at = datetime.utcnow()
            self.status = TaskStatus.IN_PROGRESS
            # 他の実行中タスクを停止
            db.session.query(Task).filter(
                Task.start_at.isnot(None), Task.id != self.id
            ).update({Task.start_at: None})

    def stop_timer(self) -> int:
        """タイムトラッキング停止・時間記録"""
        if self.start_at is not None:
            elapsed = datetime.utcnow() - self.start_at
            minutes = int(elapsed.total_seconds() / 60)
            self.time_spent += minutes
            self.start_at = None
            return minutes
        return 0

    @property
    def is_doing(self) -> bool:
        """現在実行中かどうか"""
        return self.start_at is not None

    @property
    def is_overdue(self) -> bool:
        """期日を過ぎているかどうか"""
        if self.due_date is None:
            return False
        # 今日の日付を取得（時刻は考慮しない）
        today = datetime.utcnow().date()
        # due_dateがdatetimeオブジェクトの場合は日付部分のみ取得
        due_date_only = self.due_date.date() if isinstance(self.due_date, datetime) else self.due_date
        # 期限が過ぎた（今日より前）かつ未完了の場合に期限切れ
        return today > due_date_only and self.status != TaskStatus.DONE

    def get_priority_display(self) -> str:
        """優先度の表示名を取得"""
        priority_map = {1: "低", 2: "中", 3: "高"}
        return priority_map.get(self.priority, "中")

    @property
    def time_spent_format(self) -> str:
        """作業時間をフォーマット（HH:MM形式）"""
        hours = int(self.time_spent // 60)
        minutes = int(self.time_spent % 60)
        return f"{hours:02d}:{minutes:02d}"

    @property
    def time_spent_minutes(self) -> float:
        """作業時間を分単位で取得"""
        return self.time_spent

    @property
    def has_active_timer(self) -> bool:
        """アクティブなタイマーがあるかどうか"""
        return self.start_at is not None
