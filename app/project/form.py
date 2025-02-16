from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField, TextAreaField, SelectField
from wtforms.validators import DataRequired

from app.project.model import ProjectStatus


class ProjectForm(FlaskForm):
    title = StringField(
        "プロジェクト名", validators=[DataRequired()]
    )  # titleフィールドに変更
    description = TextAreaField("説明")
    status = SelectField('ステータス', choices=ProjectStatus.choices(), default=ProjectStatus.ACTIVE)
    submit = SubmitField("保存")
