"""Attachment forms for file uploads."""

from flask_wtf import FlaskForm
from flask_wtf.file import FileAllowed, FileField, FileRequired
from wtforms import SubmitField, TextAreaField
from wtforms.validators import DataRequired, Length, Optional


class AttachmentForm(FlaskForm):
    """添付ファイルアップロードフォーム"""

    file = FileField(
        "ファイルを選択",
        validators=[
            FileRequired(message="ファイルを選択してください"),
            FileAllowed(
                [
                    "pdf",
                    "doc",
                    "docx",
                    "txt",
                    "jpg",
                    "jpeg",
                    "png",
                    "gif",
                    "zip",
                    "xlsx",
                    "xls",
                ],
                message="許可されていないファイル形式です",
            ),
        ],
    )

    description = TextAreaField(
        "説明",
        validators=[Optional(), Length(max=500)],
        render_kw={"rows": 3, "placeholder": "ファイルの説明（任意）"},
    )

    submit = SubmitField("アップロード")


class CommentWithAttachmentForm(FlaskForm):
    """コメント＋添付ファイルフォーム"""

    content = TextAreaField(
        "コメント",
        validators=[
            DataRequired(message="コメントを入力してください"),
            Length(min=1, max=2000),
        ],
        render_kw={"rows": 4, "placeholder": "コメントを入力..."},
    )

    file = FileField(
        "ファイルを添付（任意）",
        validators=[
            Optional(),
            FileAllowed(
                [
                    "pdf",
                    "doc",
                    "docx",
                    "txt",
                    "jpg",
                    "jpeg",
                    "png",
                    "gif",
                    "zip",
                    "xlsx",
                    "xls",
                ],
                message="許可されていないファイル形式です",
            ),
        ],
    )

    submit = SubmitField("コメント投稿")
