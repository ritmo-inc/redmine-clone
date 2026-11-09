# -*- coding: utf-8 -*-

from wtforms import DateField, SelectField, StringField
from wtforms.validators import Length, Optional

from app.forms.validators import AppForm


class SearchForm(AppForm):

    # キーワード検索
    keyword = StringField(
        "キーワード",
        validators=[Optional(), Length(max=100)],
        render_kw={"placeholder": "タスク名、説明で検索...", "class": "form-control"},
    )

    # プロジェクトフィルター
    project_id = SelectField(
        "プロジェクト",
        coerce=int,
        validators=[Optional()],
        render_kw={"class": "form-select"},
    )

    # ステータスフィルター
    status = SelectField(
        "ステータス",
        choices=[
            ("all", "すべて"),
            ("todo", "📋 未対応"),
            ("in_progress", "🔄 進行中"),
            ("done", "✅ 完了"),
        ],
        default="all",
        render_kw={"class": "form-select"},
    )

    # 優先度フィルター
    priority = SelectField(
        "優先度",
        choices=[
            ("all", "すべて"),
            ("3", "🔴 高い"),
            ("2", "🟡 普通"),
            ("1", "🟢 低い"),
        ],
        default="all",
        render_kw={"class": "form-select"},
    )

    # 担当者フィルター
    assigned_to = SelectField(
        "担当者",
        coerce=int,
        validators=[Optional()],
        render_kw={"class": "form-select"},
    )

    # 期間フィルター
    date_from = DateField(
        "期限：開始日", validators=[Optional()], render_kw={"class": "form-control"}
    )

    date_to = DateField(
        "期限：終了日", validators=[Optional()], render_kw={"class": "form-control"}
    )
