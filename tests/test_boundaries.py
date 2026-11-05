"""境目の値と、直したことが元に戻ったら落ちることを押さえるテスト（PR #145 の監査の指摘）"""

from pathlib import Path

import pytest

from app import db
from tests.conftest import TestDataFactory

NAME_OK = "a" * 50
NAME_NG = "a" * 51
EMAIL_OK = "a" * 108 + "@example.com"  # ちょうど 120 文字
EMAIL_NG = "a" * 109 + "@example.com"  # 121 文字


def _register(client, name, email):
    return client.post(
        "/register",
        data={
            "name": name,
            "email": email,
            "password": "password123",
            "password_confirm": "password123",
        },
    )


def _login_user(client):
    # Day 12 にはまだ /register が無いので、表に直接1人入れる
    user = TestDataFactory.create_user(email="taro@example.com")
    user.set_password("password123")
    TestDataFactory.commit()


@pytest.mark.day(12)
@pytest.mark.parametrize(
    "next_url", ["///evil.example/", "/\x00/evil.example/", "/\x7f", "/\x0b/evil"]
)
def test_login_refuses_more_outside_next(client, next_url):
    # / が3本・表示できない文字を含む next はトップへ戻す
    _login_user(client)
    response = client.post(
        "/login",
        query_string={"next": next_url},
        data={"email": "taro@example.com", "password": "password123"},
    )
    assert response.status_code == 302
    assert response.headers["Location"] == "/"


@pytest.mark.day(12)
def test_login_keeps_inside_next_with_japanese(client):
    # 日本語を含むサイトの中のパスは isprintable() が真なので、そのまま戻す
    _login_user(client)
    response = client.post(
        "/login",
        query_string={"next": "/profile?q=原稿"},
        data={"email": "taro@example.com", "password": "password123"},
    )
    assert response.status_code == 302
    assert response.headers["Location"].startswith("/profile?q=")


@pytest.mark.day(13)
def test_register_email_boundary(client):
    from app.models.user import User

    assert _register(client, "taro", EMAIL_NG).status_code == 200
    assert db.session.execute(db.select(User)).first() is None
    assert _register(client, "taro", EMAIL_OK).status_code == 302
    assert db.session.execute(db.select(User.email)).scalar_one() == EMAIL_OK


@pytest.mark.day(13)
@pytest.mark.parametrize(
    "name,email,saved",
    [
        (NAME_OK, "taro@example.com", True),
        (NAME_NG, "taro@example.com", False),
        ("taro", EMAIL_OK, True),
        ("taro", EMAIL_NG, False),
    ],
)
def test_edit_profile_length_boundary(client, name, email, saved):
    from app.models.user import User

    _register(client, "taro", "taro@example.com")
    client.post("/login", data={"email": "taro@example.com", "password": "password123"})
    response = client.post("/profile/edit", data={"name": name, "email": email})
    assert response.status_code == (302 if saved else 200)
    db.session.expire_all()
    user = db.session.execute(db.select(User)).scalar_one()
    expected = (name, email) if saved else ("taro", "taro@example.com")
    assert (user.name, user.email) == expected


@pytest.mark.day(25)
@pytest.mark.parametrize(
    "name,email,saved",
    [
        (NAME_OK, "member@example.com", True),
        (NAME_NG, "member@example.com", False),
        ("member", EMAIL_OK, True),
        ("member", EMAIL_NG, False),
    ],
)
def test_admin_edit_user_length_boundary(client, scenario, name, email, saved):
    from app.models.user import User

    scenario.login(client, "admin")
    response = client.post(
        f"/users/{scenario.member_id}/edit", data={"name": name, "email": email}
    )
    assert response.status_code == (302 if saved else 200)
    db.session.expire_all()
    user = db.session.get(User, scenario.member_id)
    expected = (name, email) if saved else ("member", "member@example.com")
    assert (user.name, user.email) == expected


@pytest.mark.day(27)
@pytest.mark.parametrize("query", ["status=xyz", "priority=abc", "date_from=abc"])
def test_value_outside_the_choices_does_not_query_tasks(client, scenario, query):
    # SQLite では status=xyz で検索しても 0 件になるだけなので、件数では区別できない。
    # validate() が断ったら task の表を読む SQL が1本も流れないことで確かめる
    from sqlalchemy import event

    scenario.login(client, "member")
    statements = []

    def record(conn, cursor, statement, params, context, executemany):
        statements.append(statement)

    event.listen(db.engine, "before_cursor_execute", record)
    try:
        assert client.get(f"/search/?keyword=report&{query}").status_code == 200
    finally:
        event.remove(db.engine, "before_cursor_execute", record)
    assert not [s for s in statements if "FROM task" in s]


@pytest.mark.day(27)
def test_valid_search_does_query_tasks(client, scenario):
    # 上のテストの裏返し。正しい条件なら task の表を読む
    from sqlalchemy import event

    scenario.login(client, "member")
    statements = []

    def record(conn, cursor, statement, params, context, executemany):
        statements.append(statement)

    event.listen(db.engine, "before_cursor_execute", record)
    try:
        html = client.get("/search/?keyword=report&status=todo").get_data(as_text=True)
    finally:
        event.remove(db.engine, "before_cursor_execute", record)
    assert [s for s in statements if "FROM task" in s]
    assert "Write report" in html


CONFIRM = "このプロジェクトを、中のタスクも一緒に削除します。取り消せません。"


@pytest.mark.day(18)
def test_project_list_delete_confirm_says_tasks_go_too(client, scenario):
    scenario.login(client, "member")
    assert CONFIRM in client.get("/projects/").get_data(as_text=True)


