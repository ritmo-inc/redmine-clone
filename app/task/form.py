from datetime import date, datetime
from typing import Any

from flask_wtf import FlaskForm
from wtforms import (
    DateField,
    FloatField,
    SelectField,
    StringField,
    SubmitField,
    TextAreaField,
)
from wtforms.validators import (
    DataRequired,
    Length,
    NumberRange,
    Optional,
    ValidationError,
)

from app.user.model import User


class TaskForm(FlaskForm):
    """タスク作成/編集フォーム"""

    title = StringField(
        "タイトル",
        validators=[
            DataRequired(message="タイトルは必須です"),
            Length(max=100, message="タイトルは100文字以内で入力してください"),
        ],
    )
    description = TextAreaField(
        "内容",
        validators=[
            Optional(),
            Length(max=1000, message="内容は1000文字以内で入力してください"),
        ],
        render_kw={"rows": 5},
    )
    status_id = SelectField(
        "ステータス",
        choices=[("todo", "未着手"), ("in_progress", "進行中"), ("done", "完了")],
        validators=[DataRequired(message="ステータスは必須です")],
    )
    priority_id = SelectField(
        "優先度",
        choices=[(str(1), "低"), (str(2), "中"), (str(3), "高")],
        validators=[Optional()],
        coerce=int,
    )
    due_at = StringField("期限", validators=[Optional()])
    project_id = SelectField(
        "プロジェクトID",
        validators=[DataRequired(message="プロジェクトIDは必須です")],
        coerce=int,
    )
    user_id = SelectField("担当者", validators=[Optional()], coerce=int)
    time = FloatField(
        "作業時間（時間）",
        validators=[
            Optional(),
            NumberRange(min=0, message="作業時間は0以上の値を入力してください"),
        ],
    )
    submit = SubmitField("保存")

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        # プロジェクト選択肢の設定はroute.pyで行うため、ここでは設定しない

        # ユーザー選択肢の設定
        self.user_id.choices = [
            (u.id, u.name)
            for u in User.query.filter_by(is_active=True).order_by(User.name).all()
        ]

    def validate_due_at(self, due_at) -> None:
        """期限日のバリデーション"""
        if not due_at.data:
            return

        try:
            date_obj = datetime.strptime(due_at.data, "%Y-%m-%d").date()
            if date_obj < date.today():
                raise ValidationError("期限は現在日付より後に設定してください")

            due_at.data = date_obj
        except ValueError:
            raise ValidationError(
                "日付の形式が正しくありません。YYYY-MM-DD形式で入力してください。"
            )
