"""Project forms."""

from flask_wtf import FlaskForm
from wtforms import SelectField, StringField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Length, Optional


class ProjectForm(FlaskForm):
    """プロジェクト作成・編集フォーム"""

    title = StringField("プロジェクト名", validators=[DataRequired(), Length(max=100)])
    description = TextAreaField("説明", validators=[Optional(), Length(max=1000)])
    status = SelectField(
        "ステータス",
        choices=[("active", "進行中"), ("completed", "完了")],
        validators=[DataRequired()],
    )
    submit = SubmitField("保存")


class ProjectMemberForm(FlaskForm):
    """プロジェクトメンバー追加フォーム"""

    user_id = SelectField("ユーザー", coerce=int, validators=[DataRequired()])
    submit = SubmitField("追加")