@pytest.mark.day(22)
def test_project_detail_delete_confirm_says_tasks_go_too(client, scenario):
    scenario.login(client, "member")
    html = client.get(f"/projects/{scenario.project_id}/").get_data(as_text=True)
    assert CONFIRM in html
    assert "タスクがあるプロジェクトは削除できません" not in html


@pytest.mark.day(23)
def test_comment_edit_form_has_no_cancel_field(app):
    # 編集画面のキャンセルはタスク詳細へのリンク。使わない cancel の欄を置かない
    from app.forms.comment import CommentEditForm

    with app.test_request_context():
        form = CommentEditForm(meta={"csrf": False})
    assert "cancel" not in form._fields


@pytest.mark.day(23)
def test_migrations_chain_matches_models(tmp_path):
    # テストの DB は create_all() で作るので、migrations の連鎖は通らない。
    # 空の SQLite に upgrade して、モデルとの差が無いことを確かめる
    from alembic.autogenerate import compare_metadata
    from alembic.migration import MigrationContext
    from flask_migrate import upgrade

    from app import create_app

    app = create_app(
        {
            "TESTING": True,
            "SQLALCHEMY_DATABASE_URI": f"sqlite:///{tmp_path / 'm.db'}",
            "SECRET_KEY": "test-secret-key",
        },
        instance_path=str(tmp_path / "instance"),
    )
    migrations = Path(__file__).resolve().parent.parent / "migrations"
    with app.app_context():
        upgrade(directory=str(migrations))
        with db.engine.connect() as conn:
            context = MigrationContext.configure(conn)
            assert compare_metadata(context, db.metadata) == []


@pytest.mark.day(13)
def test_register_refuses_name_that_matches_after_strip(client):
    # 登録の重複検査が、保存するのと同じ（空白を落とした）値を見る
    from app.models.user import User

    _register(client, "Taro", "taro@example.com")
    response = _register(client, "Taro ", "taro2@example.com")
    assert response.status_code == 200
    assert "このユーザー名は既に使用されています。" in response.get_data(as_text=True)
    assert db.session.execute(db.select(User)).scalars().all()[0].name == "Taro"
    assert len(db.session.execute(db.select(User)).scalars().all()) == 1


@pytest.mark.day(13)
def test_register_counts_email_length_after_lower(client):
    # "İ" は小文字にすると2文字になる。小文字にした後で 120 文字を超えるなら断る
    from app.models.user import User

    email = "İ" * 60 + "@example.com"  # 72 文字、小文字にすると 132 文字
    assert len(email.lower()) > 120
    assert _register(client, "taro", email).status_code == 200
    assert db.session.execute(db.select(User)).first() is None


@pytest.mark.day(13)
@pytest.mark.parametrize("bad", ["\x00", "\x01", "\x0b", "\x1f", "\x7f"])
def test_register_rejects_control_chars(client, bad):
    # 不具合16: PostgreSQL は文字列の値に \x00 を受け付けず、保存や検索の問い合わせが
    # 500 になる。SQLite では通るので、入口（AppForm の検証）で制御文字を断る
    from app.models.user import User

    assert _register(client, f"ta{bad}ro", "ok@example.com").status_code == 200
    assert db.session.execute(db.select(User)).first() is None


@pytest.mark.day(18)
def test_create_project_rejects_control_chars(client, scenario):
    # プロジェクト名に制御文字が入るとフォームが断り、何も保存しない
    from app.models.project import Project

    scenario.login(client, "member")
    response = client.post(
        "/projects/create/",
        data={"name": "bad\x00name", "description": "ok", "status": "active"},
    )
    assert response.status_code == 200
    assert (
        db.session.execute(db.select(db.func.count()).select_from(Project)).scalar_one()
        == 1
    )


@pytest.mark.day(18)
def test_create_project_allows_newlines_in_description(client, scenario):
    # 説明（複数行の欄）の改行・タブは普通の入力なので、そのまま保存する
    from app.models.project import Project

    scenario.login(client, "member")
    description = "1行目\n2行目\tインデント"
    response = client.post(
        "/projects/create/",
        data={"name": "multiline", "description": description, "status": "active"},
    )
    assert response.status_code == 302
    assert (
        db.session.execute(
            db.select(Project.description).filter_by(name="multiline")
        ).scalar_one()
        == description
    )


@pytest.mark.day(24)
def test_add_comment_rejects_control_chars(client, scenario):
    # コメント本文の制御文字はフォームが断る。タスクの詳細へ戻り、何も保存しない
    from app.models.comment import Comment

    scenario.login(client, "member")
    response = client.post(
        "/comments/add",
        data={"task_id": str(scenario.task_id), "content": "bad\x00comment"},
    )
    assert response.status_code == 302
    assert db.session.execute(db.select(Comment)).first() is None


@pytest.mark.day(27)
def test_search_rejects_control_chars(client, scenario, app):
    # URL の keyword に制御文字が入ると AppForm が断る。ルートは form.validate() を
    # 通るので、断られた keyword では検索を実行せず 500 にもならない
    from flask import request

    from app.forms.search import SearchForm

    with app.test_request_context("/search/", query_string={"keyword": "a\x00b"}):
        form = SearchForm(request.args, meta={"csrf": False})
        # ルートの setup_form_choices と同じく、選択肢を先に入れる（空は Optional が先に通す）
        form.project_id.choices = [(scenario.project_id, "Alpha Project")]
        form.assigned_to.choices = [(0, "担当者を選択"), (scenario.member_id, "member")]
        assert form.validate() is False
        assert "使えない文字が入っています。" in form.keyword.errors

    scenario.login(client, "member")
    assert client.get("/search/", query_string={"keyword": "a\x00b"}).status_code == 200
