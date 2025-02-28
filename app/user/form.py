from flask_wtf import FlaskForm
from wtforms import BooleanField, PasswordField, StringField, EmailField, SubmitField
from wtforms.validators import DataRequired, Length, ValidationError, Email

from app.user.model import User


class UserForm(FlaskForm):
    """ユーザー編集フォーム"""

    name = StringField("名前", validators=[DataRequired(), Length(max=120)])
    email = EmailField("メールアドレス", validators=[DataRequired(), Email()])
    password = PasswordField("パスワード", validators=[Length(min=6)])
    is_admin = BooleanField("管理者権限")


class LoginForm(FlaskForm):
    """ログインフォーム"""

    email = EmailField("メールアドレス", validators=[DataRequired(), Email()])
    password = PasswordField("パスワード", validators=[DataRequired()])
    remember = BooleanField("ログインを記憶する")


class RegistrationForm(FlaskForm):
    """ユーザー登録フォーム"""

    name = StringField("ユーザー名", validators=[DataRequired(), Length(max=120)])
    email = EmailField("メールアドレス", validators=[DataRequired(), Email()])
    password = PasswordField("パスワード", validators=[DataRequired(), Length(min=6)])
    password_confirm = PasswordField("パスワード（確認）", validators=[
        DataRequired(),
        Length(min=6)
    ])
    is_admin = BooleanField("管理者権限")
    submit = SubmitField("登録")

    def validate_email(self, field):
        if User.query.filter_by(email=field.data).first():
            raise ValidationError("このメールアドレスは既に使用されています。")

    def validate_name(self, field):
        if User.query.filter_by(name=field.data).first():
            raise ValidationError("この名前は既に使用されています。")

    def validate_password_confirm(self, field):
        if field.data != self.password.data:
            raise ValidationError("パスワードが一致しません。")
