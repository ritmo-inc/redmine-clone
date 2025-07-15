"""
自動保存・下書き機能 - 初心者に優しい機能

入力中のデータを失わないための自動保存機能を提供
"""

import json
from datetime import datetime
from typing import Any, Dict, Optional

from flask import current_app, session
from sqlalchemy import Column, DateTime, Integer, String, Text
from sqlalchemy.ext.declarative import declarative_base

from app import db

Base = declarative_base()


class DraftData(db.Model):
    """下書きデータを保存するテーブル"""

    __tablename__ = "draft_data"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, nullable=False)
    form_type = Column(String(50), nullable=False)  # 'task', 'project', etc.
    form_key = Column(String(100), nullable=False)  # フォームの識別子
    form_data = Column(Text, nullable=False)  # JSON形式の下書きデータ
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self) -> Dict[str, Any]:
        """辞書形式で返す"""
        return {
            "id": self.id,
            "user_id": self.user_id,
            "form_type": self.form_type,
            "form_key": self.form_key,
            "form_data": json.loads(self.form_data),
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }


class AutoSaveManager:
    """自動保存機能の管理クラス"""

    @staticmethod
    def save_draft(
        user_id: int, form_type: str, form_key: str, form_data: Dict[str, Any]
    ) -> bool:
        """下書きデータを保存"""
        try:
            # 既存の下書きを検索
            existing_draft = DraftData.query.filter_by(
                user_id=user_id, form_type=form_type, form_key=form_key
            ).first()

            if existing_draft:
                # 既存の下書きを更新
                existing_draft.form_data = json.dumps(form_data, ensure_ascii=False)
                existing_draft.updated_at = datetime.utcnow()
            else:
                # 新しい下書きを作成
                new_draft = DraftData(
                    user_id=user_id,
                    form_type=form_type,
                    form_key=form_key,
                    form_data=json.dumps(form_data, ensure_ascii=False),
                )
                db.session.add(new_draft)

            db.session.commit()
            return True
        except Exception as e:
            current_app.logger.error(f"Draft save error: {e}")
            db.session.rollback()
            return False

    @staticmethod
    def load_draft(
        user_id: int, form_type: str, form_key: str
    ) -> Optional[Dict[str, Any]]:
        """下書きデータを読み込み"""
        try:
            draft = DraftData.query.filter_by(
                user_id=user_id, form_type=form_type, form_key=form_key
            ).first()

            if draft:
                return json.loads(draft.form_data)
            return None
        except Exception as e:
            current_app.logger.error(f"Draft load error: {e}")
            return None

    @staticmethod
    def delete_draft(user_id: int, form_type: str, form_key: str) -> bool:
        """下書きデータを削除"""
        try:
            draft = DraftData.query.filter_by(
                user_id=user_id, form_type=form_type, form_key=form_key
            ).first()

            if draft:
                db.session.delete(draft)
                db.session.commit()
            return True
        except Exception as e:
            current_app.logger.error(f"Draft delete error: {e}")
            db.session.rollback()
            return False

    @staticmethod
    def get_user_drafts(user_id: int, form_type: str = None) -> list:
        """ユーザーの下書き一覧を取得"""
        try:
            query = DraftData.query.filter_by(user_id=user_id)
            if form_type:
                query = query.filter_by(form_type=form_type)

            drafts = query.order_by(DraftData.updated_at.desc()).all()
            return [draft.to_dict() for draft in drafts]
        except Exception as e:
            current_app.logger.error(f"Get drafts error: {e}")
            return []

    @staticmethod
    def cleanup_old_drafts(days_old: int = 30) -> int:
        """古い下書きを削除（バックグラウンドタスク用）"""
        try:
            from datetime import timedelta

            cutoff_date = datetime.utcnow() - timedelta(days=days_old)

            old_drafts = DraftData.query.filter(
                DraftData.updated_at < cutoff_date
            ).all()

            count = len(old_drafts)
            for draft in old_drafts:
                db.session.delete(draft)

            db.session.commit()
            return count
        except Exception as e:
            current_app.logger.error(f"Cleanup drafts error: {e}")
            db.session.rollback()
            return 0


