# -*- coding: utf-8 -*-
"""
プロジェクトモデル - 初心者向けシンプル実装
データベースのprojectテーブルの構造を定義
"""

from datetime import datetime

from app import db

# プロジェクトメンバーシップの中間テーブル
# プロジェクトとユーザーの多対多の関係を表現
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
        primary_key=True
    ),
    db.Column("created_at", db.DateTime, default=datetime.utcnow),
)


class Project(db.Model):
    """
    プロジェクトモデル
    プロジェクトの基本情報を管理するテーブル
    """

    __tablename__ = "project"

    # 基本フィールド
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False, index=True)
    description = db.Column(db.Text)
    status = db.Column(db.String(20), default="active")
    
    # 日時フィールド
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow
    )
    
    # 外部キー
    created_by = db.Column(
        db.Integer,
        db.ForeignKey("user.id", ondelete="SET NULL")
    )

    # リレーションシップ（関連テーブルとの関係）
    creator = db.relationship(
        "User",
        foreign_keys=[created_by],
        backref="created_projects"
    )
    
    # プロジェクトメンバー（多対多の関係）
    members = db.relationship(
        "User",
        secondary=project_members,
        lazy="subquery",
        backref=db.backref("projects", lazy=True),
    )
    
    # プロジェクトのタスク（一対多の関係）
    tasks = db.relationship(
        "Task",
        back_populates="project",
        lazy=True,
        cascade="all, delete-orphan"
    )

    def __repr__(self):
        """オブジェクトの文字列表現"""
        return f"<Project {self.title}>"

    def to_dict(self):
        """
        プロジェクト情報を辞書形式で返す
        JSONレスポンス等で使用
        """
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "status": self.status,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "created_by": self.created_by,
        }

    def get_task_counts(self):
        """
        プロジェクトのタスク数の統計を取得
        ダッシュボード等で使用
        """
        all_tasks = len(self.tasks)
        completed_tasks = len([task for task in self.tasks if task.status == "done"])
        in_progress_tasks = len([
            task for task in self.tasks if task.status == "in_progress"
        ])

        return {
            "total": all_tasks,
            "completed": completed_tasks,
            "in_progress": in_progress_tasks,
            "completion_rate": (
                round((completed_tasks / all_tasks) * 100, 1) 
                if all_tasks > 0 else 0
            )
        }

    def can_user_access(self, user):
        """
        ユーザーがこのプロジェクトにアクセスできるかチェック
        """
        if not user:
            return False
        
        # 管理者は全プロジェクトにアクセス可能
        if user.is_admin:
            return True
        
        # プロジェクト作成者はアクセス可能
        if self.created_by == user.id:
            return True
        
        # プロジェクトメンバーはアクセス可能
        for member in self.members:
            if member.id == user.id:
                return True
        
        return False

    def add_member(self, user):
        """
        プロジェクトにメンバーを追加
        """
        if user not in self.members:
            self.members.append(user)
            return True
        return False

    def remove_member(self, user):
        """
        プロジェクトからメンバーを削除
        """
        if user in self.members:
            self.members.remove(user)
            return True
        return False
