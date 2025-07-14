"""Attachment model for file uploads."""

from datetime import datetime
from typing import Optional

from sqlalchemy.orm import Mapped, mapped_column, relationship

from app import db


class Attachment(db.Model):  # type: ignore
    """添付ファイルモデル"""

    __tablename__ = "attachment"

    id: Mapped[int] = mapped_column(db.Integer, primary_key=True)
    filename: Mapped[str] = mapped_column(db.String(255), nullable=False)
    original_filename: Mapped[str] = mapped_column(db.String(255), nullable=False)
    file_path: Mapped[str] = mapped_column(db.String(500), nullable=False)
    file_size: Mapped[int] = mapped_column(db.Integer, nullable=False)
    content_type: Mapped[str] = mapped_column(db.String(100), nullable=False)

    # リレーションシップ
    task_id: Mapped[Optional[int]] = mapped_column(
        db.Integer, db.ForeignKey("task.id", ondelete="CASCADE")
    )
    comment_id: Mapped[Optional[int]] = mapped_column(
        db.Integer, db.ForeignKey("task_comment.id", ondelete="CASCADE")
    )
    uploaded_by: Mapped[int] = mapped_column(
        db.Integer, db.ForeignKey("user.id"), nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(db.DateTime, default=datetime.utcnow)

    # リレーションシップ
    user = relationship("User", backref="attachments")
    task = relationship("Task", backref="attachments")
    comment = relationship("TaskComment", backref="attachments")

    def __repr__(self) -> str:
        return f"<Attachment {self.original_filename}>"

    @property
    def file_size_human(self) -> str:
        """ファイルサイズを人間が読める形式で返す"""
        if self.file_size < 1024:
            return f"{self.file_size} B"
        elif self.file_size < 1024 * 1024:
            return f"{self.file_size / 1024:.1f} KB"
        else:
            return f"{self.file_size / (1024 * 1024):.1f} MB"
