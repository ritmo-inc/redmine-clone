from datetime import date

from wtforms import (
    DateField,
    SelectField,
    StringField,
    SubmitField,
    TextAreaField,
)
from wtforms.validators import (
    DataRequired,
    Length,
    Optional,
    ValidationError,
)
from wtforms.widgets import TextArea

from app.forms.validators import AppForm
from app.models.task import TaskPriority, TaskStatus


class TaskForm(AppForm):

    title = StringField(
        "タイトル",
        validators=[
            DataRequired(message="タイトルは必須です。"),
            Length(max=100, message="100文字以内で入力してください。"),
        ],
    )
    description = TextAreaField("説明", widget=TextArea())
    project_id = SelectField("プロジェクト", coerce=int, validators=[DataRequired()])
    assignee_id = SelectField("担当者", coerce=int, validators=[Optional()])
    status_id = SelectField(
        "ステータス",
        coerce=str,
        default=TaskStatus.TODO.value,
        choices=[
            (TaskStatus.TODO.value, "未対応"),
            (TaskStatus.IN_PROGRESS.value, "進行中"),
            (TaskStatus.DONE.value, "完了"),
        ],
        validators=[DataRequired(message="ステータスは必須です")],
    )
    priority = SelectField(
        "優先度",
        coerce=int,
        choices=[
            (TaskPriority.LOW.value, "低"),
            (TaskPriority.MEDIUM.value, "中"),
            (TaskPriority.HIGH.value, "高"),
        ],
        validators=[DataRequired(message="優先度は必須です")],
        default=TaskPriority.MEDIUM.value,
    )
    # テンプレの <input type="date"> が送る形（2026-11-01）
    due_date = DateField("期限", format="%Y-%m-%d", validators=[Optional()])
    submit = SubmitField("保存")

    def validate_due_date(self, due_date: DateField) -> None:
        if due_date.data and due_date.data < date.today():
            raise ValidationError("期限は現在日付より後に設定してください")
