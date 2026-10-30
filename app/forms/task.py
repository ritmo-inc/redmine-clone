"""タスク関連のフォーム"""

from datetime import date
from typing import Any

from flask_wtf import FlaskForm
from wtforms import (
    DateTimeLocalField,
    FloatField,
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
from wtforms.widgets import TextArea

from app import db
from app.models.project import Project
from app.models.task import TaskPriority, TaskStatus
from app.models.user import User


class TaskForm(FlaskForm):
    """タスクの作成・編集フォーム"""

    title = StringField(
        "タイトル",
        validators=[
            DataRequired(message="タイトルは必須です。"),
            Length(max=100, message="100文字以内で入力してください。"),
        ],
    )
    description = TextAreaField("説明", widget=TextArea())
    project_id = SelectField("プロジェクト", coerce=int, validators=[DataRequired()])
    assignee_id = SelectField("担当者", coerce=int, validators=[Optional()])
    status_id = SelectField(
        "ステータス",
        coerce=str,
        choices=[
            (TaskStatus.TODO.value, "未対応"),
            (TaskStatus.IN_PROGRESS.value, "進行中"),
            (TaskStatus.DONE.value, "完了"),
        ],
        validators=[DataRequired(message="ステータスは必須です")],
    )
    priority = SelectField(
        "優先度",
        coerce=int,
        choices=[
            (TaskPriority.LOW.value, "低"),
            (TaskPriority.MEDIUM.value, "中"),
            (TaskPriority.HIGH.value, "高"),
        ],
        validators=[DataRequired(message="優先度は必須です")],
        default=TaskPriority.MEDIUM.value,
    )
    due_date = DateTimeLocalField(
        "期限", format="%Y-%m-%dT%H:%M", validators=[Optional()]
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
        self.project_id.choices = [(0, "プロジェクトを選択")] + [
            (p.id, p.name)
            for p in db.session.execute(
                db.select(Project).order_by(Project.name)
            ).scalars()
        ]

        # ユーザーの選択肢を設定
        self.assignee_id.choices = [(0, "担当者を選択")] + [
            (u.id, u.name or u.email)
            for u in db.session.execute(db.select(User).order_by(User.name)).scalars()
        ]

    def validate_due_date(self, due_date: DateTimeLocalField) -> None:
        """期限日のバリデーション"""
        if due_date.data and due_date.data.date() < date.today():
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
