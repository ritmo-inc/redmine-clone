# -*- coding: utf-8 -*-
"""
プロジェクトモデル - シンプル実装
データベースのテーブル構造を定義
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


class Project(db.Model):  # type: ignore[name-defined]
    """
    プロジェクトモデル
    プロジェクトの基本情報を管理するテーブル
    """

    __tablename__ = "project"

    # 基本フィールド
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, index=True)
    description = db.Column(db.Text)
    status = db.Column(db.String(20), default="not_started")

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
        """プロジェクトの進捗率を計算（簡易版）"""
        try:
            # 基本的な進捗計算（教材向けシンプル版）
            from app.models.task import Task

            total_tasks = Task.query.filter_by(project_id=self.id).count()
            if total_tasks == 0:
                return 0

            done_tasks = Task.query.filter_by(
                project_id=self.id, status="done"
            ).count()

            return int((done_tasks / total_tasks) * 100)
        except Exception:
            return 0

    @property
    def status_label(self):
        """ステータスの日本語ラベルを返す"""
        status_labels = {
            "not_started": "未対応",
            "active": "アクティブ",
            "done": "完了",
            "completed": "完了",
            "archived": "アーカイブ済み",
            "on_hold": "保留中",
        }
        return status_labels.get(self.status, self.status)

    @property
    def is_active(self):
        """プロジェクトがアクティブかどうか"""
        return self.status == "active"

    def add_member(self, user):
        """メンバーを追加（教材向けシンプル版）"""
        try:
            if user not in self.members:
                self.members.append(user)
        except Exception:
            pass

    def remove_member(self, user):
        """メンバーを削除（教材向けシンプル版）"""
        try:
            if user in self.members:
                self.members.remove(user)
        except Exception:
            pass

    def is_member(self, user):
        """ユーザーがメンバーかどうかをチェック（教材向けシンプル版）"""
        try:
            return user in self.members
        except Exception:
            return False

    @classmethod
    def get_by_status(cls, status):
        """指定されたステータスのプロジェクトを取得"""
        return cls.query.filter_by(status=status).all()

    @classmethod
    def get_active_projects(cls):
        """アクティブなプロジェクトを取得"""
        return cls.get_by_status("active")

    @classmethod
    def get_user_projects(cls, user_id):
        """ユーザーが参加しているプロジェクトを取得"""
        return (
            cls.query.join(project_members)
            .filter(project_members.c.user_id == user_id)
            .all()
        )

    def update_status(self, new_status):
        """ステータスを更新"""
        valid_statuses = ["not_started", "active", "done", "archived", "on_hold"]
        if new_status in valid_statuses:
            self.status = new_status
            self.updated_at = datetime.utcnow()
        else:
            raise ValueError(f"Invalid status: {new_status}")

    def archive(self):
        """プロジェクトをアーカイブ"""
        self.update_status("archived")

    def complete(self):
        """プロジェクトを完了"""
        self.update_status("done")

    def start(self):
        """プロジェクトを開始（未対応→進行中）"""
        self.update_status("active")

    def reactivate(self):
        """プロジェクトを再アクティブ化"""
        self.update_status("active")
