# -*- coding: utf-8 -*-

from wtforms import SelectField, StringField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Length, Optional

from app.forms.validators import AppForm


class ProjectForm(AppForm):

    # プロジェクト名（必須項目、100文字まで）
    name = StringField("プロジェクト名", validators=[DataRequired(), Length(max=100)])

    # プロジェクトの説明（任意項目、1000文字まで）
    description = TextAreaField("説明", validators=[Optional(), Length(max=1000)])

    # プロジェクトの状態（進行中 or 完了）
    status = SelectField(
        "ステータス",
        choices=[("active", "進行中"), ("completed", "完了")],
        validators=[DataRequired()],
    )

    # 送信ボタン
    submit = SubmitField("保存")


class ProjectMemberForm(AppForm):

    # 追加するユーザーの選択（必須）
    user_id = SelectField("ユーザー", coerce=int, validators=[DataRequired()])

    # 送信ボタン
    submit = SubmitField("追加")
