from flask_wtf import FlaskForm
from wtforms import HiddenField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Length


class CommentForm(FlaskForm):

    task_id = HiddenField(
        "タスクID", validators=[DataRequired(message="コメントするタスクがありません")]
    )

    content = TextAreaField(
        "コメント",
        validators=[
            DataRequired(message="コメントを入力してください"),
            Length(min=1, max=1000, message="コメントは1000文字以内で入力してください"),
        ],
        render_kw={
            "rows": 4,
            "placeholder": "コメントを入力してください...\n\n例：\n・進捗報告\n・質問や相談\n・完了報告\n・参考情報",
        },
    )

    submit = SubmitField("💬 コメント投稿")


class CommentEditForm(FlaskForm):

    content = TextAreaField(
        "コメント",
        validators=[
            DataRequired(message="コメントを入力してください"),
            Length(min=1, max=1000, message="コメントは1000文字以内で入力してください"),
        ],
        render_kw={"rows": 4},
    )

    submit = SubmitField("✅ 更新")
    cancel = SubmitField("❌ キャンセル")
