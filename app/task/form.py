from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SubmitField
from wtforms.validators import DataRequired

from wtforms import SelectField, DateField


class TaskForm(FlaskForm):
    title = StringField("Title", validators=[DataRequired()])
    content = TextAreaField("Content", validators=[DataRequired()])
    status = SelectField(
        "Status",
        choices=[
            ("未着手", "未着手"),
            ("待機", "待機"),
            ("進行中", "進行中"),
            ("完了", "完了"),
        ],
    )
    priority = SelectField(
        "Priority", choices=[("高", "高"), ("中", "中"), ("低", "低")]
    )
    due_date = DateField("Due Date", format="%Y-%m-%d")
    project_id = SelectField("Project", coerce=int)
    submit = SubmitField("Submit")
