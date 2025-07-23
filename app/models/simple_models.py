"""
Day 2-5: 段階的に育てるメモ・ユーザー・タスクモデル
初心者が理解しやすいように、シンプルから始めて段階的に機能を追加
"""

from datetime import datetime

from sqlalchemy.orm import Mapped, mapped_column

from app import db


class SimpleNote(db.Model):
    """
    Day 2: 📝 自分だけのメモ帳

    最初は本当にシンプルなメモから始めます
    ユーザー機能もプロジェクト機能もまだありません
    """

    __tablename__ = "simple_notes"

    id: Mapped[int] = mapped_column(db.Integer, primary_key=True)
    title: Mapped[str] = mapped_column(
        db.String(100), nullable=False, default="無題のメモ"
    )
    content: Mapped[str | None] = mapped_column(db.Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(db.DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    # Day 3で追加予定: ユーザーとの関連
    # user_id = mapped_column(db.Integer, db.ForeignKey('users.id'), nullable=True)

    def __repr__(self):
        return f"<SimpleNote {self.title}>"

    @property
    def short_content(self):
        """表示用の短縮されたコンテンツ"""
        if not self.content:
            return "（内容なし）"
        return self.content[:50] + "..." if len(self.content) > 50 else self.content

    @property
    def created_at_formatted(self):
        """日本語の日付表示"""
        return self.created_at.strftime("%Y年%m月%d日 %H:%M")


class SimpleTodo(db.Model):
    """
    Day 5: ✅ 初めての To-Do リスト

    メモの次は、チェックできるTo-Doリストを作ります
    """

    __tablename__ = "simple_todos"

    id: Mapped[int] = mapped_column(db.Integer, primary_key=True)
    text: Mapped[str] = mapped_column(db.String(200), nullable=False)
    is_completed: Mapped[bool] = mapped_column(
        db.Boolean, default=False, nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(db.DateTime, default=datetime.utcnow)
    completed_at: Mapped[datetime | None] = mapped_column(db.DateTime, nullable=True)

    # Day 6で追加予定: 優先度や期限
    # priority = mapped_column(db.String(20), default="normal")
    # due_date = mapped_column(db.Date, nullable=True)

    def __repr__(self):
        return f"<SimpleTodo {self.text[:20]}...>"

    @property
    def status_icon(self):
        """表示用のアイコン"""
        return "✅" if self.is_completed else "⭕"

    @property
    def status_text(self):
        """状態テキスト"""
        return "完了" if self.is_completed else "未完了"

    def mark_complete(self):
        """完了マークをつける"""
        self.is_completed = True
        self.completed_at = datetime.utcnow()

    def mark_incomplete(self):
        """未完了に戻す"""
        self.is_completed = False
        self.completed_at = None
