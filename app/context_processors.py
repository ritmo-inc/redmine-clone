"""Context processors for Flask templates"""

from flask import session

from app.user.model import User


def inject_user() -> dict:
    """Inject user object into template context"""

    def get_user(user_id: int | None) -> User | None:
        """Get user by ID"""
        if not user_id:
            return None
        user = User.query.get(user_id)
        if user is not None:
            return user  # type: ignore
        return None

    return {
        "get_user": get_user,
        "current_user": (
            get_user(session.get("user_id")) if session.get("user_id") else None
        ),
    }