class FormHelper:
    """フォームの便利機能を提供"""

    @staticmethod
    def generate_form_key(form_type: str, resource_id: Optional[int] = None) -> str:
        """フォームの識別キーを生成"""
        if resource_id:
            return f"{form_type}_{resource_id}"
        else:
            return f"{form_type}_new"

    @staticmethod
    def prepare_form_data_for_autosave(form_data: Dict[str, Any]) -> Dict[str, Any]:
        """自動保存用のフォームデータを準備"""
        # CSRFトークンなどの不要なデータを除外
        excluded_fields = {"csrf_token", "submit"}

        cleaned_data = {}
        for key, value in form_data.items():
            if key not in excluded_fields:
                # 値が空でない場合のみ保存
                if value and (isinstance(value, str) and value.strip()):
                    cleaned_data[key] = value
                elif value and not isinstance(value, str):
                    cleaned_data[key] = value

        return cleaned_data

    @staticmethod
    def merge_draft_with_form(form, draft_data: Dict[str, Any]) -> None:
        """下書きデータをフォームにマージ"""
        for field_name, value in draft_data.items():
            if hasattr(form, field_name):
                field = getattr(form, field_name)
                try:
                    field.data = value
                except Exception as e:
                    current_app.logger.warning(f"Failed to set field {field_name}: {e}")


# JavaScript用のヘルパー関数
def get_autosave_config() -> Dict[str, Any]:
    """自動保存設定をJavaScript用に取得"""
    return {
        "enabled": True,
        "interval": 30,  # 30秒間隔で自動保存
        "max_drafts": 10,  # 最大10個までの下書きを保持
        "message": {
            "saved": "下書きを保存しました",
            "save_failed": "下書きの保存に失敗しました",
            "loaded": "下書きを読み込みました",
            "confirm_discard": "下書きがあります。読み込みますか？",
        },
    }


# セッション用の一時保存機能（データベースを使わない軽量版）
class SessionDraftManager:
    """セッションベースの下書き管理（軽量版）"""

    @staticmethod
    def save_to_session(form_key: str, form_data: Dict[str, Any]) -> None:
        """セッションに下書きを保存"""
        if "drafts" not in session:
            session["drafts"] = {}

        session["drafts"][form_key] = {
            "data": form_data,
            "timestamp": datetime.utcnow().isoformat(),
        }
        session.modified = True

    @staticmethod
    def load_from_session(form_key: str) -> Optional[Dict[str, Any]]:
        """セッションから下書きを読み込み"""
        if "drafts" not in session:
            return None

        draft = session["drafts"].get(form_key)
        if draft:
            return draft["data"]
        return None

    @staticmethod
    def clear_from_session(form_key: str) -> None:
        """セッションから下書きを削除"""
        if "drafts" in session and form_key in session["drafts"]:
            del session["drafts"][form_key]
            session.modified = True

    @staticmethod
    def get_session_drafts() -> Dict[str, Any]:
        """セッション内の全下書きを取得"""
        return session.get("drafts", {})


# テンプレート用のヘルパー関数
def has_draft(user_id: int, form_type: str, form_key: str) -> bool:
    """下書きが存在するかチェック"""
    draft = AutoSaveManager.load_draft(user_id, form_type, form_key)
    return draft is not None


def get_draft_info(
    user_id: int, form_type: str, form_key: str
) -> Optional[Dict[str, Any]]:
    """下書き情報を取得"""
    try:
        draft = DraftData.query.filter_by(
            user_id=user_id, form_type=form_type, form_key=form_key
        ).first()

        if draft:
            return {
                "exists": True,
                "updated_at": draft.updated_at,
                "form_data": json.loads(draft.form_data),
            }
        return {"exists": False}
    except Exception:
        return {"exists": False}
