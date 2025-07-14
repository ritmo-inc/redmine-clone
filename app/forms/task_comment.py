"""Task comment forms for the application."""

from flask_wtf import FlaskForm
from flask_wtf.file import FileAllowed, FileField
from wtforms import StringField, TextAreaField, validators


class TaskCommentForm(FlaskForm):
    """タスクコメントフォーム"""

    content = TextAreaField(
        "コメント",
        [
            validators.DataRequired(message="コメントは必須です"),
            validators.Length(
                min=1,
                max=1000,
                message="コメントは1文字以上1000文字以内で入力してください",
            ),
        ],
        render_kw={"rows": 4, "placeholder": "コメントを入力してください..."},
    )

    def validate(self, extra_validators=None):
        """カスタムバリデーション"""
        if not super().validate(extra_validators):
            return False

        # コメント内容の空白チェック
        if not self.content.data.strip():
            self.content.errors.append("コメント内容が空です")
            return False

        return True


class TaskAttachmentForm(FlaskForm):
    """タスク添付ファイルフォーム"""

    file = FileField(
        "ファイル",
        [
            validators.DataRequired(message="ファイルを選択してください"),
            FileAllowed(
                [
                    "txt",
                    "pdf",
                    "png",
                    "jpg",
                    "jpeg",
                    "gif",
                    "doc",
                    "docx",
                    "xls",
                    "xlsx",
                ],
                message="許可されていないファイル形式です。"
                "対応形式: txt, pdf, png, jpg, jpeg, gif, doc, docx, xls, xlsx",
            ),
        ],
    )

    description = StringField(
        "説明",
        [validators.Length(max=255, message="説明は255文字以内で入力してください")],
        render_kw={"placeholder": "ファイルの説明（任意）"},
    )
