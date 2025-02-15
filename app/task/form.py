from flask_wtf import FlaskForm
from wtforms import (
    DateTimeField,
    IntegerField,
    SelectField,
    StringField,
    SubmitField,
    TextAreaField,
)
from wtforms.validators import DataRequired, Optional

from app.task.model import Task


class TaskForm(FlaskForm):
    title = StringField("タイトル", validators=[DataRequired()])
    content = TextAreaField("内容")
    status_id = SelectField(
        "ステータス",
        choices=Task.STATUS_CHOICES,
        coerce=int,
    )
    priority_id = SelectField("優先度", choices=Task.PRIORITY_CHOICES, coerce=int)
    due_at = DateTimeField("期限", format="%Y-%m-%d", validators=[Optional()])
    project_id = SelectField("プロジェクト", coerce=int)
    user_id = SelectField("担当者", coerce=int)
    time = IntegerField("作業時間（分）", default=0)
    submit = SubmitField("保存")
