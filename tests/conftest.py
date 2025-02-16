import os
import tempfile

import pytest

from app import create_app, db
from app.seed import seed_test_data


@pytest.fixture
def app():
    """Create and configure a new app instance for each test."""
    # Create a temporary file to isolate the database for each test
    db_fd, db_path = tempfile.mkstemp()

    app = create_app(
        {
            "TESTING": True,
            "SQLALCHEMY_DATABASE_URI": f"sqlite:///{db_path}",
            "WTF_CSRF_ENABLED": False,
        }
    )

    # Create the database and load test data
    with app.app_context():
        db.create_all()
        seed_test_data()

    yield app

    # Close and remove the temporary database
    os.close(db_fd)
    os.unlink(db_path)


@pytest.fixture
def client(app):
    """A test client for the app."""
    return app.test_client()


@pytest.fixture
def runner(app):
    """A test runner for the app's Click commands."""
    return app.test_cli_runner()


@pytest.fixture
def auth_client(client):
    """A test client with authenticated user."""
    client.post("/login", data={"email": "user1@example.com", "password": "password"})
    return client


@pytest.fixture
def admin_client(client):
    """A test client with authenticated admin user."""
    client.post("/login", data={"email": "admin@example.com", "password": "password"})
    return client
