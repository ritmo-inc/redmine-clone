"""User forms."""

from flask_wtf import FlaskForm
from wtforms import BooleanField, EmailField, PasswordField, StringField, SubmitField
from wtforms.validators import (
    DataRequired,
    Email,
    EqualTo,
    Length,
    Optional,
    ValidationError,
)

from app.models.user import User


class UserForm(FlaskForm):
    """ユーザー編集フォーム"""

    name = StringField("名前", validators=[DataRequired(), Length(max=120)])
    email = EmailField("メールアドレス", validators=[DataRequired(), Email()])
    password = PasswordField("パスワード", validators=[Optional(), Length(min=8)])
    is_admin = BooleanField("管理者権限")


class LoginForm(FlaskForm):
    """ログインフォーム"""

    email = EmailField("メールアドレス", validators=[DataRequired(), Email()])
    password = PasswordField("パスワード", validators=[DataRequired()])
    remember = BooleanField("ログインを記憶する")


class RegistrationForm(FlaskForm):
    """ユーザー登録フォーム"""

    name = StringField(
        "ユーザー名",
        validators=[DataRequired(), Length(min=2, max=50)],
        render_kw={"placeholder": "ユーザー名を入力"},
    )
    email = StringField(
        "メールアドレス",
        validators=[DataRequired(), Email()],
        render_kw={"placeholder": "メールアドレスを入力"},
    )
    password = PasswordField(
        "パスワード",
        validators=[
            DataRequired(),
            Length(min=8, message="パスワードは最低8文字以上必要です"),
        ],
        render_kw={"placeholder": "パスワードを入力"},
    )
    password_confirm = PasswordField(
        "パスワードを確認",
        validators=[
            DataRequired(),
            EqualTo("password", message="パスワードが一致しません"),
        ],
        render_kw={"placeholder": "パスワードを再入力"},
    )
    is_admin = BooleanField("管理者権限")
    submit = SubmitField("登録")

    def validate_email(self, email: StringField) -> None:
        """メールアドレスのバリデーション"""
        if email.data:
            user = User.query.filter_by(email=email.data.lower()).first()
            if user:
                raise ValidationError("このメールアドレスは既に登録されています。")

    def validate_name(self, name: StringField) -> None:
        """ユーザー名のバリデーション"""
        if name.data:
            user = User.query.filter_by(name=name.data).first()
            if user:
                raise ValidationError("このユーザー名は既に使用されています。")

    def validate_password(self, password: PasswordField) -> None:
        """パスワードのバリデーション"""
        if password.data and len(password.data) < 8:
            raise ValidationError("パスワードは最低8文字以上必要です。")


class PasswordChangeForm(FlaskForm):
    """パスワード変更フォーム"""

    current_password = PasswordField("現在のパスワード", validators=[DataRequired()])
    new_password = PasswordField(
        "新しいパスワード",
        validators=[
            DataRequired(),
            Length(min=8, message="パスワードは8文字以上で設定してください"),
        ],
    )
    new_password_confirm = PasswordField(
        "新しいパスワード（確認）",
        validators=[
            DataRequired(),
            EqualTo("new_password", message="パスワードが一致しません"),
        ],
    )
    submit = SubmitField("パスワードを変更")

    def validate_new_password(self, new_password: PasswordField) -> None:
        """新しいパスワードのバリデーション"""
        if new_password.data and self.current_password.data:
            if new_password.data == self.current_password.data:
                raise ValidationError("新しいパスワードは現在のパスワードと異なるものを設定してください。")
