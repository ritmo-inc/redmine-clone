from flask_wtf import FlaskForm
from wtforms import SelectField, SelectMultipleField, SubmitField, TextAreaField
from wtforms.validators import Optional
from wtforms.widgets import CheckboxInput, ListWidget

from app.models import User


class MultiCheckboxField(SelectMultipleField):
    """複数選択可能なチェックボックスフィールド"""

    widget = ListWidget(prefix_label=False)
    option_widget = CheckboxInput()


class BulkTaskForm(FlaskForm):
    """タスク一括操作フォーム"""

    action = SelectField(
        "操作",
        choices=[
            ("", "操作を選択"),
            ("status", "ステータス変更"),
            ("assignee", "担当者変更"),
            ("priority", "優先度変更"),
            ("delete", "削除"),
        ],
        validators=[Optional()],
    )

    # ステータス変更用
    status = SelectField(
        "新しいステータス",
        choices=[
            ("", "ステータスを選択"),
            ("新規", "新規"),
            ("進行中", "進行中"),
            ("レビュー中", "レビュー中"),
            ("完了", "完了"),
            ("保留", "保留"),
        ],
        validators=[Optional()],
    )

    # 担当者変更用
    assignee_id = SelectField(
        "新しい担当者", choices=[], coerce=int, validators=[Optional()]
    )

    # 優先度変更用
    priority = SelectField(
        "新しい優先度",
        choices=[
            ("", "優先度を選択"),
            ("低", "低"),
            ("中", "中"),
            ("高", "高"),
            ("緊急", "緊急"),
        ],
        validators=[Optional()],
    )

    # 削除確認用
    delete_reason = TextAreaField("削除理由（任意）", validators=[Optional()])

    submit = SubmitField("実行")

    def __init__(self, *args, **kwargs):
        super(BulkTaskForm, self).__init__(*args, **kwargs)
        # 担当者の選択肢を動的に設定
        self.assignee_id.choices = [(0, "担当者を選択")] + [
            (user.id, user.username)
            for user in User.query.filter_by(is_active=True).all()
        ]


class TaskFilterForm(FlaskForm):
    """タスクフィルター用フォーム"""

    project_id = SelectField(
        "プロジェクト", choices=[], coerce=int, validators=[Optional()]
    )
    status = SelectField(
        "ステータス",
        choices=[
            ("", "全て"),
            ("新規", "新規"),
            ("進行中", "進行中"),
            ("レビュー中", "レビュー中"),
            ("完了", "完了"),
            ("保留", "保留"),
        ],
        validators=[Optional()],
    )

    priority = SelectField(
        "優先度",
        choices=[
            ("", "全て"),
            ("低", "低"),
            ("中", "中"),
            ("高", "高"),
            ("緊急", "緊急"),
        ],
        validators=[Optional()],
    )

    assignee_id = SelectField("担当者", choices=[], coerce=int, validators=[Optional()])

    overdue_only = SelectField(
        "期限切れのみ",
        choices=[("", "全て"), ("yes", "期限切れのみ")],
        validators=[Optional()],
    )

    submit = SubmitField("フィルター")

    def __init__(self, *args, **kwargs):
        from app.models import Project

        super(TaskFilterForm, self).__init__(*args, **kwargs)

        # プロジェクトの選択肢を設定
        self.project_id.choices = [(0, "全プロジェクト")] + [
            (project.id, project.title)
            for project in Project.query.filter_by(is_active=True).all()
        ]

        # 担当者の選択肢を設定
        self.assignee_id.choices = [(0, "全担当者")] + [
            (user.id, user.username)
            for user in User.query.filter_by(is_active=True).all()
        ]
