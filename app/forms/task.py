"""タスク関連のフォーム"""

from datetime import date
from typing import Any

from flask_wtf import FlaskForm
from wtforms import (
    DateTimeLocalField,
    FloatField,
    IntegerField,
    SelectField,
    StringField,
    SubmitField,
    TextAreaField,
)
from wtforms.validators import (
    DataRequired,
    Length,
    NumberRange,
    Optional,
    ValidationError,
)

from app.models.project import Project
from app.models.task import TaskPriority, TaskStatus
from app.models.user import User


class TaskForm(FlaskForm):
    """タスク作成・編集フォーム"""

    title = StringField(
        "タイトル",
        validators=[
            DataRequired(message="タイトルは必須です"),
            Length(max=100, message="タイトルは100文字以内で入力してください"),
        ],
        render_kw={"placeholder": "タスクのタイトルを入力してください"},
    )
    description = TextAreaField(
        "詳細",
        validators=[
            Optional(),
            Length(max=1000, message="内容は1000文字以内で入力してください"),
        ],
        render_kw={"rows": 4, "placeholder": "タスクの詳細を入力してください"},
    )
    status_id = SelectField(
        "ステータス",
        choices=[
            (TaskStatus.TODO.value, "未着手"),
            (TaskStatus.IN_PROGRESS.value, "進行中"),
            (TaskStatus.DONE.value, "完了"),
        ],
        validators=[DataRequired(message="ステータスは必須です")],
    )
    priority = IntegerField(
        "優先度",
        validators=[Optional(), NumberRange(min=0, max=2)],
        default=1,
    )
    due_at = DateTimeLocalField(
        "期日",
        validators=[Optional()],
        format="%Y-%m-%dT%H:%M",
    )
    project_id = SelectField(
        "プロジェクト",
        coerce=int,
        validators=[Optional()],
        choices=[],
    )
    assignee_id = SelectField(
        "担当者",
        coerce=int,
        validators=[Optional()],
        choices=[],
    )
    time = FloatField(
        "作業時間（時間）",
        validators=[
            Optional(),
            NumberRange(min=0, message="作業時間は0以上の値を入力してください"),
        ],
    )
    submit = SubmitField("保存")

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)

        # プロジェクトの選択肢を設定
        self.project_id.choices = [(0, "選択してください")] + [  # type: ignore
            (p.id, p.title) for p in Project.query.order_by(Project.title).all()
        ]

        # ユーザーの選択肢を設定
        self.assignee_id.choices = [(0, "選択してください")] + [  # type: ignore
            (u.id, u.display_name) for u in User.query.order_by(User.display_name).all()
        ]

    def validate_due_at(self, due_at: DateTimeLocalField) -> None:
        """期限日のバリデーション"""
        if due_at.data and due_at.data < date.today():
            raise ValidationError("期限は現在日付より後に設定してください")
