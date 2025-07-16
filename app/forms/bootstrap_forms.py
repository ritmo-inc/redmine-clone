"""初心者向け Bootstrap完結フォーム"""

from flask_wtf import FlaskForm
from wtforms import (
    DateTimeLocalField,
    IntegerField,
    SelectField,
    StringField,
    SubmitField,
    TextAreaField,
)
from wtforms.validators import DataRequired, Length, NumberRange, Optional


class BootstrapFormMixin:
    """Bootstrap フォーム共通設定（初心者向け）"""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Bootstrap クラスを自動適用
        for field in self:
            if hasattr(field.widget, "input_type"):
                # 基本的なinput要素にBootstrap クラスを追加
                input_types = [
                    "text",
                    "email",
                    "password",
                    "number",
                    "date",
                    "datetime-local",
                ]
                if field.widget.input_type in input_types:
                    field.render_kw = field.render_kw or {}
                    field.render_kw["class"] = "form-control"
                elif field.widget.input_type == "submit":
                    field.render_kw = field.render_kw or {}
                    field.render_kw["class"] = "btn btn-primary"
            elif hasattr(field.widget, "multiple"):
                # Select要素
                field.render_kw = field.render_kw or {}
                field.render_kw["class"] = "form-select"
            elif field.type == "TextAreaField":
                # Textarea要素
                field.render_kw = field.render_kw or {}
                field.render_kw["class"] = "form-control"


class SimpleTaskForm(FlaskForm, BootstrapFormMixin):
    """タスク作成・編集フォーム（初心者向けシンプル版）"""

    title = StringField(
        "タスク名",
        validators=[
            DataRequired(message="タスク名は必須です"),
            Length(max=100, message="タスク名は100文字以内で入力してください"),
        ],
        render_kw={
            "placeholder": "例: ウェブサイトのデザイン作成",
            "class": "form-control",
        },
    )

    description = TextAreaField(
        "詳細説明",
        validators=[
            Optional(),
            Length(max=500, message="詳細説明は500文字以内で入力してください"),
        ],
        render_kw={
            "rows": 4,
            "placeholder": "タスクの詳細を記入してください（任意）",
            "class": "form-control",
        },
    )

    status = SelectField(
        "ステータス",
        choices=[
            ("new", "新規"),
            ("in_progress", "進行中"),
            ("review", "確認中"),
            ("completed", "完了"),
            ("closed", "完了"),
        ],
        default="new",
        render_kw={"class": "form-select"},
    )

    priority = SelectField(
        "優先度",
        choices=[("low", "低"), ("medium", "中"), ("high", "高")],
        default="medium",
        render_kw={"class": "form-select"},
    )

    assigned_to = SelectField(
        "担当者",
        choices=[],  # 動的に設定
        validators=[Optional()],
        render_kw={"class": "form-select"},
    )

    estimated_hours = IntegerField(
        "予定工数（時間）",
        validators=[
            Optional(),
            NumberRange(min=1, max=1000, message="1-1000時間の範囲で入力してください"),
        ],
        render_kw={"placeholder": "例: 8", "class": "form-control"},
    )

    due_date = DateTimeLocalField(
        "期限", validators=[Optional()], render_kw={"class": "form-control"}
    )

    submit = SubmitField("保存", render_kw={"class": "btn btn-primary"})


class SimpleProjectForm(FlaskForm, BootstrapFormMixin):
    """プロジェクト作成・編集フォーム（初心者向けシンプル版）"""

    name = StringField(
        "プロジェクト名",
        validators=[
            DataRequired(message="プロジェクト名は必須です"),
            Length(max=100, message="プロジェクト名は100文字以内で入力してください"),
        ],
        render_kw={
            "placeholder": "例: 新しいウェブサイト開発",
            "class": "form-control",
        },
    )

    description = TextAreaField(
        "プロジェクト概要",
        validators=[
            Optional(),
            Length(max=500, message="概要は500文字以内で入力してください"),
        ],
        render_kw={
            "rows": 4,
            "placeholder": "プロジェクトの目的や概要を記入してください（任意）",
            "class": "form-control",
        },
    )

    status = SelectField(
        "ステータス",
        choices=[
            ("active", "アクティブ"),
            ("closed", "完了"),
            ("archived", "アーカイブ"),
        ],
        default="active",
        render_kw={"class": "form-select"},
    )

    submit = SubmitField("保存", render_kw={"class": "btn btn-primary"})


class SimpleSearchForm(FlaskForm, BootstrapFormMixin):
    """検索フォーム（初心者向けシンプル版）"""

    keyword = StringField(
        "検索キーワード",
        validators=[Optional()],
        render_kw={"placeholder": "タスク名、説明を検索...", "class": "form-control"},
    )

    status = SelectField(
        "ステータス",
        choices=[
            ("", "すべて"),
            ("new", "新規"),
            ("in_progress", "進行中"),
            ("completed", "完了"),
            ("closed", "完了"),
        ],
        default="",
        render_kw={"class": "form-select"},
    )

    priority = SelectField(
        "優先度",
        choices=[("", "すべて"), ("low", "低"), ("medium", "中"), ("high", "高")],
        default="",
        render_kw={"class": "form-select"},
    )

    submit = SubmitField("検索", render_kw={"class": "btn btn-outline-primary"})


class SimpleBulkActionForm(FlaskForm, BootstrapFormMixin):
    """一括操作フォーム（初心者向けシンプル版）"""

    action = SelectField(
        "操作を選択",
        choices=[
            ("", "操作を選択してください"),
            ("update_status", "ステータス変更"),
            ("update_priority", "優先度変更"),
            ("assign", "担当者変更"),
            ("delete", "削除"),
        ],
        validators=[DataRequired(message="操作を選択してください")],
        render_kw={"class": "form-select"},
    )

    status = SelectField(
        "新しいステータス",
        choices=[
            ("new", "新規"),
            ("in_progress", "進行中"),
            ("completed", "完了"),
            ("closed", "完了"),
        ],
        render_kw={"class": "form-select"},
    )

    priority = SelectField(
        "新しい優先度",
        choices=[("low", "低"), ("medium", "中"), ("high", "高")],
        render_kw={"class": "form-select"},
    )

    assigned_to = SelectField(
        "新しい担当者", choices=[], render_kw={"class": "form-select"}  # 動的に設定
    )

    submit = SubmitField("一括実行", render_kw={"class": "btn btn-warning"})


# 初心者向け：フォームのヒント
FORM_TIPS = {
    "task_form": [
        "タスク名は分かりやすく具体的にしましょう",
        "優先度は他のタスクと比較して設定しましょう",
        "期限は現実的な日時を設定しましょう",
        "工数は多めに見積もるのがコツです",
    ],
    "project_form": [
        "プロジェクト名は誰でも分かる名前にしましょう",
        "概要は目的や目標を明確に書きましょう",
        "ステータスは進捗に応じて更新しましょう",
    ],
    "search_form": [
        "キーワードは部分一致で検索できます",
        "複数の条件を組み合わせて絞り込めます",
        "空欄の条件は検索対象に含まれません",
    ],
}
