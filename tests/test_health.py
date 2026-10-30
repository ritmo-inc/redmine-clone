"""/health（Render のヘルスチェック）のテスト"""

import pytest
from sqlalchemy.exc import OperationalError

from app import db

pytestmark = pytest.mark.day(19)  # 暫定（デプロイを教える Day。Phase 3.6 で確定）


def test_health_returns_ok_without_login(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json() == {"status": "ok"}


def test_health_returns_503_when_database_is_unreachable(client, monkeypatch):
    def broken_execute(*args, **kwargs):
        raise OperationalError("SELECT 1", {}, Exception("connection refused"))

    monkeypatch.setattr(db.session, "execute", broken_execute)
    response = client.get("/health")
    assert response.status_code == 503
    assert response.get_json() == {"status": "error", "database": "unavailable"}
