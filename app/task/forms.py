from flask_wtf import FlaskForm
from wtform import StringField, SubmitField, TextAreaField
from wtform.validators import DataRequired


class TaskForm(FlaskForm):
    title = StringField("Title", validators=[DataRequired()])
    content = TextAreaField("Content", validators=[DataRequired()])
    submit = SubmitField("Submit")
