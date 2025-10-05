"""
添付ファイルモデル

コメントに添付された画像やファイルを管理
"""

import os
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import mapped_column, relationship

from app import db


class Attachment(db.Model):  # type: ignore[name-defined]
    """添付ファイルモデル - コメントに添付されたファイル"""

    # テーブル名
    __tablename__ = "attachments"

    # === 基本情報 ===
    id = mapped_column(Integer, primary_key=True)
    filename = mapped_column(String(255), nullable=False, comment="ファイル名")
    original_filename = mapped_column(String(255), nullable=False, comment="元のファイル名")
    content_type = mapped_column(String(100), nullable=False, comment="ファイルタイプ")
    file_size = mapped_column(Integer, nullable=False, comment="ファイルサイズ（バイト）")
    file_path = mapped_column(String(500), nullable=False, comment="ファイルパス")

    # === 関連情報 ===
    comment_id = mapped_column(
        Integer, ForeignKey("comments.id"), nullable=False, comment="コメントID"
    )
    user_id = mapped_column(
        Integer, ForeignKey("user.id"), nullable=False, comment="アップロード者ID"
    )

    # === 日時情報 ===
    created_at = mapped_column(
        DateTime, default=datetime.now, nullable=False, comment="アップロード日時"
    )

    # === リレーション ===
    comment = relationship("Comment", back_populates="attachments")
    user = relationship("User")

    def __repr__(self):
        return f"<Attachment {self.id}: {self.original_filename}>"

    @property
    def is_image(self):
        """画像ファイルかどうか"""
        image_types = ['image/jpeg', 'image/png', 'image/gif', 'image/webp']
        return self.content_type in image_types

    @property
    def file_size_mb(self):
        """ファイルサイズをMB単位で取得"""
        return round(self.file_size / (1024 * 1024), 2)

    @property
    def url(self):
        """ファイルのURLを取得"""
        from flask import url_for
        return url_for('static', filename=f'uploads/attachments/{self.filename}')

    def delete_file(self):
        """物理ファイルを削除"""
        try:
            if os.path.exists(self.file_path):
                os.remove(self.file_path)
                return True
        except Exception:
            pass
        return False