"""
ユーザーフレンドリーなフォームバリデーション

初心者にとって分かりやすく、親切なフォームバリデーション機能を提供
"""

import re
from typing import Dict, List, Tuple


class UserFriendlyValidator:
    """ユーザーフレンドリーなバリデーター"""

    @staticmethod
    def validate_user_registration(form_data: Dict) -> Tuple[bool, List[str]]:
        """ユーザー登録フォームの分かりやすいバリデーション"""
        errors = []

        # 名前のチェック
        name = form_data.get("name", "").strip()
        if not name:
            errors.append("お名前を入力してください")
        elif len(name) < 2:
            errors.append("お名前は2文字以上で入力してください")
        elif len(name) > 50:
            errors.append("お名前は50文字以内で入力してください")

        # メールアドレスのチェック
        email = form_data.get("email", "").strip()
        if not email:
            errors.append("メールアドレスを入力してください")
        elif not UserFriendlyValidator._is_valid_email(email):
            errors.append(
                "正しいメールアドレスの形式で入力してください（例：user@example.com）"
            )

        # パスワードのチェック
        password = form_data.get("password", "")
        password_confirm = form_data.get("password_confirm", "")

        if not password:
            errors.append("パスワードを入力してください")
        elif len(password) < 6:
            errors.append("パスワードは6文字以上で入力してください")
        elif len(password) > 100:
            errors.append("パスワードは100文字以内で入力してください")

        if password and password_confirm and password != password_confirm:
            errors.append("パスワードと確認用パスワードが一致しません")

        return len(errors) == 0, errors

    @staticmethod
    def validate_project_form(form_data: Dict) -> Tuple[bool, List[str]]:
        """プロジェクト作成・編集フォームのバリデーション"""
        errors = []

        # タイトルのチェック
        title = form_data.get("title", "").strip()
        if not title:
            errors.append("プロジェクトタイトルを入力してください")
        elif len(title) < 3:
            errors.append("プロジェクトタイトルは3文字以上で入力してください")
        elif len(title) > 100:
            errors.append("プロジェクトタイトルは100文字以内で入力してください")

        # 説明のチェック
        description = form_data.get("description", "").strip()
        if description and len(description) > 1000:
            errors.append("プロジェクト説明は1000文字以内で入力してください")

        return len(errors) == 0, errors

    @staticmethod
    def validate_task_form(form_data: Dict) -> Tuple[bool, List[str]]:
        """タスク作成・編集フォームのバリデーション"""
        errors = []

        # タイトルのチェック
        title = form_data.get("title", "").strip()
        if not title:
            errors.append("タスクタイトルを入力してください")
        elif len(title) < 3:
            errors.append("タスクタイトルは3文字以上で入力してください")
        elif len(title) > 200:
            errors.append("タスクタイトルは200文字以内で入力してください")

        # 説明のチェック
        description = form_data.get("description", "").strip()
        if description and len(description) > 2000:
            errors.append("タスク説明は2000文字以内で入力してください")

        # 期限のチェック
        due_date = form_data.get("due_date")
        if due_date:
            try:
                from datetime import datetime

                if isinstance(due_date, str):
                    datetime.strptime(due_date, "%Y-%m-%d")
            except ValueError:
                errors.append("期限は正しい日付形式で入力してください")

        return len(errors) == 0, errors

    @staticmethod
    def validate_password_change(
        form_data: Dict, current_password_hash: str
    ) -> Tuple[bool, List[str]]:
        """パスワード変更フォームのバリデーション"""
        errors = []

        current_password = form_data.get("current_password", "")
        new_password = form_data.get("new_password", "")
        confirm_password = form_data.get("confirm_password", "")

        # 現在のパスワードチェック
        if not current_password:
            errors.append("現在のパスワードを入力してください")
        else:
            from werkzeug.security import check_password_hash

            if not check_password_hash(current_password_hash, current_password):
                errors.append("現在のパスワードが正しくありません")

        # 新しいパスワードのチェック
        if not new_password:
            errors.append("新しいパスワードを入力してください")
        elif len(new_password) < 6:
            errors.append("新しいパスワードは6文字以上で入力してください")
        elif new_password == current_password:
            errors.append("新しいパスワードは現在のパスワードと同じにはできません")

        # 確認用パスワードのチェック
        if new_password and confirm_password and new_password != confirm_password:
            errors.append("新しいパスワードと確認用パスワードが一致しません")

        return len(errors) == 0, errors

    @staticmethod
    def _is_valid_email(email: str) -> bool:
        """メールアドレスの形式チェック"""
        pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
        return re.match(pattern, email) is not None


