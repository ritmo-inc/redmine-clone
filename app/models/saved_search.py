"""Saved search model for advanced search functionality."""

import json
from datetime import datetime
from typing import Any, Dict

from sqlalchemy.orm import Mapped, mapped_column, relationship

from app import db


class SavedSearch(db.Model):
    """保存済み検索条件モデル"""

    __tablename__ = "saved_search"

    id: Mapped[int] = mapped_column(db.Integer, primary_key=True)

    name: Mapped[str] = mapped_column(db.String(100), nullable=False, comment="検索名")

    user_id: Mapped[int] = mapped_column(
        db.Integer,
        db.ForeignKey("user.id", ondelete="CASCADE"),
        nullable=False,
        comment="作成者ID",
    )

    conditions: Mapped[str] = mapped_column(
        db.Text, nullable=False, comment="検索条件（JSON形式）"
    )

    is_public: Mapped[bool] = mapped_column(
        db.Boolean, default=False, nullable=False, comment="公開フラグ"
    )

    use_count: Mapped[int] = mapped_column(
        db.Integer, default=0, nullable=False, comment="使用回数"
    )

    created_at: Mapped[datetime] = mapped_column(
        db.DateTime, nullable=False, default=datetime.utcnow, comment="作成日時"
    )

    updated_at: Mapped[datetime] = mapped_column(
        db.DateTime,
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        comment="更新日時",
    )

    # リレーションシップ
    user = relationship("User", backref=db.backref("saved_searches", lazy=True))

    def get_conditions(self) -> Dict[str, Any]:
        """検索条件をDict形式で取得"""
        try:
            result = json.loads(self.conditions)
            return result if isinstance(result, dict) else {}
        except (json.JSONDecodeError, TypeError):
            return {}

    def set_conditions(self, conditions: Dict[str, Any]) -> None:
        """検索条件をJSON形式で保存"""
        self.conditions = json.dumps(conditions, ensure_ascii=False)

    def increment_use_count(self) -> None:
        """使用回数を増加"""
        self.use_count += 1
        db.session.commit()

    def __repr__(self) -> str:
        return f"<SavedSearch {self.name}: {self.user.name}>"
