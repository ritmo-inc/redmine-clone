from datetime import datetime

from flask_wtf import FlaskForm
from wtforms import (
    DateField,
    HiddenField,
    SelectField,
    StringField,
    SubmitField,
    TextAreaField,
)
from wtforms.validators import DataRequired, Length, Optional

from app.project.model import ProjectStatus


class ProjectForm(FlaskForm):
    """プロジェクト作成・編集フォーム"""

    title = StringField("プロジェクト名", validators=[DataRequired(), Length(max=100)])
    description = TextAreaField("説明", validators=[Optional(), Length(max=1000)])
    status = SelectField(
        "ステータス",
        choices=[(s.value, s.label) for s in ProjectStatus],
        validators=[DataRequired()],
    )
    start_date = DateField("開始日", format="%Y-%m-%d", validators=[Optional()])
    end_date = DateField("期限日", format="%Y-%m-%d", validators=[Optional()])
    submit = SubmitField("保存")


class ProjectMemberForm(FlaskForm):
    """プロジェクトメンバー追加フォーム"""

    user_id = SelectField("ユーザー", coerce=int, validators=[DataRequired()])
    submit = SubmitField("追加")
