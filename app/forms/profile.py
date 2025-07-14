"""ユーザープロファイル関連のフォーム"""

from flask_wtf import FlaskForm
from flask_wtf.file import FileAllowed, FileField
from wtforms import BooleanField, StringField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Email, Length, Optional


class UserProfileForm(FlaskForm):
    """ユーザープロファイル編集フォーム"""

    display_name = StringField(
        "表示名",
        validators=[Optional(), Length(max=120)],
        render_kw={"placeholder": "表示名を入力してください"},
    )

    email = StringField(
        "メールアドレス",
        validators=[DataRequired(), Email(), Length(max=120)],
        render_kw={"placeholder": "user@example.com"},
    )

    department = StringField(
        "部署",
        validators=[Optional(), Length(max=120)],
        render_kw={"placeholder": "開発部、営業部など"},
    )

    profile_bio = TextAreaField(
        "自己紹介",
        validators=[Optional(), Length(max=500)],
        render_kw={
            "placeholder": "自己紹介やプロフィールを入力してください",
            "rows": 4,
        },
    )

    profile_skills = StringField(
        "スキル",
        validators=[Optional(), Length(max=200)],
        render_kw={"placeholder": "Python, JavaScript, SQLなど（カンマ区切り）"},
    )

    profile_avatar = FileField(
        "アバター画像",
        validators=[FileAllowed(["jpg", "png", "gif"], "JPG, PNG, GIF形式のみ対応")],
    )

    # 通知設定
    email_notifications = BooleanField("メール通知を受け取る", default=True)

    task_notifications = BooleanField("タスク関連通知を受け取る", default=True)

    comment_notifications = BooleanField("コメント通知を受け取る", default=True)

    submit = SubmitField("プロファイルを更新")


class ChangePasswordForm(FlaskForm):
    """パスワード変更フォーム"""

    current_password = StringField(
        "現在のパスワード",
        validators=[DataRequired()],
        render_kw={"type": "password", "placeholder": "現在のパスワードを入力"},
    )

    new_password = StringField(
        "新しいパスワード",
        validators=[DataRequired(), Length(min=6, max=128)],
        render_kw={"type": "password", "placeholder": "新しいパスワードを入力"},
    )

    confirm_password = StringField(
        "パスワード確認",
        validators=[DataRequired(), Length(min=6, max=128)],
        render_kw={"type": "password", "placeholder": "パスワードを再入力"},
    )

    submit = SubmitField("パスワードを変更")

    def validate(self, extra_validators=None):
        """パスワード確認のバリデーション"""
        if not super().validate(extra_validators):
            return False

        if self.new_password.data != self.confirm_password.data:
            self.confirm_password.errors.append("パスワードが一致しません")
            return False

        return True


class UserSettingsForm(FlaskForm):
    """ユーザー設定フォーム"""

    email_notifications = BooleanField("メール通知を受け取る", default=True)

    task_notifications = BooleanField("タスク関連通知を受け取る", default=True)

    comment_notifications = BooleanField("コメント通知を受け取る", default=True)

    submit = SubmitField("設定を保存")
