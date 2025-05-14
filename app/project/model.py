from datetime import datetime
from typing import TYPE_CHECKING, List, Optional

from sqlalchemy.orm import Mapped, mapped_column, relationship

from app import db

# 型チェック時のみインポート
if TYPE_CHECKING:
    from app.task.model import Task
    from app.user.model import User


class Project(db.Model):
    """プロジェクトモデル"""

    __tablename__ = "project"

    id: Mapped[int] = mapped_column(db.Integer, primary_key=True)
    title: Mapped[str] = mapped_column(db.String(100), nullable=False, index=True)
    description: Mapped[Optional[str]] = mapped_column(db.Text)
    time: Mapped[int] = mapped_column(db.Integer, default=0)
    user_id: Mapped[Optional[int]] = mapped_column(
        db.Integer, db.ForeignKey("user.id"), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(db.DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    # リレーションシップ
    tasks: Mapped[List["Task"]] = relationship(
        "Task", back_populates="project", lazy="select", cascade="all, delete-orphan"
    )

    def __init__(
        self,
        title: str,
        description: Optional[str] = None,
        user_id: Optional[int] = None,
    ) -> None:
        """プロジェクトの初期化

        Args:
            title: プロジェクトタイトル
            description: プロジェクト説明
            user_id: プロジェクト作成者ID
        """
        self.title = title
        self.description = description
        self.user_id = user_id

    def __repr__(self) -> str:
        return f"Project('{self.title}')"

    def get_time_format(self) -> str:
        """作業時間を時間:分形式でフォーマット

        Returns:
            str: HH:MM形式の作業時間
        """
        hour = self.time // 60
        minutes = self.time % 60
        return f"{hour:02d}:{minutes:02d}"

    @property
    def is_completed(self) -> bool:
        """プロジェクトが完了しているかどうかを判定

        Returns:
            bool: 完了している場合はTrue、そうでない場合はFalse
        """
        if not self.tasks:
            return False

        return all(task.status_id == 3 for task in self.tasks)

    def get_progress(self) -> float:
        """プロジェクトの進捗率を計算

        Returns:
            float: 完了タスクの割合（0-100）
        """
        if not self.tasks:
            return 0.0

        total_tasks = len(self.tasks)
        completed_tasks = sum(1 for task in self.tasks if task.status_id == 3)

        return (completed_tasks / total_tasks) * 100

    def is_member(self, user: "User") -> bool:
        """ユーザーがプロジェクトのメンバーかどうかを判定

        Args:
            user: 判定するユーザー

        Returns:
            bool: メンバーの場合はTrue、そうでない場合はFalse
        """
        if user.is_admin or user.id == self.user_id:
            return True

        from app.task.model import Task

        task_count = Task.query.filter_by(project_id=self.id, user_id=user.id).count()

        return bool(task_count > 0)

    def to_dict(self) -> dict:
        """プロジェクトをAPI用の辞書に変換

        Returns:
            dict: プロジェクト情報の辞書
        """
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "time": self.time,
            "time_format": self.get_time_format(),
            "user_id": self.user_id,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }
