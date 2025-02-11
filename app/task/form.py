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


class TaskForm(FlaskForm):
    title = StringField("タイトル", validators=[DataRequired()])
    content = TextAreaField("内容")
    status_id = SelectField(
        "ステータス",
        choices=[(1, "未着手"), (2, "待機中"), (3, "進行中"), (4, "完了")],
        coerce=int,
    )
    priority_id = SelectField(
        "優先度", choices=[(1, "低"), (2, "中"), (3, "高")], coerce=int
    )
    due_at = DateTimeField("期限", format="%Y-%m-%d", validators=[Optional()])
    project_id = SelectField("プロジェクト", coerce=int)
    user_id = SelectField("担当者", coerce=int)
    time = IntegerField("作業時間（分）", default=0)
    submit = SubmitField("保存")
