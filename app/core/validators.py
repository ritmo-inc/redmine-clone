"""
包括的なバリデーション機能

アプリケーション全体で使用する統一されたバリデーション関数を提供します。
"""

import re
from typing import Any, Dict, List, Optional, Union


class ValidationError(Exception):
    """バリデーションエラー"""

    pass


class DataValidator:
    """データバリデーションクラス"""

    @staticmethod
    def validate_email(email: str) -> bool:
        """メールアドレスの形式を検証"""
        if not email:
            return False

        email_pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
        return re.match(email_pattern, email) is not None

    @staticmethod
    def validate_password(password: str) -> Dict[str, bool]:
        """パスワードの強度を詳細に検証"""
        return {
            "length_ok": len(password) >= 8,
            "has_upper": bool(re.search(r"[A-Z]", password)),
            "has_lower": bool(re.search(r"[a-z]", password)),
            "has_digit": bool(re.search(r"\d", password)),
            "has_special": bool(re.search(r'[!@#$%^&*(),.?":{}|<>]', password)),
            "no_common_patterns": not any(
                pattern in password.lower()
                for pattern in ["password", "123456", "admin", "user", "test"]
            ),
        }

    @staticmethod
    def validate_text_length(
        text: str, min_length: int = 0, max_length: int = 255
    ) -> bool:
        """テキストの長さを検証"""
        if not isinstance(text, str):
            return False

        return min_length <= len(text.strip()) <= max_length

    @staticmethod
    def validate_numeric_range(
        value: Union[int, float],
        min_val: Optional[float] = None,
        max_val: Optional[float] = None,
    ) -> bool:
        """数値の範囲を検証"""
        if not isinstance(value, (int, float)):
            return False

        if min_val is not None and value < min_val:
            return False

        if max_val is not None and value > max_val:
            return False

        return True

    @staticmethod
    def sanitize_html_input(text: str) -> str:
        """HTMLインジェクション対策"""
        if not text:
            return ""

        # 基本的なHTMLエスケープ
        text = text.replace("<", "&lt;")
        text = text.replace(">", "&gt;")
        text = text.replace('"', "&quot;")
        text = text.replace("'", "&#x27;")
        text = text.replace("&", "&amp;")

        return text.strip()

    @staticmethod
    def validate_file_upload(
        file, allowed_extensions: List[str], max_size_mb: int = 5
    ) -> Dict[str, Any]:
        """ファイルアップロードの検証"""
        result = {"is_valid": True, "errors": []}

        if not file or not file.filename:
            result["is_valid"] = False
            result["errors"].append("ファイルが選択されていません")
            return result

        # 拡張子チェック
        if "." in file.filename:
            file_ext = file.filename.rsplit(".", 1)[1].lower()
        else:
            file_ext = ""

        if file_ext not in allowed_extensions:
            result["is_valid"] = False
            allowed_str = ", ".join(allowed_extensions)
            result["errors"].append(
                f"許可されていないファイル形式です。対応形式: {allowed_str}"
            )

        # ファイルサイズチェック
        file.seek(0, 2)  # ファイル末尾に移動
        file_size = file.tell()
        file.seek(0)  # ファイル先頭に戻す

        max_size_bytes = max_size_mb * 1024 * 1024
        if file_size > max_size_bytes:
            result["is_valid"] = False
            result["errors"].append(
                f"ファイルサイズが大きすぎます。上限: {max_size_mb}MB"
            )

        return result


class FormValidator:
    """フォームバリデーション"""

    @staticmethod
    def validate_user_registration(data: Dict[str, Any]) -> Dict[str, List[str]]:
        """ユーザー登録フォームの検証"""
        errors = {}

        # 名前の検証
        if not DataValidator.validate_text_length(data.get("name", ""), 2, 50):
            errors["name"] = ["名前は2文字以上50文字以内で入力してください"]

        # メールアドレスの検証
        if not DataValidator.validate_email(data.get("email", "")):
            errors["email"] = ["有効なメールアドレスを入力してください"]

        # パスワードの検証
        password_checks = DataValidator.validate_password(data.get("password", ""))
        password_errors = []

        if not password_checks["length_ok"]:
            password_errors.append("パスワードは8文字以上である必要があります")
        if not password_checks["has_upper"]:
            password_errors.append("パスワードには大文字を含める必要があります")
        if not password_checks["has_lower"]:
            password_errors.append("パスワードには小文字を含める必要があります")
        if not password_checks["has_digit"]:
            password_errors.append("パスワードには数字を含める必要があります")
        if not password_checks["no_common_patterns"]:
            password_errors.append("一般的なパスワードパターンは使用できません")

        if password_errors:
            errors["password"] = password_errors

        # パスワード確認の検証
        if data.get("password") != data.get("password_confirm"):
            errors["password_confirm"] = ["パスワードが一致しません"]

        return errors

    @staticmethod
    def validate_project_creation(data: Dict[str, Any]) -> Dict[str, List[str]]:
        """プロジェクト作成フォームの検証"""
        errors = {}

        # タイトルの検証
        if not DataValidator.validate_text_length(data.get("title", ""), 1, 100):
            errors["title"] = [
                "プロジェクトタイトルは1文字以上100文字以内で入力してください"
            ]

        # 説明の検証（任意）
        description = data.get("description", "")
        if description and len(description) > 1000:
            errors["description"] = ["説明は1000文字以内で入力してください"]

        return errors

    @staticmethod
    def validate_task_creation(data: Dict[str, Any]) -> Dict[str, List[str]]:
        """タスク作成フォームの検証"""
        errors = {}

        # タイトルの検証
        if not DataValidator.validate_text_length(data.get("title", ""), 1, 100):
            errors["title"] = ["タスクタイトルは1文字以上100文字以内で入力してください"]

        # 見積もり時間の検証
        estimated_hours = data.get("estimated_hours")
        if estimated_hours is not None:
            try:
                hours = float(estimated_hours)
                if not DataValidator.validate_numeric_range(hours, 0, 1000):
                    errors["estimated_hours"] = [
                        "見積もり時間は0以上1000以下で入力してください"
                    ]
            except (ValueError, TypeError):
                errors["estimated_hours"] = ["見積もり時間は数値で入力してください"]

        return errors


# 便利な関数
def validate_required_fields(
    data: Dict[str, Any], required_fields: List[str]
) -> List[str]:
    """必須フィールドの検証"""
    missing_fields = []
    for field in required_fields:
        if field not in data or not data[field] or str(data[field]).strip() == "":
            missing_fields.append(f"{field}は必須項目です")
    return missing_fields


def clean_and_validate_input(input_data: str, max_length: int = 255) -> str:
    """入力データのクリーンアップとバリデーション"""
    if not input_data:
        return ""

    # HTMLタグを除去
    cleaned = DataValidator.sanitize_html_input(input_data)

    # 長さチェック
    if len(cleaned) > max_length:
        raise ValidationError(f"入力データが長すぎます（最大{max_length}文字）")

    return cleaned
