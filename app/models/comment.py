from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, Text
from sqlalchemy.orm import mapped_column, relationship

from app import Base


class Comment(Base):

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
        DateTime, default=datetime.utcnow, nullable=False, comment="作成日時"
    )
    updated_at = mapped_column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False,
        comment="更新日時",
    )

    # === リレーション ===
    task = relationship("Task", back_populates="comments")
    user = relationship("User", back_populates="comments")

    def __repr__(self):
        return f"<Comment {self.id}: {self.content[:30]}...>"

    def can_edit(self, user):
        # 投稿者本人または管理者のみ編集可能
        return self.user_id == user.id or user.is_admin

    def can_delete(self, user):
        # 投稿者本人、タスク作成者、または管理者のみ削除可能
        return (
            self.user_id == user.id or self.task.created_by == user.id or user.is_admin
        )
