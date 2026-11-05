"""ユーザー一覧（管理者）・ユーザー詳細・プロフィールのテスト"""

import pytest

from app import db


@pytest.mark.day(25)
def test_admin_sees_user_list_with_links(client, scenario):
    # 修正前は未定義の user.admin_edit_user で例外になり、一覧が一度も表示されなかった
    scenario.login(client, "admin")
    response = client.get("/users")
    assert response.status_code == 200
    html = response.get_data(as_text=True)
    assert "member@example.com" in html
    # edit_user は /user/<id>/edit と /users/<id>/edit の2本の rule を持つ。url_for はどちらかを返す
    assert f"/{scenario.member_id}/edit" in html


@pytest.mark.day(25)
def test_user_list_filters(client, scenario):
    scenario.login(client, "admin")
    html = client.get("/users?role=admin").get_data(as_text=True)
    assert "admin@example.com" in html and "member@example.com" not in html
    html = client.get("/users?keyword=outs").get_data(as_text=True)
    assert "outsider@example.com" in html and "member@example.com" not in html


@pytest.mark.day(25)
def test_non_admin_is_redirected_from_user_list(client, scenario):
    scenario.login(client, "member")
    response = client.get("/users")
    assert response.status_code == 302
    # 後の Day に作る dashboard ではなく、最初からある main.index（トップ）へ戻す（S18）
    assert response.headers["Location"] == "/"


@pytest.mark.day(25)
def test_user_detail_page(client, scenario):
    scenario.login(client, "admin")
    response = client.get(f"/user/{scenario.member_id}")
    assert response.status_code == 200
    assert "member@example.com" in response.get_data(as_text=True)


@pytest.mark.day(16)
def test_profile_and_edit_profile(client, scenario):
    # 修正前は user/profile.html・user/edit_profile.html が無く 500
    from app.models.user import User

    scenario.login(client, "member")
    assert client.get("/profile").status_code == 200
    assert client.get("/profile/edit").status_code == 200
    response = client.post(
        "/profile/edit", data={"name": "member2", "email": "member2@example.com"}
    )
    assert response.status_code == 302
    db.session.expire_all()
    user = db.session.get(User, scenario.member_id)
    assert (user.name, user.email) == ("member2", "member2@example.com")


@pytest.mark.day(16)
def test_edit_profile_rejects_duplicate_email(client, scenario):
    from app.models.user import User

    scenario.login(client, "member")
    response = client.post(
        "/profile/edit", data={"name": "member", "email": "admin@example.com"}
    )
    assert response.status_code == 200
    db.session.expire_all()
    assert db.session.get(User, scenario.member_id).email == "member@example.com"


@pytest.mark.day(13)
def test_edit_profile_rejects_duplicate_name(client):
    # 修正前は user.name の UNIQUE 制約で IntegrityError になり 500 を返していた
    from app.models.user import User

    for name in ("taro", "hanako"):
        client.post(
            "/register",
            data={
                "name": name,
                "email": f"{name}@example.com",
                "password": "password123",
                "password_confirm": "password123",
            },
        )
    client.post(
        "/login", data={"email": "hanako@example.com", "password": "password123"}
    )
    response = client.post(
        "/profile/edit", data={"name": "taro", "email": "hanako@example.com"}
    )
    assert response.status_code == 200
    assert "このユーザー名は既に使用されています。" in response.get_data(as_text=True)
    db.session.expire_all()
    names = db.session.execute(db.select(User.name).order_by(User.name)).scalars()
    assert list(names) == ["hanako", "taro"]


@pytest.mark.day(13)
def test_register_stores_name_without_html_escape(client):
    # 保存時にエスケープすると、表示時の自動エスケープと二重になって &amp; が画面に出る
    from app.models.user import User

    client.post(
        "/register",
        data={
            "name": "A&B",
            "email": "ab@example.com",
            "password": "password123",
            "password_confirm": "password123",
        },
    )
    user = db.session.execute(
        db.select(User).filter_by(email="ab@example.com")
    ).scalar_one()
    assert user.name == "A&B"


@pytest.mark.day(21)
def test_project_name_is_escaped_once(client, scenario):
    from app.models.project import Project

    scenario.login(client, "member")
    client.post(
        "/projects/create/",
        data={"name": "R&D <x>", "description": "", "status": "active"},
    )
    project = db.session.execute(
        db.select(Project).filter(Project.name.like("R&D%"))
    ).scalar_one()
    assert project.name == "R&D <x>"
    html = client.get(f"/projects/{project.id}/").get_data(as_text=True)
    assert "R&amp;D &lt;x&gt;" in html
    assert "&amp;amp;" not in html


