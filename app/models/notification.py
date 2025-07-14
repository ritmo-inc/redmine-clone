"""通知機能のモデル定義"""

from datetime import datetime
from typing import Any, Dict, Optional

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from app import db


class Notification(db.Model):
    """通知モデル

    タスクの更新やコメント追加時に関係者に送られる通知を管理します。
    """

    __tablename__ = "notifications"

    id = db.Column(Integer, primary_key=True)
    recipient_id = db.Column(Integer, ForeignKey("user.id"), nullable=False, index=True)
    sender_id = db.Column(Integer, ForeignKey("user.id"), nullable=True)
    task_id = db.Column(Integer, ForeignKey("task.id"), nullable=True)
    # task_created, task_updated, comment_added等
    type = db.Column(String(50), nullable=False)
    title = db.Column(String(200), nullable=False)
    message = db.Column(Text, nullable=True)
    is_read = db.Column(Boolean, default=False, nullable=False)
    created_at = db.Column(DateTime, default=datetime.utcnow, nullable=False)
    read_at = db.Column(DateTime, nullable=True)

    # リレーション
    recipient = relationship(
        "User", foreign_keys=[recipient_id], backref="received_notifications"
    )
    sender = relationship(
        "User", foreign_keys=[sender_id], backref="sent_notifications"
    )
    task = relationship("Task", backref="notifications")

    def __repr__(self) -> str:
        return f"<Notification {self.id}: {self.title}>"

    def to_dict(self) -> Dict[str, Any]:
        """辞書形式に変換"""
        return {
            "id": self.id,
            "recipient_id": self.recipient_id,
            "sender_id": self.sender_id,
            "task_id": self.task_id,
            "type": self.type,
            "title": self.title,
            "message": self.message,
            "is_read": self.is_read,
            "created_at": (self.created_at.isoformat() if self.created_at else None),
            "read_at": self.read_at.isoformat() if self.read_at else None,
            "sender_name": self.sender.display_name if self.sender else None,
            "task_title": self.task.title if self.task else None,
        }

    def mark_as_read(self) -> None:
        """既読にする"""
        self.is_read = True
        self.read_at = datetime.utcnow()
        db.session.commit()
