"""Task Template model for the application."""

from datetime import datetime
from typing import Dict, List, Optional

from sqlalchemy.orm import Mapped, mapped_column, relationship, validates

from app import db
from app.core.exceptions import ValidationError


class TaskTemplate(db.Model):
    """タスクテンプレートモデル"""

    __tablename__ = "task_template"

    id: Mapped[int] = mapped_column(db.Integer, primary_key=True)
    name: Mapped[str] = mapped_column(db.String(100), nullable=False, index=True)
    title: Mapped[str] = mapped_column(db.String(100), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(db.Text)
    estimated_hours: Mapped[Optional[float]] = mapped_column(db.Float)
    is_public: Mapped[bool] = mapped_column(db.Boolean, default=False)
    created_by: Mapped[int] = mapped_column(
        db.Integer, db.ForeignKey("user.id", ondelete="CASCADE"), nullable=False
    )
    project_id: Mapped[Optional[int]] = mapped_column(
        db.Integer, db.ForeignKey("project.id", ondelete="SET NULL")
    )
    created_at: Mapped[datetime] = mapped_column(db.DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    # Relationships
    creator = relationship("User", foreign_keys=[created_by])
    project = relationship("Project")

    def __repr__(self) -> str:
        return f"<TaskTemplate {self.id} {self.name}>"

    @validates("name")
    def validate_name(self, key: str, value: str) -> str:
        """テンプレート名の長さを検証する"""
        if len(value.strip()) == 0:
            raise ValidationError("テンプレート名は必須です")
        if len(value) > 100:
            raise ValidationError("テンプレート名は100文字以内で入力してください")
        return value

    @validates("title")
    def validate_title(self, key: str, value: str) -> str:
        """タイトルの長さを検証する"""
        if len(value.strip()) == 0:
            raise ValidationError("タイトルは必須です")
        if len(value) > 100:
            raise ValidationError("タイトルは100文字以内で入力してください")
        return value

    @validates("description")
    def validate_description(self, key: str, value: Optional[str]) -> Optional[str]:
        """説明の長さを検証する"""
        if value and len(value) > 1000:
            raise ValidationError("説明は1000文字以内で入力してください")
        return value

    @validates("estimated_hours")
    def validate_estimated_hours(
        self, key: str, value: Optional[float]
    ) -> Optional[float]:
        """見積もり時間を検証する"""
        if value is not None and value < 0:
            raise ValidationError("見積もり時間は0以上の値を入力してください")
        if value is not None and value > 1000:
            raise ValidationError("見積もり時間は1000時間以内で入力してください")
        return value

    def to_dict(self) -> Dict:
        """Convert template to dictionary"""
        return {
            "id": self.id,
            "name": self.name,
            "title": self.title,
            "description": self.description,
            "estimated_hours": self.estimated_hours,
            "is_public": self.is_public,
            "created_by": self.created_by,
            "project_id": self.project_id,
            "creator": self.creator.to_dict() if self.creator else None,
            "project": self.project.to_dict() if self.project else None,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }

    @staticmethod
    def get_user_templates(user_id: int) -> List["TaskTemplate"]:
        """ユーザーが作成したテンプレートを取得"""
        return (
            TaskTemplate.query.filter_by(created_by=user_id)
            .order_by(TaskTemplate.name)
            .all()
        )

    @staticmethod
    def get_public_templates() -> List["TaskTemplate"]:
        """公開テンプレートを取得"""
        return (
            TaskTemplate.query.filter_by(is_public=True)
            .order_by(TaskTemplate.name)
            .all()
        )

    @staticmethod
    def get_available_templates(user_id: int) -> List["TaskTemplate"]:
        """ユーザーが利用可能なテンプレートを取得（自分のテンプレート + 公開テンプレート）"""
        return (
            TaskTemplate.query.filter(
                db.or_(
                    TaskTemplate.created_by == user_id, TaskTemplate.is_public.is_(True)
                )
            )
            .order_by(TaskTemplate.name)
            .all()
        )


class WorkflowRule(db.Model):
    """ワークフロー自動化ルールモデル"""

    __tablename__ = "workflow_rule"

    id: Mapped[int] = mapped_column(db.Integer, primary_key=True)
    name: Mapped[str] = mapped_column(db.String(100), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(db.Text)

    # トリガー条件
    trigger_event: Mapped[str] = mapped_column(
        db.String(50), nullable=False
    )  # status_change, task_create, etc.
    trigger_from_status: Mapped[Optional[str]] = mapped_column(db.String(20))
    trigger_to_status: Mapped[Optional[str]] = mapped_column(db.String(20))

    # アクション
    action_type: Mapped[str] = mapped_column(
        db.String(50), nullable=False
    )  # assign_user, send_notification, etc.
    action_data: Mapped[Optional[str]] = mapped_column(
        db.Text
    )  # JSON形式でアクションのデータを保存

    # 条件
    project_id: Mapped[Optional[int]] = mapped_column(
        db.Integer, db.ForeignKey("project.id", ondelete="CASCADE")
    )
    is_active: Mapped[bool] = mapped_column(db.Boolean, default=True)

    created_by: Mapped[int] = mapped_column(
        db.Integer, db.ForeignKey("user.id", ondelete="CASCADE"), nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(db.DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    # リレーション
    project = relationship("Project", back_populates="workflow_rules")
    creator = relationship("User", foreign_keys=[created_by])

    def __repr__(self) -> str:
        return f"<WorkflowRule {self.name}>"

    @validates("trigger_event")
    def validate_trigger_event(self, key: str, trigger_event: str) -> str:
        valid_events = [
            "status_change",
            "task_create",
            "task_complete",
            "due_date_approach",
        ]
        if trigger_event not in valid_events:
            raise ValidationError(f"Invalid trigger event: {trigger_event}")
        return trigger_event

    @validates("action_type")
    def validate_action_type(self, key: str, action_type: str) -> str:
        valid_actions = [
            "assign_user",
            "send_notification",
            "change_status",
            "add_comment",
        ]
        if action_type not in valid_actions:
            raise ValidationError(f"Invalid action type: {action_type}")
        return action_type


class TemplateWorkflow(db.Model):
    """テンプレートワークフローモデル（複数タスクの一括作成）"""

    __tablename__ = "template_workflow"

    id: Mapped[int] = mapped_column(db.Integer, primary_key=True)
    name: Mapped[str] = mapped_column(db.String(100), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(db.Text)

    # ワークフロー設定
    template_data: Mapped[str] = mapped_column(
        db.Text, nullable=False
    )  # JSON形式でテンプレートリストを保存

    is_public: Mapped[bool] = mapped_column(db.Boolean, default=False)
    created_by: Mapped[int] = mapped_column(
        db.Integer, db.ForeignKey("user.id", ondelete="CASCADE"), nullable=False
    )
    project_id: Mapped[Optional[int]] = mapped_column(
        db.Integer, db.ForeignKey("project.id", ondelete="SET NULL")
    )

    created_at: Mapped[datetime] = mapped_column(db.DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    # リレーション
    project = relationship("Project")
    creator = relationship("User", foreign_keys=[created_by])

    def __repr__(self) -> str:
        return f"<TemplateWorkflow {self.name}>"

    def get_template_data(self) -> List[Dict]:
        """テンプレートデータをJSONから取得"""
        import json

        try:
            return json.loads(self.template_data)
        except (json.JSONDecodeError, TypeError):
            return []

    def set_template_data(self, data: List[Dict]) -> None:
        """テンプレートデータをJSONで保存"""
        import json

        self.template_data = json.dumps(data, ensure_ascii=False)
