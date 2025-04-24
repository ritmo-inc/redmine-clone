"""サービスレイヤーの基底クラス

モデルからビジネスロジックを分離するためのサービスレイヤーを提供します。
"""

from typing import Any, Dict, Generic, List, Type, TypeVar, cast

from flask import current_app
from sqlalchemy.exc import SQLAlchemyError

from app import db
from app.core.exceptions import DatabaseError, ResourceNotFoundError

M = TypeVar("M", bound=Any)


class BaseService(Generic[M]):
    """サービスの基底クラス"""

    model_class: Type["db.Model"]  # type: ignore

    @classmethod
    def get_by_id(cls, id: int) -> M:
        """IDによるモデルの取得

        Args:
            id: 取得するモデルのID

        Returns:
            取得したモデルインスタンス

        Raises:
            ResourceNotFoundError: モデルが見つからない場合
        """
        instance: Any = cls.model_class.query.get(id)
        if instance is None:
            raise ResourceNotFoundError(
                f"{cls.model_class.__name__} with id {id} not found"
            )
        return cast(M, instance)

    @classmethod
    def get_all(cls, **filters: Any) -> List[M]:
        """全てのモデルインスタンスを取得

        Args:
            **filters: フィルタ条件

        Returns:
            モデルインスタンスのリスト
        """
        query = cls.model_class.query
        if filters:
            query = query.filter_by(**filters)
        return cast(List[M], query.all())

    @classmethod
    def create(cls, data: Dict[str, Any]) -> M:
        """新しいモデルインスタンスを作成

        Args:
            data: モデルの属性データ

        Returns:
            作成されたモデルインスタンス

        Raises:
            ValidationError: バリデーションエラーの場合
            DatabaseError: データベースエラーの場合
        """
        try:
            instance: Any = cls.model_class(**data)
            db.session.add(instance)
            db.session.commit()
            return cast(M, instance)
        except SQLAlchemyError as e:
            db.session.rollback()
            current_app.logger.error(f"Database error: {str(e)}")
            raise DatabaseError(
                f"Failed to create {cls.model_class.__name__}: {str(e)}"
            )

    @classmethod
    def update(cls, id: int, data: Dict[str, Any]) -> M:
        """モデルインスタンスを更新

        Args:
            id: 更新するモデルのID
            data: 更新するデータ

        Returns:
            更新されたモデルインスタンス

        Raises:
            ResourceNotFoundError: モデルが見つからない場合
            ValidationError: バリデーションエラーの場合
            DatabaseError: データベースエラーの場合
        """
        instance: Any = cls.get_by_id(id)
        try:
            for key, value in data.items():
                setattr(instance, key, value)
            db.session.commit()
            return cast(M, instance)
        except SQLAlchemyError as e:
            db.session.rollback()
            current_app.logger.error(f"Database error: {str(e)}")
            raise DatabaseError(
                f"Failed to update {cls.model_class.__name__}: {str(e)}"
            )

    @classmethod
    def delete(cls, id: int) -> bool:
        """モデルインスタンスを削除

        Args:
            id: 削除するモデルのID

        Returns:
            削除が成功したかどうか

        Raises:
            ResourceNotFoundError: モデルが見つからない場合
            DatabaseError: データベースエラーの場合
        """
        instance: Any = cls.get_by_id(id)
        try:
            db.session.delete(instance)
            db.session.commit()
            return True
        except SQLAlchemyError as e:
            db.session.rollback()
            current_app.logger.error(f"Database error: {str(e)}")
            raise DatabaseError(
                f"Failed to delete {cls.model_class.__name__}: {str(e)}"
            )
