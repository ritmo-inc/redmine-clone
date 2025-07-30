# -*- coding: utf-8 -*-
"""検索フォーム - Day 11: 検索機能"""

from flask_wtf import FlaskForm
from wtforms import DateField, SelectField, StringField
from wtforms.validators import Length, Optional


class SearchForm(FlaskForm):
    """詳細検索フォーム"""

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


class QuickSearchForm(FlaskForm):
    """クイック検索フォーム（ナビバー用）"""

    q = StringField(
        "検索",
        validators=[Optional(), Length(max=50)],
        render_kw={
            "placeholder": "🔍 タスクを検索...",
            "class": "form-control",
            "style": "width: 200px;",
        },
    )
