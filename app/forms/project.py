# -*- coding: utf-8 -*-
"""
プロジェクト関連のフォーム - シンプル実装

ユーザーが入力するフォームの項目と検証ルールを定義
"""

from flask_wtf import FlaskForm
from wtforms import SelectField, StringField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Length, Optional


class ProjectForm(FlaskForm):
    """
    プロジェクト作成・編集フォーム
    プロジェクトの基本情報を入力するためのフォーム
    """

    # プロジェクト名（必須項目、100文字まで）
    name = StringField("プロジェクト名", validators=[DataRequired(), Length(max=100)])

    # プロジェクトの説明（任意項目、1000文字まで）
    description = TextAreaField("説明", validators=[Optional(), Length(max=1000)])

    # プロジェクトの状態
    status = SelectField(
        "ステータス",
        choices=[
            ("not_started", "未着手"),
            ("active", "進行中"),
            ("completed", "完了"),
            ("on_hold", "保留中")
        ],
        validators=[DataRequired()],
    )

    # 送信ボタン
    submit = SubmitField("保存")


class ProjectMemberForm(FlaskForm):
    """
    プロジェクトメンバー追加フォーム
    プロジェクトに新しいメンバーを追加するためのフォーム
    """

    # 追加するユーザーの選択（必須）
    user_id = SelectField("ユーザー", coerce=int, validators=[DataRequired()])

    # 送信ボタン
    submit = SubmitField("追加")
