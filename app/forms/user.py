from wtforms import BooleanField, EmailField, PasswordField, StringField, SubmitField
from wtforms.validators import (
    DataRequired,
    Email,
    EqualTo,
    Length,
    ValidationError,
)

from app import db
from app.forms.validators import AppForm
from app.models.user import User


class LoginForm(AppForm):

    email = EmailField("メールアドレス", validators=[DataRequired(), Email()])
    password = PasswordField("パスワード", validators=[DataRequired()])
    remember = BooleanField("ログインを記憶する")


class RegistrationForm(AppForm):

    name = StringField(
        "ユーザー名",
        # 検証の前に前後の空白を落とす。保存する値と同じ値で長さと重複を見るため
        filters=[lambda value: (value or "").strip()],
        validators=[DataRequired(), Length(min=2, max=50)],
        render_kw={"placeholder": "ユーザー名を入力"},
    )
    email = StringField(
        "メールアドレス",
        # 小文字にすると長くなる文字もあるので、小文字にしてから長さを数える
        filters=[lambda value: (value or "").strip().lower()],
        validators=[DataRequired(), Email(), Length(max=120)],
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
    submit = SubmitField("登録")

    def validate_email(self, email: StringField) -> None:
        if email.data:
            user = db.session.execute(
                db.select(User).filter_by(email=email.data.strip().lower())
            ).scalar_one_or_none()
            if user:
                raise ValidationError("このメールアドレスは既に登録されています。")

    def validate_name(self, name: StringField) -> None:
        if name.data:
            user = db.session.execute(
                db.select(User).filter_by(name=name.data)
            ).scalar_one_or_none()
            if user:
                raise ValidationError("このユーザー名は既に使用されています。")


class PasswordChangeForm(AppForm):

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
