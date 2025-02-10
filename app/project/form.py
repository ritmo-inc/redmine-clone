from flask_wtf import FlaskForm
from wtform import StringField, SubmitField, TextAreaField
from wtform.validators import DataRequired


class ProjectForm(FlaskForm):
    name = StringField("Name", validators=[DataRequired()])
    description = TextAreaField("Description")
    submit = SubmitField("Submit")
