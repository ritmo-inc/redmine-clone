"""Task Template forms for the application."""

from typing import Optional

from flask_wtf import FlaskForm
from wtforms import BooleanField, FloatField, SelectField, StringField, TextAreaField
from wtforms.validators import DataRequired, Length, NumberRange
from wtforms.validators import Optional as OptionalValidator

from app.models.project import Project


class TaskTemplateForm(FlaskForm):
    """タスクテンプレート作成・編集フォーム"""

    name = StringField(
        "テンプレート名",
        validators=[
            DataRequired(message="テンプレート名は必須です"),
            Length(max=100, message="テンプレート名は100文字以内で入力してください"),
        ],
        render_kw={"placeholder": "例: 週次レポート作成", "class": "form-control"},
    )

    title = StringField(
        "タスクタイトル",
        validators=[
            DataRequired(message="タスクタイトルは必須です"),
            Length(max=100, message="タスクタイトルは100文字以内で入力してください"),
        ],
        render_kw={
            "placeholder": "例: 週次進捗レポートの作成",
            "class": "form-control",
        },
    )

    description = TextAreaField(
        "説明",
        validators=[
            OptionalValidator(),
            Length(max=1000, message="説明は1000文字以内で入力してください"),
        ],
        render_kw={
            "placeholder": "タスクの詳細な説明を入力してください",
            "class": "form-control",
            "rows": 4,
        },
    )

    estimated_hours = FloatField(
        "見積もり時間",
        validators=[
            OptionalValidator(),
            NumberRange(
                min=0, max=1000, message="見積もり時間は0以上1000以下で入力してください"
            ),
        ],
        render_kw={"placeholder": "例: 2.5", "class": "form-control", "step": "0.1"},
    )

    project_id = SelectField(
        "プロジェクト",
        coerce=int,
        validators=[OptionalValidator()],
        render_kw={"class": "form-control"},
    )

    is_public = BooleanField(
        "公開テンプレートとして作成",
        render_kw={"class": "form-check-input"},
        description="チェックすると他のユーザーもこのテンプレートを使用できます",
    )

    def __init__(self, user_id: int = None, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # プロジェクト選択肢を設定
        choices = [(0, "プロジェクトを選択してください")]
        if user_id:
            # ユーザーが参加しているプロジェクトを取得
            projects = (
                Project.query.join(Project.members)
                .filter(Project.members.any(id=user_id))
                .all()
            )
            choices.extend([(p.id, p.title) for p in projects])

        self.project_id.choices = choices


class TaskFromTemplateForm(FlaskForm):
    """テンプレートからタスク作成フォーム"""

    template_id = SelectField(
        "テンプレートを選択",
        coerce=int,
        validators=[DataRequired(message="テンプレートを選択してください")],
        render_kw={"class": "form-control"},
    )

    title = StringField(
        "タスクタイトル",
        validators=[
            DataRequired(message="タスクタイトルは必須です"),
            Length(max=100, message="タスクタイトルは100文字以内で入力してください"),
        ],
        render_kw={"class": "form-control"},
    )

    description = TextAreaField(
        "説明",
        validators=[
            Optional(),
            Length(max=1000, message="説明は1000文字以内で入力してください"),
        ],
        render_kw={"class": "form-control", "rows": 4},
    )

    estimated_hours = FloatField(
        "見積もり時間",
        validators=[
            Optional(),
            NumberRange(
                min=0, max=1000, message="見積もり時間は0以上1000以下で入力してください"
            ),
        ],
        render_kw={"class": "form-control", "step": "0.1"},
    )

    project_id = SelectField(
        "プロジェクト",
        coerce=int,
        validators=[Optional()],
        render_kw={"class": "form-control"},
    )

    def __init__(self, user_id: int = None, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # テンプレート選択肢を設定
        from app.models.task_template import TaskTemplate

        template_choices = [(0, "テンプレートを選択してください")]
        if user_id:
            templates = TaskTemplate.get_available_templates(user_id)
            template_choices.extend([(t.id, t.name) for t in templates])

        self.template_id.choices = template_choices

        # プロジェクト選択肢を設定
        project_choices = [(0, "プロジェクトを選択してください")]
        if user_id:
            projects = (
                Project.query.join(Project.members)
                .filter(Project.members.any(id=user_id))
                .all()
            )
            project_choices.extend([(p.id, p.title) for p in projects])

        self.project_id.choices = project_choices


class TemplateWorkflowForm(FlaskForm):
    """ワークフローテンプレート作成フォーム"""

    name = StringField(
        "ワークフロー名",
        validators=[
            DataRequired(message="ワークフロー名は必須です"),
            Length(max=100, message="ワークフロー名は100文字以内で入力してください"),
        ],
        render_kw={
            "placeholder": "例: プロジェクト開始テンプレート",
            "class": "form-control",
        },
    )

    description = TextAreaField(
        "説明",
        validators=[OptionalValidator()],
        render_kw={
            "rows": 3,
            "class": "form-control",
            "placeholder": "ワークフローの説明を入力してください",
        },
    )

    project_id = SelectField(
        "対象プロジェクト（任意）",
        choices=[],
        coerce=int,
        validators=[OptionalValidator()],
        render_kw={"class": "form-select"},
    )

    is_public = BooleanField(
        "公開テンプレートとして設定",
        render_kw={"class": "form-check-input"},
    )

    # タスク1
    task_1_title = StringField(
        "タスク1 タイトル",
        validators=[DataRequired(message="最低1つのタスクは必須です")],
        render_kw={"class": "form-control", "placeholder": "タスクのタイトル"},
    )
    task_1_description = TextAreaField(
        "タスク1 説明",
        validators=[OptionalValidator()],
        render_kw={"rows": 2, "class": "form-control"},
    )
    task_1_estimated_hours = FloatField(
        "タスク1 予想時間",
        validators=[OptionalValidator(), NumberRange(min=0, max=1000)],
        render_kw={"class": "form-control", "step": "0.5"},
    )
    task_1_due_days = FloatField(
        "タスク1 期限（日後）",
        validators=[OptionalValidator(), NumberRange(min=0, max=365)],
        render_kw={"class": "form-control", "step": "1"},
    )
    task_1_priority = SelectField(
        "タスク1 優先度",
        choices=[("低", "低"), ("中", "中"), ("高", "高"), ("緊急", "緊急")],
        default="中",
        render_kw={"class": "form-select"},
    )

    # タスク2
    task_2_title = StringField(
        "タスク2 タイトル",
        validators=[OptionalValidator()],
        render_kw={"class": "form-control", "placeholder": "タスクのタイトル"},
    )
    task_2_description = TextAreaField(
        "タスク2 説明",
        validators=[OptionalValidator()],
        render_kw={"rows": 2, "class": "form-control"},
    )
    task_2_estimated_hours = FloatField(
        "タスク2 予想時間",
        validators=[OptionalValidator(), NumberRange(min=0, max=1000)],
        render_kw={"class": "form-control", "step": "0.5"},
    )
    task_2_due_days = FloatField(
        "タスク2 期限（日後）",
        validators=[OptionalValidator(), NumberRange(min=0, max=365)],
        render_kw={"class": "form-control", "step": "1"},
    )
    task_2_priority = SelectField(
        "タスク2 優先度",
        choices=[("低", "低"), ("中", "中"), ("高", "高"), ("緊急", "緊急")],
        default="中",
        render_kw={"class": "form-select"},
    )

    # タスク3
    task_3_title = StringField(
        "タスク3 タイトル",
        validators=[OptionalValidator()],
        render_kw={"class": "form-control", "placeholder": "タスクのタイトル"},
    )
    task_3_description = TextAreaField(
        "タスク3 説明",
        validators=[OptionalValidator()],
        render_kw={"rows": 2, "class": "form-control"},
    )
    task_3_estimated_hours = FloatField(
        "タスク3 予想時間",
        validators=[OptionalValidator(), NumberRange(min=0, max=1000)],
        render_kw={"class": "form-control", "step": "0.5"},
    )
    task_3_due_days = FloatField(
        "タスク3 期限（日後）",
        validators=[OptionalValidator(), NumberRange(min=0, max=365)],
        render_kw={"class": "form-control", "step": "1"},
    )
    task_3_priority = SelectField(
        "タスク3 優先度",
        choices=[("低", "低"), ("中", "中"), ("高", "高"), ("緊急", "緊急")],
        default="中",
        render_kw={"class": "form-select"},
    )

    # タスク4
    task_4_title = StringField(
        "タスク4 タイトル",
        validators=[OptionalValidator()],
        render_kw={"class": "form-control", "placeholder": "タスクのタイトル"},
    )
    task_4_description = TextAreaField(
        "タスク4 説明",
        validators=[OptionalValidator()],
        render_kw={"rows": 2, "class": "form-control"},
    )
    task_4_estimated_hours = FloatField(
        "タスク4 予想時間",
        validators=[OptionalValidator(), NumberRange(min=0, max=1000)],
        render_kw={"class": "form-control", "step": "0.5"},
    )
    task_4_due_days = FloatField(
        "タスク4 期限（日後）",
        validators=[OptionalValidator(), NumberRange(min=0, max=365)],
        render_kw={"class": "form-control", "step": "1"},
    )
    task_4_priority = SelectField(
        "タスク4 優先度",
        choices=[("低", "低"), ("中", "中"), ("高", "高"), ("緊急", "緊急")],
        default="中",
        render_kw={"class": "form-select"},
    )

    # タスク5
    task_5_title = StringField(
        "タスク5 タイトル",
        validators=[OptionalValidator()],
        render_kw={"class": "form-control", "placeholder": "タスクのタイトル"},
    )
    task_5_description = TextAreaField(
        "タスク5 説明",
        validators=[OptionalValidator()],
        render_kw={"rows": 2, "class": "form-control"},
    )
    task_5_estimated_hours = FloatField(
        "タスク5 予想時間",
        validators=[OptionalValidator(), NumberRange(min=0, max=1000)],
        render_kw={"class": "form-control", "step": "0.5"},
    )
    task_5_due_days = FloatField(
        "タスク5 期限（日後）",
        validators=[OptionalValidator(), NumberRange(min=0, max=365)],
        render_kw={"class": "form-control", "step": "1"},
    )
    task_5_priority = SelectField(
        "タスク5 優先度",
        choices=[("低", "低"), ("中", "中"), ("高", "高"), ("緊急", "緊急")],
        default="中",
        render_kw={"class": "form-select"},
    )


class WorkflowRuleForm(FlaskForm):
    """ワークフロールール作成フォーム"""

    name = StringField(
        "ルール名",
        validators=[
            DataRequired(message="ルール名は必須です"),
            Length(max=100, message="ルール名は100文字以内で入力してください"),
        ],
        render_kw={"placeholder": "例: 完了時に通知", "class": "form-control"},
    )

    description = TextAreaField(
        "説明",
        validators=[OptionalValidator()],
        render_kw={"rows": 3, "class": "form-control"},
    )

    trigger_event = SelectField(
        "トリガーイベント",
        choices=[
            ("status_change", "ステータス変更"),
            ("task_create", "タスク作成"),
            ("task_complete", "タスク完了"),
            ("due_date_approach", "期限接近"),
        ],
        validators=[DataRequired()],
        render_kw={"class": "form-select"},
    )

    trigger_from_status = SelectField(
        "変更前ステータス（任意）",
        choices=[
            ("", "指定しない"),
            ("新規", "新規"),
            ("進行中", "進行中"),
            ("レビュー中", "レビュー中"),
            ("保留", "保留"),
        ],
        validators=[OptionalValidator()],
        render_kw={"class": "form-select"},
    )

    trigger_to_status = SelectField(
        "変更後ステータス（任意）",
        choices=[
            ("", "指定しない"),
            ("新規", "新規"),
            ("進行中", "進行中"),
            ("レビュー中", "レビュー中"),
            ("完了", "完了"),
            ("保留", "保留"),
        ],
        validators=[OptionalValidator()],
        render_kw={"class": "form-select"},
    )

    action_type = SelectField(
        "アクションタイプ",
        choices=[
            ("assign_user", "ユーザーアサイン"),
            ("send_notification", "通知送信"),
            ("change_status", "ステータス変更"),
            ("add_comment", "コメント追加"),
        ],
        validators=[DataRequired()],
        render_kw={"class": "form-select"},
    )

    project_id = SelectField(
        "対象プロジェクト（任意）",
        choices=[],
        coerce=int,
        validators=[OptionalValidator()],
        render_kw={"class": "form-select"},
    )

    is_active = BooleanField(
        "有効",
        default=True,
        render_kw={"class": "form-check-input"},
    )