class FormErrorRenderer:
    """フォームエラーの表示ヘルパー"""

    @staticmethod
    def render_errors_for_template(errors: List[str]) -> Dict:
        """テンプレート用のエラー情報を生成"""
        return {
            "has_errors": len(errors) > 0,
            "error_count": len(errors),
            "errors": errors,
            "first_error": errors[0] if errors else None,
        }

    @staticmethod
    def create_flash_messages(errors: List[str], category: str = "error"):
        """Flashメッセージ用のエラー情報を生成"""
        from flask import flash

        if errors:
            if len(errors) == 1:
                flash(errors[0], category)
            else:
                flash(f"入力に{len(errors)}個のエラーがあります:", category)
                for error in errors:
                    flash(f"• {error}", category)


class HelpfulMessages:
    """親切なメッセージ集"""

    SUCCESS_MESSAGES = {
        "user_registered": "ユーザー登録が完了しました。ログインしてご利用ください。",
        "project_created": "プロジェクトを作成しました。早速タスクを追加してみましょう！",
        "task_created": "タスクを作成しました。頑張って取り組みましょう！",
        "task_completed": "タスクを完了しました。お疲れ様でした！",
        "password_changed": "パスワードを変更しました。安全に保管してください。",
        "profile_updated": "プロフィールを更新しました。",
    }

    HELP_TEXTS = {
        "password_requirements": "パスワードは6文字以上で、他の人に推測されにくいものにしてください",
        "project_title": "プロジェクトの目的が分かりやすいタイトルにしましょう",
        "task_title": "何をするかが具体的に分かるタイトルにしましょう",
        "due_date": "余裕を持った期限設定がおすすめです",
    }

    @staticmethod
    def get_success_message(key: str) -> str:
        """成功メッセージを取得"""
        return HelpfulMessages.SUCCESS_MESSAGES.get(key, "操作が完了しました。")

    @staticmethod
    def get_help_text(key: str) -> str:
        """ヘルプテキストを取得"""
        return HelpfulMessages.HELP_TEXTS.get(key, "")


# テンプレートで使用するためのヘルパー関数
def validate_and_get_errors(
    form_type: str, form_data: Dict, **kwargs
) -> Tuple[bool, List[str]]:
    """フォームタイプに応じてバリデーションを実行"""
    if form_type == "user_registration":
        return UserFriendlyValidator.validate_user_registration(form_data)
    elif form_type == "project":
        return UserFriendlyValidator.validate_project_form(form_data)
    elif form_type == "task":
        return UserFriendlyValidator.validate_task_form(form_data)
    elif form_type == "password_change":
        current_hash = kwargs.get("current_password_hash", "")
        return UserFriendlyValidator.validate_password_change(form_data, current_hash)
    else:
        return True, []


# JavaScript用のバリデーションメッセージ
VALIDATION_MESSAGES_JS = {
    "required": "この項目は必須です",
    "email_invalid": "正しいメールアドレスを入力してください",
    "password_short": "パスワードは6文字以上で入力してください",
    "password_mismatch": "パスワードが一致しません",
    "title_short": "タイトルは3文字以上で入力してください",
    "text_too_long": "文字数が上限を超えています",
    "date_invalid": "正しい日付を入力してください",
}
