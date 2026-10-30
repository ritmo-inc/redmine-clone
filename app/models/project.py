# -*- coding: utf-8 -*-
"""
プロジェクトモデル - シンプル実装
データベースのテーブル構造を定義
"""

from datetime import datetime

from app import Base, db

# プロジェクトメンバーシップの中間テーブル
# プロジェクトとユーザーの多対多の関係を表現
project_members = db.Table(
    "project_members",
    db.Column(
        "project_id",
        db.Integer,
        db.ForeignKey("project.id", ondelete="CASCADE", use_alter=True),
        primary_key=True,
    ),
    db.Column(
        "user_id",
        db.Integer,
        db.ForeignKey("user.id", ondelete="CASCADE", use_alter=True),
        primary_key=True,
    ),
    db.Column("created_at", db.DateTime, default=datetime.utcnow),
)


class Project(Base):
    """
    プロジェクトモデル
    プロジェクトの基本情報を管理するテーブル
    """

    __tablename__ = "project"

    # 基本フィールド
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, index=True)
    description = db.Column(db.Text)
    status = db.Column(db.String(20), default="active")

    # 日時フィールド
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(
        db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    # 外部キー
    created_by = db.Column(db.Integer, db.ForeignKey("user.id", ondelete="SET NULL"))

    # リレーションシップ（関連テーブルとの関係）
    creator = db.relationship(
        "User",
        foreign_keys=[created_by],
        back_populates="created_projects",
    )

    # プロジェクトメンバー（多対多の関係）
    members = db.relationship(
        "User",
        secondary=project_members,
        lazy="subquery",
        back_populates="member_projects",
    )

    # プロジェクトのタスク（一対多の関係）
    tasks = db.relationship("Task", back_populates="project", lazy=True)

    def __repr__(self):
        """オブジェクトの文字列表現"""
        return f"<Project {self.name}>"

    def to_dict(self):
        """
        プロジェクト情報を辞書形式で返す
        JSONレスポンス等で使用
        """
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "status": self.status,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "created_by": self.created_by,
        }

    @property
    def progress(self):
        """プロジェクトの進捗率（完了したタスクの割合、0〜100）"""
        total_tasks = len(self.tasks)
        if total_tasks == 0:
            return 0
        done_tasks = len([task for task in self.tasks if task.status == "done"])
        return int((done_tasks / total_tasks) * 100)

    @property
    def is_active(self):
        """プロジェクトがアクティブかどうか"""
        return self.status == "active"

    def add_member(self, user):
        """メンバーを追加する（既にメンバーなら何もしない）"""
        if user not in self.members:
            self.members.append(user)

    def remove_member(self, user):
        """メンバーから外す（メンバーでなければ何もしない）"""
        if user in self.members:
            self.members.remove(user)

    def is_member(self, user):
        """ユーザーがメンバーかどうか"""
        return user in self.members
