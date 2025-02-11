from typing import Optional as TypingOptional

from flask_wtf import FlaskForm
from wtforms import BooleanField, PasswordField, StringField, SubmitField
from wtforms.validators import (
    DataRequired,
    Email,
    EqualTo,
    Length,
    Optional,
    ValidationError,
)

from app.user.model import User


class RegistrationForm(FlaskForm):
    name: StringField = StringField(
        "name", validators=[DataRequired(), Length(min=2, max=20)]
    )
    email: StringField = StringField("Email", validators=[DataRequired(), Email()])
    password: PasswordField = PasswordField("Password", validators=[DataRequired()])
    confirm_password: PasswordField = PasswordField(
        "Confirm Password", validators=[DataRequired(), EqualTo("password")]
    )
    is_admin: BooleanField = BooleanField("Admin")
    submit: SubmitField = SubmitField("Sign Up")

    def validate_name(self, name: StringField) -> None:
        user: TypingOptional[User] = User.query.filter_by(name=name.data).first()
        if user:
            raise ValidationError("That name is taken. Please choose a different one.")

    def validate_email(self, email: StringField) -> None:
        user: TypingOptional[User] = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError("That email is taken. Please choose a different one.")


class LoginForm(FlaskForm):
    email: StringField = StringField("Email", validators=[DataRequired(), Email()])
    password: PasswordField = PasswordField("Password", validators=[DataRequired()])
    remember: BooleanField = BooleanField("Remember Me")
    submit: SubmitField = SubmitField("Login")


class UserForm(FlaskForm):
    username: StringField = StringField(
        "Username", validators=[DataRequired(), Length(min=2, max=20)]
    )
    email: StringField = StringField("Email", validators=[DataRequired(), Email()])
    password: PasswordField = PasswordField("Password", validators=[Optional()])
    confirm_password: PasswordField = PasswordField(
        "Confirm Password", validators=[Optional(), EqualTo("password")]
    )
    is_admin: BooleanField = BooleanField("Admin")
    submit: SubmitField = SubmitField("Save")

    def validate_username(self, username: StringField) -> None:
        user: TypingOptional[User] = User.query.filter_by(
            username=username.data
        ).first()
        if user:
            raise ValidationError(
                "That username is taken. Please choose a different one."
            )

    def validate_email(self, email: StringField) -> None:
        user: TypingOptional[User] = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError("That email is taken. Please choose a different one.")
