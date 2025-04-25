"""ユーザー関連のサービスレイヤー

ユーザーのビジネスロジックを提供します。
"""

from typing import Any, List, Optional, cast

from flask import current_app
from sqlalchemy import text
from werkzeug.security import check_password_hash, generate_password_hash

from app import db
from app.core.exceptions import ResourceNotFoundError
from app.core.service import BaseService
from app.project.model import Project, project_members
from app.user.model import User


class UserService(BaseService):
    """ユーザー関連のサービス"""

    model_class = User

    @classmethod
    def authenticate(cls, email: str, password: str) -> Optional[User]:
        """ユーザー認証

        Args:
            email: メールアドレス
            password: パスワード

        Returns:
            認証されたユーザー、認証失敗時はNone
        """
        try:
            current_app.logger.info(f"Authenticating user with email: {email}")

            try:
                import os
                import sqlite3

                from flask import session

                db_uri = current_app.config.get("SQLALCHEMY_DATABASE_URI", "Unknown")
                current_app.logger.info(f"Database URI during authentication: {db_uri}")

                base_dir = os.path.abspath(
                    os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
                )
                db_path = os.path.join(base_dir, "instance", "site.db")
                current_app.logger.info(f"Direct SQLite path: {db_path}")

                if not os.path.exists(db_path):
                    current_app.logger.error(
                        f"Database file does not exist at {db_path}"
                    )
                    return None

                conn = sqlite3.connect(db_path)
                cursor = conn.cursor()

                cursor.execute(
                    "SELECT id, name, email, password FROM user WHERE email = ?",
                    (email,),
                )
                user_data = cursor.fetchone()

                if not user_data:
                    current_app.logger.info(
                        f"User with email {email} not found in database"
                    )
                    conn.close()
                    return None

                user_id, user_name, user_email, hashed_password = user_data

                if check_password_hash(hashed_password, password):
                    current_app.logger.info(
                        f"Password check successful for user ID: {user_id}"
                    )

                    user = User.query.get(user_id)

                    session["user_id"] = user_id
                    session["user_name"] = user_name
                    session["user_email"] = user_email

                    conn.close()
                    if user is not None:
                        return cast(User, user)
                    return None

                current_app.logger.info("Authentication failed: invalid password")
                conn.close()
                return None

            except Exception as db_error:
                current_app.logger.error(
                    f"Direct database connection error: {str(db_error)}"
                )
                current_app.logger.error(f"Error type: {type(db_error).__name__}")

                fallback_user: Optional[User] = User.query.filter_by(
                    email=email
                ).first()
                current_app.logger.info(
                    f"Fallback query - User found: {fallback_user is not None}"
                )

                if fallback_user and check_password_hash(
                    fallback_user.password, password
                ):
                    current_app.logger.info(
                        f"Fallback - Password check successful for user: {fallback_user.id}"
                    )

                    from flask import session

                    session["user_id"] = fallback_user.id
                    session["user_name"] = fallback_user.name
                    session["user_email"] = fallback_user.email

                    return fallback_user

                return None

        except Exception as e:
            current_app.logger.error(f"Authentication error: {str(e)}")
            current_app.logger.error(f"Error type: {type(e).__name__}")

            import traceback

            current_app.logger.error(
                f"Authentication stack trace: {traceback.format_exc()}"
            )

            return None

    @classmethod
    def create_user(
        cls,
        name: str,
        email: str,
        password: str,
        department: Optional[str] = None,
        is_admin: bool = False,
    ) -> User:
        """ユーザーを作成

        Args:
            name: ユーザー名
            email: メールアドレス
            password: パスワード
            department: 部署
            is_admin: 管理者かどうか

        Returns:
            作成されたユーザー
        """
        try:
            current_app.logger.info(f"Creating user with name: {name}, email: {email}")

            try:
                db_uri = current_app.config.get("SQLALCHEMY_DATABASE_URI", "Unknown")
                current_app.logger.info(f"Database URI: {db_uri}")

                result = db.session.execute(text("SELECT 1")).scalar()
                current_app.logger.info(f"Database connection test: {result}")
            except Exception as db_error:
                current_app.logger.error(f"Database connection error: {str(db_error)}")
                current_app.logger.error(
                    f"Database error type: {type(db_error).__name__}"
                )
                raise

            user = User(
                name=name, email=email, department=department, is_admin=is_admin
            )
            user.password = generate_password_hash(
                password, method="pbkdf2:sha256:100000"
            )

            current_app.logger.info("Adding user to database session")
            db.session.add(user)

            current_app.logger.info("Committing database session")
            db.session.commit()

            current_app.logger.info(f"User created successfully with ID: {user.id}")
            return user
        except Exception as e:
            db.session.rollback()
            current_app.logger.error(f"User creation error: {str(e)}")
            current_app.logger.error(f"Error type: {type(e).__name__}")
            current_app.logger.error(f"Error details: {repr(e)}")

            import traceback

            current_app.logger.error(f"Stack trace: {traceback.format_exc()}")

            raise

    @classmethod
    def get_user_projects(cls, user_id: int) -> List[Project]:
        """ユーザーが参加しているプロジェクトを取得

        Args:
            user_id: ユーザーID

        Returns:
            プロジェクトのリスト
        """
        user = cls.get_by_id(user_id)

        if user.is_admin:
            return cast(List[Project], Project.query.all())

        return cast(
            List[Project],
            Project.query.join(project_members)
            .filter(project_members.c.user_id == user_id)
            .all(),
        )

    @classmethod
    def has_permission(cls, user_id: int, permission: str) -> bool:
        """ユーザーが指定された権限を持っているかチェック

        Args:
            user_id: ユーザーID
            permission: チェックする権限名

        Returns:
            権限を持っている場合はTrue
        """
        user = cls.get_by_id(user_id)

        if user.is_admin:
            return True

        user_permissions = {
            "create_project": True,  # すべてのユーザーがプロジェクトを作成可能
            "edit_project": False,  # プロジェクト作成者のみが編集可能（ProjectServiceで確認）
            "delete_project": False,  # プロジェクト作成者のみが削除可能（ProjectServiceで確認）
            "create_task": True,  # すべてのユーザーがタスクを作成可能
            "edit_task": False,  # タスク作成者または割当先ユーザーのみ（TaskServiceで確認）
            "delete_task": False,  # タスク作成者のみ（TaskServiceで確認）
            "view_reports": False,  # 管理者のみがレポートを閲覧可能
            "manage_users": False,  # 管理者のみがユーザーを管理可能
        }

        return user_permissions.get(permission, False)

    @classmethod
    def can_edit_project(cls, user_id: int, project_id: int) -> bool:
        """ユーザーが指定されたプロジェクトを編集できるかチェック

        Args:
            user_id: ユーザーID
            project_id: プロジェクトID

        Returns:
            編集権限がある場合はTrue
        """
        user = cls.get_by_id(user_id)
        project = Project.query.get(project_id)

        if not project:
            raise ResourceNotFoundError(f"Project with id {project_id} not found")

        if user.is_admin:
            return True

        if project.created_by == user_id:
            return True

        return False

    @classmethod
    def get_active_tasks(cls, user_id: int) -> List[Any]:
        """ユーザーの未完了タスク一覧を取得

        Args:
            user_id: ユーザーID

        Returns:
            未完了タスクのリスト
        """
        user = cls.get_by_id(user_id)
        try:
            tasks = list(user.tasks)
            return [task for task in tasks if not task.is_completed]
        except (TypeError, AttributeError):
            current_app.logger.error("ユーザーのタスク取得中にエラーが発生しました")
            return []

    @classmethod
    def get_completed_tasks(cls, user_id: int) -> List[Any]:
        """ユーザーの完了済みタスク一覧を取得

        Args:
            user_id: ユーザーID

        Returns:
            完了済みタスクのリスト
        """
        user = cls.get_by_id(user_id)
        try:
            tasks = list(user.tasks)
            return [task for task in tasks if task.is_completed]
        except (TypeError, AttributeError):
            current_app.logger.error("ユーザーのタスク取得中にエラーが発生しました")
            return []

    @classmethod
    def get_all_active_users(cls) -> List[User]:
        """アクティブなユーザー一覧を取得

        Returns:
            アクティブなユーザーのリスト
        """
        return cast(List[User], User.query.filter_by(is_active=True).all())
