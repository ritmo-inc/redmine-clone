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
    TimeField,
)
from wtforms.validators import (
    DataRequired,
    Length,
    NumberRange,
    Optional,
    ValidationError,
)

from app.models.project import Project
from app.models.task import TaskStatus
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
            (TaskStatus.TODO.value, "未対応"),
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
            (u.id, u.name) for u in User.query.order_by(User.name).all()
        ]

    def validate_due_at(self, due_at: DateTimeLocalField) -> None:
        """期限日のバリデーション"""
        if due_at.data and due_at.data < date.today():
            raise ValidationError("期限は現在日付より後に設定してください")


class TimeTrackingForm(FlaskForm):
    """作業時間記録フォーム"""

    hours = FloatField(
        "作業時間（時間）",
        validators=[
            DataRequired(message="作業時間は必須です"),
            NumberRange(
                min=0.1, max=24, message="作業時間は0.1〜24時間の範囲で入力してください"
            ),
        ],
        render_kw={"placeholder": "例: 2.5", "step": "0.1", "min": "0.1", "max": "24"},
    )
    description = TextAreaField(
        "作業内容",
        validators=[
            Optional(),
            Length(max=500, message="作業内容は500文字以内で入力してください"),
        ],
        render_kw={"rows": 3, "placeholder": "何をしたかを簡単に記録してください"},
    )
    submit = SubmitField("作業時間を記録")


class QuickTimeForm(FlaskForm):
    """クイック作業時間記録フォーム（よく使う時間での簡単入力）"""

    quick_time = SelectField(
        "時間を選択",
        choices=[
            ("0.5", "30分"),
            ("1.0", "1時間"),
            ("1.5", "1時間30分"),
            ("2.0", "2時間"),
            ("3.0", "3時間"),
            ("4.0", "4時間"),
            ("8.0", "8時間"),
        ],
        validators=[DataRequired(message="時間を選択してください")],
    )
    submit = SubmitField("記録")
