from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField, TextAreaField
from wtforms.validators import DataRequired


class ProjectForm(FlaskForm):
    title = StringField(
        "プロジェクト名", validators=[DataRequired()]
    )  # titleフィールドに変更
    description = TextAreaField("説明")
    submit = SubmitField("保存")