@pytest.mark.day(16)
@pytest.mark.parametrize(
    "data",
    [
        {"name": "x1", "email": "bad", "password": "password123"},
        {"name": "x2", "email": "x2@example.com", "password": "short"},
        {"name": "x3", "email": "member@example.com", "password": "password123"},
    ],
    ids=["email-format", "password-length", "email-taken"],
)
def test_register_rejects_invalid_input(client, scenario, data):
    # RegistrationForm の検証（形式・長さ・重複）で弾き、ユーザーは増えない（S11・S5）
    from app.models.user import User

    before = db.session.scalar(db.select(db.func.count(User.id)))
    response = client.post(
        "/register", data={**data, "password_confirm": data["password"]}
    )
    assert response.status_code == 200
    assert db.session.scalar(db.select(db.func.count(User.id))) == before


@pytest.mark.day(13)
def test_register_rejects_mismatched_password_confirm(client):
    response = client.post(
        "/register",
        data={
            "name": "mismatch",
            "email": "mismatch@example.com",
            "password": "password123",
            "password_confirm": "password124",
        },
    )
    assert response.status_code == 200
    assert "パスワードが一致しません" in response.get_data(as_text=True)


@pytest.mark.day(16)
def test_login_with_malformed_email_does_not_log_in(client, scenario):
    response = client.post("/login", data={"email": "member", "password": "testpass"})
    assert response.status_code == 200
    assert client.get("/profile").status_code == 302


@pytest.mark.day(13)
def test_edit_profile_rejects_too_long_name(client):
    # 修正前は name の列（120文字）を超えると PostgreSQL が保存で断り 500 を返していた。
    # scenario は Task を作るので Day 16 より前では使えない。/register で1人作る
    from app.models.user import User

    client.post(
        "/register",
        data={
            "name": "taro",
            "email": "taro@example.com",
            "password": "password123",
            "password_confirm": "password123",
        },
    )
    client.post("/login", data={"email": "taro@example.com", "password": "password123"})
    response = client.post(
        "/profile/edit", data={"name": "a" * 121, "email": "taro@example.com"}
    )
    assert response.status_code == 200
    assert "名前は50文字以内" in response.get_data(as_text=True)
    db.session.expire_all()
    assert db.session.execute(db.select(User.name)).scalar_one() == "taro"


@pytest.mark.day(13)
def test_register_rejects_too_long_email(client):
    from app.models.user import User

    response = client.post(
        "/register",
        data={
            "name": "taro",
            "email": "a" * 110 + "@example.com",
            "password": "password123",
            "password_confirm": "password123",
        },
    )
    assert response.status_code == 200
    assert db.session.execute(db.select(User)).first() is None


@pytest.mark.day(25)
def test_admin_edit_user_rejects_duplicate_name(client, scenario):
    # 修正前は user.name の UNIQUE 制約で IntegrityError になり 500 を返していた
    from app.models.user import User

    scenario.login(client, "admin")
    response = client.post(
        f"/users/{scenario.member_id}/edit",
        data={"name": "outsider", "email": "member@example.com"},
    )
    assert response.status_code == 200
    assert "このユーザー名は既に使用されています。" in response.get_data(as_text=True)
    db.session.expire_all()
    assert db.session.get(User, scenario.member_id).name == "member"


@pytest.mark.day(13)
def test_edit_profile_rejects_too_long_email(client):
    from app.models.user import User

    client.post(
        "/register",
        data={
            "name": "taro",
            "email": "taro@example.com",
            "password": "password123",
            "password_confirm": "password123",
        },
    )
    client.post("/login", data={"email": "taro@example.com", "password": "password123"})
    response = client.post(
        "/profile/edit", data={"name": "taro", "email": "a" * 110 + "@example.com"}
    )
    assert response.status_code == 200
    assert "メールアドレスは120文字以内" in response.get_data(as_text=True)
    db.session.expire_all()
    assert db.session.execute(db.select(User.email)).scalar_one() == "taro@example.com"


@pytest.mark.day(25)
@pytest.mark.parametrize(
    "name,email",
    [("a" * 51, "member@example.com"), ("member", "a" * 110 + "@example.com")],
)
def test_admin_edit_user_rejects_too_long_values(client, scenario, name, email):
    from app.models.user import User

    scenario.login(client, "admin")
    response = client.post(
        f"/users/{scenario.member_id}/edit", data={"name": name, "email": email}
    )
    assert response.status_code == 200
    assert "名前は50文字以内" in response.get_data(as_text=True)
    db.session.expire_all()
    user = db.session.get(User, scenario.member_id)
    assert (user.name, user.email) == ("member", "member@example.com")
