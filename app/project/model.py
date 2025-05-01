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
    from app.user.model import User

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


class ProjectStatus(Enum):
    ACTIVE = "active"
    COMPLETED = "completed"

    @property
    def label(self) -> str:
        labels: Dict[ProjectStatus, str] = {
            ProjectStatus.ACTIVE: "進行中",
            ProjectStatus.COMPLETED: "完了",
        }
        return labels[self]

    @classmethod
    def choices(cls) -> List[tuple]:
        return [(status.value, status.label) for status in cls]


class Project(db.Model):
    """プロジェクトモデル"""

    __tablename__ = "project"

    id: Mapped[int] = mapped_column(db.Integer, primary_key=True)
    title: Mapped[str] = mapped_column(db.String(100), nullable=False, index=True)
    description: Mapped[Optional[str]] = mapped_column(db.Text)
    status: Mapped[str] = mapped_column(
        db.String(20), default=ProjectStatus.ACTIVE.value
    )
    start_date: Mapped[Optional[datetime]] = mapped_column(
        db.DateTime, nullable=True
    )  # 開始日
    end_date: Mapped[Optional[datetime]] = mapped_column(
        db.DateTime, nullable=True
    )  # 終了日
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
        if not title or len(title.strip()) == 0:
            raise ValidationError("タイトルは必須です")
        if len(title) > 100:
            raise ValidationError("タイトルは100文字以内で入力してください")
        return title.strip()

    @validates("status")
    def validate_status(self, key: str, status: str) -> str:
        if status not in [s.value for s in ProjectStatus]:
            raise ValidationError("無効なステータスです")
        return status

    def __repr__(self) -> str:
        return f"Project('{self.title}')"

    @hybrid_property
    def is_active(self) -> bool:
        return bool(self.status == ProjectStatus.ACTIVE.value)

    @hybrid_property
    def is_completed(self) -> bool:
        return bool(self.status == ProjectStatus.COMPLETED.value)

    def get_progress(self) -> float:
        """プロジェクトの進捗率を計算
        タスクの優先度に基づいて重み付けされた進捗率を計算します。
        高優先度のタスクはより大きな重みを持ちます。

        Returns:
            float: 進捗率（パーセンテージ）
        """
        # 循環インポートを避けるため、関数内でインポート
        from app.task.model import Task, TaskPriority

        # プロジェクトに関連するタスクを直接クエリで取得
        task_list = Task.query.filter_by(project_id=self.id).all()

        if not task_list:
            return 0.0

        priority_weights = {
            0: 1,  # デフォルト優先度
            TaskPriority.LOW.value: 1,
            TaskPriority.MEDIUM.value: 2,
            TaskPriority.HIGH.value: 3,
        }

        total_weighted_progress = 0
        total_weight = 0

        for task in task_list:
            weight = priority_weights.get(task.priority, 1)
            total_weighted_progress += task.progress * weight
            total_weight += weight

        if total_weight == 0:
            return 0.0

        return total_weighted_progress / total_weight

    def is_accessible_by(self, user: "User") -> bool:
        """ユーザーがプロジェクトにアクセスできるかどうかを判定
        Args:
            user: アクセスを確認するユーザー
        Returns:
            bool: アクセス可能な場合はTrue
        """
        # 管理者は全てのプロジェクトにアクセス可能
        if user.is_admin:
            return True

        # プロジェクト作成者はアクセス可能
        if self.created_by == user.id:
            return True

        # プロジェクトメンバーはアクセス可能
        if self.is_member(user):
            return True

        # それ以外のユーザーはアクセス不可
        return False

    def is_member(self, user: "User") -> bool:
        """ユーザーがプロジェクトのメンバーかどうかを判定
        Args:
            user: 確認するユーザー
        Returns:
            bool: メンバーの場合はTrue
        """
        return self.members.filter_by(id=user.id).first() is not None

    def has_write_permission(self, user: "User") -> bool:
        """ユーザーがプロジェクトに対して書き込み権限を持っているかどうかを判定
        Args:
            user: 権限を確認するユーザー
        Returns:
            bool: 書き込み権限がある場合はTrue
        """
        # 管理者は全てのプロジェクトに書き込み可能
        if user.is_admin:
            return True

        # プロジェクト作成者は書き込み可能
        if self.created_by == user.id:
            return True

        # プロジェクトメンバーは書き込み可能
        if self.is_member(user):
            return True

        # それ以外のユーザーは書き込み不可
        return False
