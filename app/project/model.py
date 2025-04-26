from datetime import datetime
from enum import Enum
from typing import TYPE_CHECKING, Dict, List, Optional

from sqlalchemy.ext.hybrid import hybrid_property
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates

from app import db
from app.core.exceptions import ValidationError

# 型チェック時のみインポート
if TYPE_CHECKING:
    from app.task.model import Task

if TYPE_CHECKING:
    pass


class ProjectStatus(Enum):
    """プロジェクトステータスの列挙型"""

    ACTIVE = "active"
    COMPLETED = "completed"

    @property
    def label(self) -> str:
        """ステータスの表示名を取得"""
        labels: Dict[ProjectStatus, str] = {
            ProjectStatus.ACTIVE: "進行中",
            ProjectStatus.COMPLETED: "完了",
        }
        return labels[self]

    @classmethod
    def choices(cls) -> List[tuple]:
        """フォーム選択肢用のタプルリストを取得"""
        return [(status.value, status.label) for status in cls]


# プロジェクトメンバーの関連付けテーブル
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
    status: Mapped[str] = mapped_column(
        db.String(20), default=ProjectStatus.ACTIVE.value
    )
    start_date: Mapped[Optional[datetime]] = mapped_column(db.DateTime, nullable=True)
    end_date: Mapped[Optional[datetime]] = mapped_column(db.DateTime, nullable=True)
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
        "User", secondary=project_members, lazy="dynamic", overlaps="member_users"
    )

    def __init__(
        self,
        title: str,
        description: Optional[str] = None,
        status: str = ProjectStatus.ACTIVE.value,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        created_by: Optional[int] = None,
    ) -> None:
        """プロジェクトの初期化

        Args:
            title: プロジェクトタイトル
            description: プロジェクト説明
            status: プロジェクトステータス
            start_date: 開始日
            end_date: 終了日
            created_by: 作成者のユーザーID
        """
        self.title = title
        self.description = description
        self.status = status
        self.start_date = start_date
        self.end_date = end_date
        self.created_by = created_by

    @validates("title")
    def validate_title(self, key: str, title: str) -> str:
        """タイトルのバリデーション"""
        if not title or len(title.strip()) == 0:
            raise ValidationError("タイトルは必須です")
        if len(title) > 100:
            raise ValidationError("タイトルは100文字以内で入力してください")
        return title.strip()

    @validates("status")
    def validate_status(self, key: str, status: str) -> str:
        """ステータスのバリデーション"""
        if status not in [s.value for s in ProjectStatus]:
            raise ValidationError("無効なステータスです")
        return status

    def __repr__(self) -> str:
        return f"Project('{self.title}')"

    @hybrid_property
    def is_active(self) -> bool:
        """プロジェクトが進行中かどうか"""
        return bool(self.status == ProjectStatus.ACTIVE.value)

    @hybrid_property
    def is_completed(self) -> bool:
        """プロジェクトが完了しているかどうか"""
        return bool(self.status == ProjectStatus.COMPLETED.value)

    def get_progress(self) -> float:
        """プロジェクトの進捗率を計算
        Returns:
            float: 進捗率（パーセンテージ）
        """
        from app.task.model import Task

        task_list = Task.query.filter_by(project_id=self.id).all()
        task_count = len(task_list)

        if task_count == 0:
            return 0.0

        total_progress = sum(task.progress for task in task_list)

        return float(total_progress) / float(task_count)
