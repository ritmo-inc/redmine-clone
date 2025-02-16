from datetime import datetime

from flask_wtf import FlaskForm
from wtforms import (
    DateTimeField,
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

from app.task.model import Task


class TaskForm(FlaskForm):
    title = StringField(
        "タイトル",
        validators=[
            DataRequired(message="タイトルは必須です"),
            Length(min=1, max=128, message="タイトルは1〜128文字で入力してください"),
        ],
    )

    content = TextAreaField(
        "内容",
        validators=[
            Optional(),
            Length(max=2000, message="内容は2000文字以内で入力してください"),
        ],
    )

    status_id = SelectField(
        "ステータス",
        choices=Task.STATUS_CHOICES,
        coerce=int,
        validators=[DataRequired(message="ステータスを選択してください")],
    )

    priority_id = SelectField(
        "優先度",
        choices=Task.PRIORITY_CHOICES,
        coerce=int,
        validators=[DataRequired(message="優先度を選択してください")],
    )

    due_at = DateTimeField("期限", format="%Y-%m-%d", validators=[Optional()])

    project_id = SelectField("プロジェクト", coerce=int, validators=[Optional()])

    user_id = SelectField(
        "担当者",
        coerce=int,
        validators=[DataRequired(message="担当者を選択してください")],
    )

    time = IntegerField(
        "作業時間（分）",
        default=0,
        validators=[
            Optional(),
            NumberRange(min=0, message="作業時間は0分以上で入力してください"),
        ],
    )

    submit = SubmitField("保存")

    def validate_due_at(self, field):
        if field.data and field.data < datetime.now():
            raise ValidationError("期限は現在時刻より後に設定してください")
