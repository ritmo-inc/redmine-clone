from datetime import datetime
from typing import Optional

from flask_login import UserMixin
from sqlalchemy.orm import Mapped, mapped_column, relationship
from werkzeug.security import check_password_hash, generate_password_hash

from app import db, login_manager


@login_manager.user_loader
def load_user(user_id: str) -> Optional["User"]:
    """ユーザーをロードする関数"""
    return db.session.get(User, int(user_id))


class User(UserMixin, db.Model):
    __tablename__ = "user"

    id: Mapped[int] = mapped_column(db.Integer, primary_key=True)
    name: Mapped[str] = mapped_column(db.String(120), unique=True, nullable=False)
    email: Mapped[str] = mapped_column(db.String(120), unique=True, nullable=False)
    password: Mapped[str] = mapped_column(db.String(255), nullable=False)
    display_name: Mapped[Optional[str]] = mapped_column(db.String(120), nullable=True)
    role_id: Mapped[int] = mapped_column(db.Integer, default=0)
    run_task_id: Mapped[Optional[int]] = mapped_column(
        db.Integer, db.ForeignKey("task.id", ondelete="SET NULL"), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        db.DateTime, nullable=False, default=datetime.utcnow
    )
    updated_at: Mapped[datetime] = mapped_column(
        db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    # リレーションシップ
    tasks = relationship("Task", foreign_keys="Task.user_id", back_populates="user")

    @property
    def is_admin(self) -> bool:
        """管理者かどうかを判定するプロパティ"""
        return self.role_id == 1

    @property
    def is_active(self) -> bool:
        """アクティブなユーザーかどうかを判定するプロパティ"""
        return True
        
    def has_permission(self, permission: str) -> bool:
        """ユーザーが指定された権限を持っているかどうかを判定する
        
        Args:
            permission (str): 確認する権限
            
        Returns:
            bool: 権限を持っている場合はTrue、そうでない場合はFalse
        """
        if self.is_admin:
            return True
            
        if permission == "user:view":
            return True
        elif permission == "project:view":
            return True
        elif permission == "task:view":
            return True
        elif permission == "task:create":
            return True
        
        return False

    def set_password(self, password: str) -> None:
        """パスワードをハッシュ化して設定"""
        self.password = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        """パスワードが正しいかチェック"""
        return check_password_hash(self.password, password)

    def __repr__(self) -> str:
        return f"User('{self.name}', '{self.email}')"

    def to_dict(self) -> dict:
        """Convert user to dictionary for API responses"""
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "display_name": self.display_name,
            "role_id": self.role_id,
            "run_task_id": self.run_task_id,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }
