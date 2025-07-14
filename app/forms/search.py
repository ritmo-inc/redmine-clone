from flask_wtf import FlaskForm
from wtforms import DateField, HiddenField, SelectField, StringField, SubmitField
from wtforms.validators import Length, Optional


class SavedSearchForm(FlaskForm):
    """保存済み検索フォーム"""

    name = StringField(
        "検索名",
        validators=[Length(max=100, message="検索名は100文字以内で入力してください")],
        render_kw={"placeholder": "例: 緊急タスク一覧"},
    )

    # 検索条件（JSON形式で保存）
    conditions = HiddenField("検索条件")

    submit = SubmitField("検索を保存")


class AdvancedSearchForm(FlaskForm):
    """高度な検索フォーム"""

    keyword = StringField(
        "キーワード",
        validators=[Optional()],
        render_kw={"placeholder": "タイトル・説明から検索"},
    )

    project_id = SelectField("プロジェクト", coerce=int, validators=[Optional()])

    status_id = SelectField(
        "ステータス",
        choices=[("", "すべて"), ("1", "未着手"), ("2", "進行中"), ("3", "完了")],
        validators=[Optional()],
    )

    priority_id = SelectField(
        "優先度",
        choices=[("", "すべて"), ("1", "低"), ("2", "中"), ("3", "高")],
        validators=[Optional()],
    )

    assignee_id = SelectField("担当者", coerce=int, validators=[Optional()])

    created_by = SelectField("作成者", coerce=int, validators=[Optional()])

    due_date_from = DateField("期限開始日", validators=[Optional()], format="%Y-%m-%d")

    due_date_to = DateField("期限終了日", validators=[Optional()], format="%Y-%m-%d")

    created_from = DateField("作成日開始", validators=[Optional()], format="%Y-%m-%d")

    created_to = DateField("作成日終了", validators=[Optional()], format="%Y-%m-%d")

    time_spent_min = StringField(
        "最小作業時間（分）",
        validators=[Optional()],
        render_kw={"type": "number", "min": "0"},
    )

    time_spent_max = StringField(
        "最大作業時間（分）",
        validators=[Optional()],
        render_kw={"type": "number", "min": "0"},
    )

    sort_by = SelectField(
        "ソート項目",
        choices=[
            ("created_at", "作成日"),
            ("updated_at", "更新日"),
            ("due_at", "期限日"),
            ("priority_id", "優先度"),
            ("title", "タイトル"),
        ],
        default="created_at",
    )

    sort_order = SelectField(
        "ソート順", choices=[("desc", "降順"), ("asc", "昇順")], default="desc"
    )

    submit = SubmitField("検索実行")
    save_search = SubmitField("検索を保存")
