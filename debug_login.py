"""
Debug script to diagnose login issues in the Redmine Clone application.
This script will:
1. Create a test database
2. Create test users
3. Test login functionality
4. Print detailed debug information
"""

import logging
import os
import sys

logging.basicConfig(
    level=logging.DEBUG, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

sys.path.append(os.path.dirname(os.path.abspath(__file__)))


def debug_login() -> None:
    """Debug login functionality."""
    logger.info("Starting login debugging...")

    try:
        from werkzeug.security import check_password_hash, generate_password_hash

        from app import create_app, db
        from app.user.model import User

        logger.info("Creating test app...")
        app = create_app(
            {"TESTING": True, "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:"}
        )

        with app.app_context():
            logger.info("Creating database tables...")
            db.create_all()

            logger.info("Creating test admin user...")
            admin = User(
                name="admin",
                email="admin@example.com",
                password=generate_password_hash("password"),
                role_id=1,  # Admin role
            )
            db.session.add(admin)
            db.session.commit()

            logger.info("Verifying user creation...")
            user = User.query.filter_by(email="admin@example.com").first()
            if user:
                logger.info(
                    f"User found: {user.name}, {user.email}, "
                    f"role_id={user.role_id}, is_admin={user.is_admin}"
                )

                logger.info("Testing password verification...")
                password_correct = check_password_hash(user.password, "password")
                logger.info(f"Password verification result: {password_correct}")

                logger.info("Testing has_permission method...")
                if hasattr(user, "has_permission"):
                    has_view_permission = user.has_permission("user:view")
                    logger.info(
                        f"User has 'user:view' permission: {has_view_permission}"
                    )
                else:
                    logger.error("User model does not have has_permission method!")
            else:
                logger.error("User not found after creation!")

            logger.info(
                "User model columns: %s", [c.name for c in User.__table__.columns]
            )

    except Exception as e:
        import traceback

        logger.error(f"Error during login debugging: {str(e)}")
        logger.error(traceback.format_exc())


if __name__ == "__main__":
    debug_login()
