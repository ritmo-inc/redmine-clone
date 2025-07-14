"""Project model."""

from datetime import datetime
from typing import TYPE_CHECKING, List, Optional

from sqlalchemy.ext.hybrid import hybrid_property
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates

from app import db
from app.core.exceptions import ValidationError

# 型チェック時のみインポート
if TYPE_CHECKING:
    from app.models.task import Task
    from app.models.user import User

# プロジェクトメンバーシップの中間テーブル
project_members = db.Table(
    "project_members",
    db.Column(
        "project_id",
        db.Integer,
        db.ForeignKey("project.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    db.Column(
        "user_id",
        db.Integer,
        db.ForeignKey("user.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    db.Column("created_at", db.DateTime, default=datetime.utcnow),
)


class Project(db.Model):  # type: ignore
    """プロジェクトモデル"""

    __tablename__ = "project"

    id: Mapped[int] = mapped_column(db.Integer, primary_key=True)
    title: Mapped[str] = mapped_column(db.String(100), nullable=False, index=True)
    description: Mapped[Optional[str]] = mapped_column(db.Text)
    status: Mapped[str] = mapped_column(db.String(20), default="active")
    created_at: Mapped[datetime] = mapped_column(db.DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )
    created_by: Mapped[Optional[int]] = mapped_column(
        db.Integer, db.ForeignKey("user.id", ondelete="SET NULL")
    )

    # リレーションシップ
    tasks: Mapped[List["Task"]] = relationship(
        "Task", back_populates="project", lazy="select", cascade="all, delete-orphan"
    )
    # メンバーシップリレーションシップの定義
    members = relationship(
        "User",
        secondary=project_members,
        backref=db.backref("member_projects", lazy="dynamic"),
        lazy="dynamic",
    )
    # ワークフロールール
    workflow_rules = relationship(
        "WorkflowRule", back_populates="project", cascade="all, delete-orphan"
    )

    def __init__(
        self,
        title: str,
        description: Optional[str] = None,
        status: str = "active",
        created_by: Optional[int] = None,
    ) -> None:
        """プロジェクトの初期化

        Args:
            title: プロジェクトタイトル
            description: プロジェクト説明
            status: プロジェクトステータス
            created_by: 作成者のユーザーID
        """
        self.title = title
        self.description = description
        self.status = status
        self.created_by = created_by

    @validates("title")
    def validate_title(self, key: str, title: str) -> str:
        if not title or len(title.strip()) == 0:
            raise ValidationError("タイトルは必須です")
        if len(title) > 100:
            raise ValidationError("タイトルは100文字以内で入力してください")
        return title.strip()

    @validates("status")
    def validate_status(self, key: str, status: str) -> str:
        if status not in ["active", "completed"]:
            raise ValidationError("無効なステータスです")
        return status

    def __repr__(self) -> str:
        return f"Project('{self.title}')"

    @hybrid_property
    def is_active(self) -> bool:
        return bool(self.status == "active")

    @hybrid_property
    def is_completed(self) -> bool:
        return bool(self.status == "completed")

    def get_progress(self) -> float:
        """プロジェクトの進捗率を計算 - シンプル化
        完了したタスクの割合を計算します。

        Returns:
            float: 進捗率（パーセンテージ）
        """
        # 循環インポートを避けるため、関数内でインポート
        from app.models.task import Task, TaskStatus

        # プロジェクトに関連するタスクを直接クエリで取得
        task_list = Task.query.filter_by(project_id=self.id).all()

        if not task_list:
            return 0.0

        completed_tasks = sum(1 for task in task_list if task.status == TaskStatus.DONE)

        return (completed_tasks / len(task_list)) * 100 if task_list else 0.0

    def is_member(self, user: "User") -> bool:
        """ユーザーがプロジェクトのメンバーかどうかを判定
        Args:
            user: 確認するユーザー
        Returns:
            bool: メンバーの場合はTrue
        """
        return self.members.filter_by(id=user.id).first() is not None

    def get_total_time(self) -> float:
        """プロジェクトの合計作業時間を計算

        Returns:
            float: 合計作業時間（時間単位）
        """
        # 循環インポートを避けるため、関数内でインポート
        from app.models.timelog import TimeLog

        project_logs = TimeLog.query.filter_by(project_id=self.id).all()
        project_time: float = sum(log.hours for log in project_logs if log.hours) or 0.0

        task_time: float = 0.0
        for task in self.tasks:
            task_logs = TimeLog.query.filter_by(task_id=task.id).all()
            task_time += sum(log.hours for log in task_logs if log.hours) or 0.0

        return project_time + task_time

    def get_time_format(self) -> str:
        """作業時間を時間:分形式でフォーマット

        Returns:
            str: HH:MM形式の作業時間
        """
        total_hours = self.get_total_time()
        hours = int(total_hours)
        minutes = int((total_hours - hours) * 60)
        return f"{hours:02d}:{minutes:02d}"

    def to_dict(self) -> dict:
        """プロジェクトをAPI用の辞書に変換

        Returns:
            dict: プロジェクト情報の辞書
        """
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "status": self.status,
            "is_active": self.is_active,
            "is_completed": self.is_completed,
            "progress": self.get_progress(),
            "total_time": self.get_total_time(),
            "time_format": self.get_time_format(),
            "created_by": self.created_by,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }
