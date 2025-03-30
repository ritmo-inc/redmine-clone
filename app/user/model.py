from datetime import datetime
from typing import Any, List, TypeVar

from flask_login import UserMixin
from werkzeug.security import check_password_hash, generate_password_hash

from app import db, login_manager

# 型変数を定義
T = TypeVar("T")


@login_manager.user_loader  # type: ignore[no-untyped-def]
def load_user(user_id: int) -> "User | None":
    """ユーザーID からユーザーを検索するローダー関数"""
    user: "User | None" = User.query.get(int(user_id))
    return user


class User(UserMixin, db.Model):  # type: ignore[name-defined]
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)  # 長さを255に変更
    department = db.Column(db.String(120), nullable=True)  # 部署フィールドを追加
    is_admin = db.Column(db.Boolean, default=False)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(
        db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    # リレーションシップ
    assigned_tasks = db.relationship(
        "Task", foreign_keys="Task.user_id", lazy=True, back_populates="assignee"
    )
    created_tasks = db.relationship(
        "Task", foreign_keys="Task.created_by", lazy=True, back_populates="creator"
    )
    # プロジェクトメンバーシップリレーションシップは project/model.py で定義されています
    activities = db.relationship(
        "Activity", backref="user", lazy=True, order_by="desc(Activity.created_at)"
    )

    def set_password(self, password: str) -> None:
        """パスワードをハッシュ化して設定"""
        self.password = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        """パスワードが正しいかチェック"""
        return check_password_hash(self.password, password)

    def has_permission(self, permission: str) -> bool:
        """ユーザーが指定された権限を持っているかチェック

        Args:
            permission (str): チェックする権限名

        Returns:
            bool: 権限を持っている場合はTrue、そうでない場合はFalse
        """
        # 管理者は全ての権限を持つ
        if self.is_admin:
            return True

        # 一般的な権限チェック
        # 現時点では管理者以外の権限は制限する
        return False

    def can_edit_project(self, project: Any) -> bool:
        """ユーザーが指定されたプロジェクトを編集できるかチェック

        Args:
            project: 編集権限をチェックするプロジェクト

        Returns:
            bool: 編集権限がある場合はTrue
        """
        # 管理者は全てのプロジェクトを編集可能
        if self.is_admin:
            return True

        # プロジェクト作成者は編集可能
        if project.created_by == self.id:
            return True

        # それ以外のユーザーは編集不可
        return False

    def can_delete_project(self, project: Any) -> bool:
        """ユーザーが指定されたプロジェクトを削除できるかチェック

        Args:
            project: 削除権限をチェックするプロジェクト

        Returns:
            bool: 削除権限がある場合はTrue
        """
        # 管理者は全てのプロジェクトを削除可能
        if self.is_admin:
            return True

        # プロジェクト作成者は削除可能
        if project.created_by == self.id:
            return True

        # それ以外のユーザーは削除不可
        return False

    @property
    def tasks(self) -> List[Any]:
        """全てのタスク一覧"""
        try:
            return list(self.assigned_tasks)  # type: ignore
        except (TypeError, AttributeError):
            return []

    @property
    def active_tasks(self) -> List[Any]:
        """未完了のタスク一覧"""
        try:
            tasks = list(self.assigned_tasks)  # type: ignore
            return [task for task in tasks if not task.is_completed]
        except (TypeError, AttributeError):
            return []

    @property
    def completed_tasks(self) -> List[Any]:
        """完了済みのタスク一覧"""
        try:
            tasks = list(self.assigned_tasks)  # type: ignore
            return [task for task in tasks if task.is_completed]
        except (TypeError, AttributeError):
            return []

    @property
    def recent_activities(self) -> List[Any]:
        """最新の10件の活動を返す"""
        try:
            activities = list(self.activities)  # type: ignore
            return activities[:10] if len(activities) >= 10 else activities
        except (TypeError, AttributeError, IndexError):
            return []

    def __repr__(self) -> str:
        return f"User('{self.name}', '{self.email}')"


class Activity(db.Model):  # type: ignore[name-defined]
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    action_type = db.Column(
        db.String(50), nullable=False
    )  # 'task_created', 'task_completed' など
    description = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    def __repr__(self) -> str:
        return f"Activity('{self.action_type}', '{self.description}')"
