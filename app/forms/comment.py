"""
コメント機能用のフォーム

【解説】
このファイルでは、コメントを投稿するためのフォームを定義します。

フォーム = ユーザーが情報を入力するための「入力欄」
例：コメント内容を入力するテキストエリア
"""

from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed
from wtforms import HiddenField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Length


class CommentForm(FlaskForm):
    """コメント投稿フォーム"""

    task_id = HiddenField("タスクID")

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

    attachment = FileField(
        "ファイル添付",
        validators=[
            FileAllowed(['jpg', 'jpeg', 'png', 'gif', 'webp'], '画像ファイルのみアップロード可能です')
        ],
        render_kw={
            "accept": "image/*",
            "class": "form-control"
        }
    )

    submit = SubmitField("💬 コメント投稿")


class CommentEditForm(FlaskForm):
    """コメント編集フォーム"""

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


class QuickCommentForm(FlaskForm):
    """クイックコメントフォーム（簡易版）"""

    task_id = HiddenField("タスクID")

    content = TextAreaField(
        "コメント",
        validators=[
            DataRequired(message="コメントを入力してください"),
            Length(min=1, max=500, message="コメントは500文字以内で入力してください"),
        ],
        render_kw={"rows": 2, "placeholder": "簡単なコメントを入力..."},
    )

    submit = SubmitField("投稿")
