"""
Day 13: コメントモデル

【解説】
このファイルでは、タスクに対するコメント機能を定義します。

コメント = タスクに対する「一言メモ」や「進捗報告」
例：「このタスク、明日までに完了予定です！」
"""

from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, Text
from sqlalchemy.orm import mapped_column, relationship

from app import db


class Comment(db.Model):  # type: ignore[name-defined]
    """コメントモデル - タスクに対するコメント"""

    # テーブル名
    __tablename__ = "comments"

    # === 基本情報 ===
    id = mapped_column(Integer, primary_key=True)
    content = mapped_column(Text, nullable=False, comment="コメント内容")

    # === 関連情報 ===
    task_id = mapped_column(
        Integer, ForeignKey("task.id"), nullable=False, comment="タスクID"
    )
    user_id = mapped_column(
        Integer, ForeignKey("user.id"), nullable=False, comment="投稿者ID"
    )

    # === 日時情報 ===
    created_at = mapped_column(
        DateTime, default=datetime.now, nullable=False, comment="作成日時"
    )
    updated_at = mapped_column(
        DateTime,
        default=datetime.now,
        onupdate=datetime.now,
        nullable=False,
        comment="更新日時",
    )

    # === リレーション ===
    task = relationship("Task", back_populates="comments")
    user = relationship("User", back_populates="comments")
    attachments = relationship("Attachment", back_populates="comment", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Comment {self.id}: {self.content[:30]}...>"

    @property
    def content_preview(self):
        """コメント内容のプレビュー（50文字まで）"""
        if len(self.content) <= 50:
            return self.content
        return self.content[:50] + "..."

    @property
    def is_recent(self):
        """最近のコメントかどうか（24時間以内）"""
        from datetime import timedelta

        return datetime.now() - self.created_at <= timedelta(hours=24)

    def can_edit(self, user):
        """編集権限があるかチェック"""
        # 投稿者本人または管理者のみ編集可能
        return self.user_id == user.id or user.is_admin

    def can_delete(self, user):
        """削除権限があるかチェック"""
        # 投稿者本人、タスク作成者、または管理者のみ削除可能
        return (
            self.user_id == user.id or self.task.created_by == user.id or user.is_admin
        )
