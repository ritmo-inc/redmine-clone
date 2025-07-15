"""Base task template forms."""

from typing import Any, Optional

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

    def __init__(self, user_id: Optional[int] = None, *args: Any, **kwargs: Any):
        super().__init__(*args, **kwargs)

        # プロジェクト選択肢を設定
        choices: list[tuple[Any, Any]] = [(0, "プロジェクトを選択してください")]
        if user_id:
            # ユーザーが参加しているプロジェクトを取得
            projects = (
                Project.query.join(Project.members)
                .filter(Project.members.any(id=user_id))
                .all()
            )
            choices.extend([(p.id, p.title) for p in projects])

        self.project_id.choices = choices  # type: ignore


class TaskFromTemplateForm(FlaskForm):
    """テンプレートからタスク作成フォーム"""

    template_id = SelectField(
        "テンプレートを選択",
        coerce=int,
        validators=[DataRequired(message="テンプレートを選択してください")],
        render_kw={"class": "form-control"},
    )

    project_id = SelectField(
        "プロジェクト",
        coerce=int,
        validators=[DataRequired(message="プロジェクトを選択してください")],
        render_kw={"class": "form-control"},
    )

    def __init__(self, user_id: Optional[int] = None, *args: Any, **kwargs: Any):
        super().__init__(*args, **kwargs)

        # プロジェクト選択肢を設定
        project_choices: list[tuple[Any, Any]] = [(0, "プロジェクトを選択してください")]
        if user_id:
            projects = (
                Project.query.join(Project.members)
                .filter(Project.members.any(id=user_id))
                .all()
            )
            project_choices.extend([(p.id, p.title) for p in projects])

        self.project_id.choices = project_choices  # type: ignore
