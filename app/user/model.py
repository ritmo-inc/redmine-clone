from datetime import datetime

from flask_login import UserMixin
from werkzeug.security import check_password_hash, generate_password_hash

from app import db, login_manager

# プロジェクトメンバーの中間テーブル
project_members = db.Table(
    "project_members",
    db.Column("user_id", db.Integer, db.ForeignKey("user.id"), primary_key=True),
    db.Column("project_id", db.Integer, db.ForeignKey("project.id"), primary_key=True),
    db.Column("joined_at", db.DateTime, default=datetime.utcnow),
)


@login_manager.user_loader
def load_user(user_id: int) -> "User":
    user = User.query.get(int(user_id))
    if user is None:
        raise ValueError(f"User with id {user_id} not found")
    return user


class User(db.Model, UserMixin):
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
        "Task",
        foreign_keys="Task.user_id",
        lazy=True,
        back_populates="assignee"
    )
    created_tasks = db.relationship(
        "Task",
        foreign_keys="Task.created_by",
        lazy=True,
        back_populates="creator"
    )
    projects = db.relationship(
        "Project",
        secondary=project_members,
        backref=db.backref("members", lazy="dynamic"),
    )
    activities = db.relationship(
        "Activity", backref="user", lazy=True, order_by="desc(Activity.created_at)"
    )

    def set_password(self, password):
        """パスワードをハッシュ化して設定"""
        self.password = generate_password_hash(password)

    def check_password(self, password):
        """パスワードが正しいかチェック"""
        return check_password_hash(self.password, password)

    def has_permission(self, permission):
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

    def can_edit_project(self, project):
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

    @property
    def tasks(self):
        """全てのタスク一覧"""
        return self.assigned_tasks

    @property
    def active_tasks(self):
        """未完了のタスク一覧"""
        return [task for task in self.assigned_tasks if not task.is_completed]

    @property
    def completed_tasks(self):
        """完了済みのタスク一覧"""
        return [task for task in self.assigned_tasks if task.is_completed]

    @property
    def recent_activities(self):
        return self.activities[:10]  # 最新の10件の活動を返す

    def __repr__(self):
        return f"User('{self.name}', '{self.email}')"


class Activity(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    action_type = db.Column(
        db.String(50), nullable=False
    )  # 'task_created', 'task_completed' など
    description = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    def __repr__(self):
        return f"Activity('{self.action_type}', '{self.description}')"
