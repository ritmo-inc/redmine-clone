"""ルートの包括的なテスト"""

import re
from urllib.parse import parse_qs, urlsplit

import pytest

from app import db
from tests.conftest import TestDataFactory


class TestAuthRoutes:
    """認証関連のルートテスト"""

    @pytest.mark.day(12)
    def test_login_page_accessible(self, client):
        """ログインページにアクセスできる"""
        response = client.get("/login")
        assert response.status_code == 200
        assert b"login" in response.data.lower()

    @pytest.mark.day(13)
    def test_register_page_accessible(self, client):
        """登録ページにアクセスできる"""
        response = client.get("/register")
        assert response.status_code == 200
        assert b"register" in response.data.lower()

    @pytest.mark.day(12)
    def test_valid_login(self, client, app):
        """有効なログイン情報でログインできる"""
        with app.app_context():
            user = TestDataFactory.create_user(email="test@example.com")
            user.set_password("testpass")
            TestDataFactory.commit()

        response = client.post(
            "/login", data={"email": "test@example.com", "password": "testpass"}
        )
        assert response.status_code == 302

    @pytest.mark.day(12)
    def test_invalid_login(self, client, app):
        """無効なログイン情報でログインできない"""
        response = client.post(
            "/login", data={"email": "nonexistent@example.com", "password": "wrongpass"}
        )
        assert response.status_code == 200
        assert b"error" in response.data.lower() or b"invalid" in response.data.lower()

    @pytest.mark.day(12)
    def test_login_form_posts_next_back(self, client):
        """ログイン画面のフォームは ?next= を付けたまま POST する"""
        # 修正前は action が /login だけで、POST の時点で next が消えていた
        html = client.get("/login?next=/profile").get_data(as_text=True)
        action = re.search(r'<form method="POST" action="([^"]*)"', html)
        assert action is not None
        parts = urlsplit(action.group(1).replace("&amp;", "&"))
        assert parts.path == "/login"
        assert parse_qs(parts.query) == {"next": ["/profile"]}

    @pytest.mark.day(12)
    def test_login_redirects_to_next(self, client, app):
        """?next= にサイトの中のパスがあれば、ログイン後にそこへ戻す"""
        with app.app_context():
            user = TestDataFactory.create_user(email="test@example.com")
            user.set_password("testpass")
            TestDataFactory.commit()

        response = client.post(
            "/login?next=/profile?tab=1",
            data={"email": "test@example.com", "password": "testpass"},
        )
        assert response.status_code == 302
        assert response.headers["Location"] == "/profile?tab=1"

    @pytest.mark.day(12)
    @pytest.mark.parametrize(
        "next_url",
        [
            "https://evil.example/",
            "//evil.example/",
            "/\\evil.example/",
            "\\\\evil.example/",
            "/\t/evil.example/",
            # / が4本以上続く形は、ブラウザが「//evil.example」と同じに読む
            "////evil.example/",
            # 改行を含む値は、そのまま redirect すると Location の組み立てで 500 になる
            "/profile\r\nSet-Cookie: x=1",
            "javascript:alert(1)",
            "profile",
        ],
    )
    def test_login_ignores_external_next(self, client, app, next_url):
        """?next= が外のサイトを指すときは使わず、トップへ戻す（オープンリダイレクトを防ぐ）"""
        with app.app_context():
            user = TestDataFactory.create_user(email="test@example.com")
            user.set_password("testpass")
            TestDataFactory.commit()

        response = client.post(
            "/login",
            query_string={"next": next_url},
            data={"email": "test@example.com", "password": "testpass"},
        )
        assert response.status_code == 302
        assert response.headers["Location"] == "/"

    @pytest.mark.day(13)
    def test_logout(self, client, authenticated_user):
        """ログアウトできる"""
        response = client.get("/logout")
        assert response.status_code == 302


class TestProjectRoutes:
    """プロジェクト関連のルートテスト"""

    @pytest.mark.day(18)
    def test_projects_list_requires_login(self, client):
        """プロジェクト一覧にはログインが必要"""
        response = client.get("/projects/")
        assert response.status_code == 302

    @pytest.mark.day(18)
    def test_projects_list_authenticated(self, client, authenticated_user, app):
        """認証済みユーザーはプロジェクト一覧を見れる"""
        with app.app_context():
            TestDataFactory.create_project(
                name="Test Project", created_by=authenticated_user.id
            )
            TestDataFactory.commit()

        response = client.get("/projects/")
        assert response.status_code == 200
        assert b"Test Project" in response.data

    @pytest.mark.day(18)
    def test_create_project_get(self, client, authenticated_user):
        """プロジェクト作成ページにアクセスできる"""
        response = client.get("/projects/create/")
        assert response.status_code == 200

    @pytest.mark.day(18)
    def test_create_project_post(self, client, authenticated_user, app):
        """プロジェクトを作成できる"""
        from app.models import Project

        client.post(
            "/projects/create/",
            data={
                "name": "New Project",
                "description": "New project description",
                "status": "active",
            },
        )

        with app.app_context():
            project = db.session.execute(
                db.select(Project).filter_by(name="New Project")
            ).scalar_one_or_none()
            assert project is not None
            assert project.description == "New project description"

    @pytest.mark.day(21)
    def test_project_detail(self, client, authenticated_user, app):
        """プロジェクト詳細を表示できる"""
        with app.app_context():
            project = TestDataFactory.create_project(
                name="Detail Project", created_by=authenticated_user.id
            )
            TestDataFactory.commit()
            project_id = project.id

        response = client.get(f"/projects/{project_id}/")
        assert response.status_code == 200
        assert b"Detail Project" in response.data


class TestTaskRoutes:
    """タスク関連のルートテスト"""

    @pytest.mark.day(21)
    def test_tasks_list_requires_login(self, client):
        """タスク一覧にはログインが必要"""
        response = client.get("/tasks/")
        assert response.status_code == 302

    @pytest.mark.day(21)
    def test_tasks_list_authenticated(self, client, authenticated_user, app):
        """認証済みユーザーはタスク一覧を見れる"""
        with app.test_request_context():
            project = TestDataFactory.create_project(created_by=authenticated_user.id)
            TestDataFactory.commit()
            TestDataFactory.create_task(
                title="Test Task",
                project_id=project.id,
                created_by=authenticated_user.id,
            )
            TestDataFactory.commit()

        response = client.get("/tasks/")
        assert response.status_code == 200
        assert b"Test Task" in response.data

    @pytest.mark.day(19)
    def test_create_task_get(self, client, authenticated_user, app):
        """タスク作成ページにアクセスできる"""
        # リクエストコンテキストを使ってプロジェクト作成
        with app.test_request_context():
            TestDataFactory.create_project(created_by=authenticated_user.id)
            TestDataFactory.commit()

        response = client.get("/tasks/create/")
        assert response.status_code == 200

    @pytest.mark.day(19)
    def test_create_task_post(self, client, authenticated_user, app):
        """タスクを作成できる"""
        from app.models import Task

        with app.test_request_context():
            project = TestDataFactory.create_project(created_by=authenticated_user.id)
            TestDataFactory.commit()
            project_id = project.id

        client.post(
            "/tasks/create/",
            data={
                "title": "New Task",
                "description": "New task description",
                "project_id": project_id,
                "status": "TODO",
            },
        )

        with app.app_context():
            task = db.session.execute(
                db.select(Task).filter_by(title="New Task")
            ).scalar_one_or_none()
            assert task is not None
            assert task.description == "New task description"
            assert task.project_id == project_id

    @pytest.mark.day(19)
    def test_task_detail(self, client, authenticated_user, app):
        """タスク詳細を表示できる"""
        with app.test_request_context():
            project = TestDataFactory.create_project(created_by=authenticated_user.id)
            TestDataFactory.commit()
            task = TestDataFactory.create_task(
                title="Detail Task",
                project_id=project.id,
                created_by=authenticated_user.id,
            )
            TestDataFactory.commit()
            task_id = task.id

        response = client.get(f"/tasks/{task_id}/")
        assert response.status_code == 200
        assert b"Detail Task" in response.data

    @pytest.mark.day(20)
    def test_edit_task(self, client, authenticated_user, app):
        """タスクを編集できる"""
        from app.models import Task

        with app.test_request_context():
            project = TestDataFactory.create_project(created_by=authenticated_user.id)
            TestDataFactory.commit()
            task = TestDataFactory.create_task(
                title="Original Task",
                project_id=project.id,
                created_by=authenticated_user.id,
            )
            TestDataFactory.commit()
            task_id = task.id
            project_id = project.id

        response = client.post(
            f"/tasks/{task_id}/edit/",
            data={
                "title": "Updated Task",
                "description": "Updated description",
                "status_id": "in_progress",
                "project_id": project_id,
                "assignee_id": 0,
                "priority": 1,
            },
        )
        assert response.status_code in [200, 302]  # 成功またはリダイレクト

        with app.app_context():
            updated_task = db.session.get(Task, task_id)
            assert updated_task is not None
            assert updated_task.title == "Updated Task"
            assert updated_task.description == "Updated description"


class TestDashboardRoutes:
    """ダッシュボード関連のルートテスト"""

    @pytest.mark.day(28)
    def test_dashboard_requires_login(self, client):
        """ダッシュボードにはログインが必要"""
        # "/" はダッシュボードへの redirect ではなく案内ページになった（S16）
        response = client.get("/dashboard/")
        assert response.status_code == 302

    @pytest.mark.day(28)
    def test_dashboard_authenticated(self, client, authenticated_user):
        """認証済みユーザーはダッシュボードを見れる"""
        response = client.get("/dashboard/")
        assert response.status_code == 200
        # ナビの /dashboard/ のリンクではなく、画面の見出しで確かめる
        assert '<h1 class="page-title">ダッシュボード</h1>' in response.get_data(
            as_text=True
        )


class TestReportRoutes:
    """レポート関連のルートテスト"""

    @pytest.mark.day(29)
    def test_reports_requires_login(self, client):
        """レポートにはログインが必要"""
        response = client.get("/report/")
        assert response.status_code == 302

    @pytest.mark.day(29)
    def test_reports_authenticated(self, client, authenticated_user):
        """認証済みユーザーはレポートを見れる"""
        response = client.get("/report/")
        assert response.status_code == 200

    @pytest.mark.day(29)
    def test_task_report(self, client, authenticated_user, app):
        """タスクレポートを表示できる"""
        with app.app_context():
            project = TestDataFactory.create_project()
            TestDataFactory.commit()
            TestDataFactory.create_task(
                project_id=project.id, created_by=authenticated_user.id
            )
            TestDataFactory.commit()

        response = client.get("/report/")
        assert response.status_code == 200

    @pytest.mark.day(29)
    def test_weekly_report_counts_task_done_on_monday_morning(
        self, client, authenticated_user, app
    ):
        """今週の月曜 0:30 (UTC) に完了したタスクも今週の完了に数える"""
        from datetime import datetime, timedelta

        from app.models.task import TaskStatus

        # created_at・updated_at は utcnow で入るので、月曜 0 時も UTC で作る
        now = datetime.utcnow()
        monday = (now - timedelta(days=now.weekday())).replace(
            hour=0, minute=30, second=0, microsecond=0
        )
        with app.app_context():
            project = TestDataFactory.create_project()
            task = TestDataFactory.create_task(
                project_id=project.id,
                created_by=authenticated_user.id,
                status=TaskStatus.DONE,
            )
            task.assignee_id = authenticated_user.id
            task.created_at = monday
            task.updated_at = monday
            TestDataFactory.commit()

        html = client.get("/report/weekly").get_data(as_text=True)
        assert re.search(
            r'stat-label">作成したタスク</div>\s*<div class="stat-value">1<', html
        )
        assert re.search(
            r'stat-label">完了したタスク</div>\s*<div class="stat-value">1<', html
        )


@pytest.mark.day(20)
def test_create_and_edit_task_with_due_date(client, scenario):
    # 期限は <input type="date"> の形（YYYY-MM-DD）で届く。作成と編集で同じ TaskForm を使う（S11）
    from app.models import Task

    scenario.login(client, "member")
    response = client.post(
        "/tasks/create/",
        data={
            "title": "Due task",
            "project_id": scenario.project_id,
            "assignee_id": 0,
            "due_date": "2099-01-02",
        },
    )
    assert response.status_code == 302
    task = db.session.execute(db.select(Task).filter_by(title="Due task")).scalar_one()
    assert task.due_date.strftime("%Y-%m-%d") == "2099-01-02"
    assert task.assignee_id is None

    response = client.post(
        f"/tasks/{task.id}/edit/",
        data={
            "title": "Due task",
            "project_id": scenario.project_id,
            "assignee_id": 0,
            "status_id": "todo",
            "priority": 2,
            "due_date": "2099-03-04",
        },
    )
    assert response.status_code == 302
    db.session.expire_all()
    assert db.session.get(Task, task.id).due_date.strftime("%Y-%m-%d") == "2099-03-04"


@pytest.mark.day(19)
def test_create_task_rejects_project_outside_membership(client, scenario):
    # 選択肢（見られるプロジェクト）に無い project_id は作れない
    from app.models import Task

    other = TestDataFactory.create_project(name="Other", created_by=scenario.admin_id)
    scenario.login(client, "member")
    response = client.post(
        "/tasks/create/", data={"title": "Sneaky", "project_id": other.id}
    )
    assert response.status_code == 200
    assert (
        db.session.execute(
            db.select(Task).filter_by(title="Sneaky")
        ).scalar_one_or_none()
        is None
    )


@pytest.mark.day(22)
def test_project_delete_is_post_form_with_confirm(client, scenario):
    # 削除はモーダルと JS ではなく、confirm 付きの POST フォーム（S13）。一覧の削除も POST で送る
    from app.models import Project

    empty = TestDataFactory.create_project(name="Empty", created_by=scenario.member_id)
    scenario.login(client, "member")
    html = client.get(f"/projects/{empty.id}/").get_data(as_text=True)
    assert f'action="/projects/{empty.id}/delete/"' in html
    assert 'onsubmit="return confirm(' in html and "deleteModal" not in html
    listing = client.get("/projects/").get_data(as_text=True)
    assert f'<a\n                  href="/projects/{empty.id}/delete/"' not in listing
    assert f'action="/projects/{empty.id}/delete/"' in listing
    assert client.post(f"/projects/{empty.id}/delete/").status_code == 302
    assert db.session.get(Project, empty.id) is None


@pytest.mark.day(19)
def test_create_task_without_project_goes_to_project_list(client, scenario):
    # タスクはプロジェクトに入れるので、入れる先が無ければプロジェクト一覧へ送る
    # （タスク一覧はタスクの作成より後の Day に書くので、そこへは送らない）
    scenario.login(client, "outsider")
    response = client.get("/tasks/create/")
    assert response.status_code == 302
    assert response.headers["Location"] == "/projects/"


@pytest.mark.day(19)
def test_task_detail_of_other_project_is_forbidden(client, scenario):
    # 画面系ルートの権限拒否は 403 エラーページを返す（F-6 で統一）
    scenario.login(client, "outsider")
    response = client.get(f"/tasks/{scenario.task_id}/")
    assert response.status_code == 403


@pytest.mark.day(20)
def test_delete_task_returns_to_its_project(client, scenario):
    from app.models.task import Task

    scenario.login(client, "member")
    response = client.post(f"/tasks/{scenario.task_id}/delete/")
    assert response.status_code == 302
    assert response.headers["Location"] == f"/projects/{scenario.project_id}/"
    assert db.session.get(Task, scenario.task_id) is None


@pytest.mark.day(20)
def test_create_task_with_too_long_description_shows_error(client, scenario):
    # 説明の1000文字の上限は Day 20 で足すモデルの validates が見る。作成でも 500 にせず、フォームに戻して知らせる
    from app.models.task import Task

    scenario.login(client, "member")
    response = client.post(
        "/tasks/create/",
        data={
            "title": "Too long",
            "description": "a" * 1001,
            "project_id": scenario.project_id,
            "assignee_id": 0,
        },
    )
    assert response.status_code == 200
    assert "タスクの作成に失敗しました。" in response.get_data(as_text=True)
    assert (
        db.session.execute(
            db.select(Task).filter_by(title="Too long")
        ).scalar_one_or_none()
        is None
    )


@pytest.mark.day(20)
def test_edit_task_sets_updated_at_in_utc(client, scenario, monkeypatch):
    # created_at・updated_at の既定値は datetime.utcnow。編集も UTC で入れないと、日本時間の機械で9時間ずれる
    import time
    from datetime import datetime, timedelta

    from app.models.task import Task

    monkeypatch.setenv("TZ", "Asia/Tokyo")
    time.tzset()
    try:
        scenario.login(client, "member")
        before = datetime.utcnow()
        response = client.post(
            f"/tasks/{scenario.task_id}/edit/",
            data={
                "title": "Write report",
                "project_id": scenario.project_id,
                "assignee_id": 0,
                "status_id": "todo",
                "priority": 2,
            },
        )
        after = datetime.utcnow()
    finally:
        monkeypatch.delenv("TZ")
        time.tzset()
    assert response.status_code == 302
    db.session.expire_all()
    updated_at = db.session.get(Task, scenario.task_id).updated_at
    assert before - timedelta(seconds=1) <= updated_at <= after


@pytest.mark.day(20)
def test_toggle_task_complete_hides_exception_text(client, scenario, monkeypatch):
    # 保存に失敗しても、例外の文面（SQL や内部の値）は画面に出さない
    def broken_commit():
        raise RuntimeError("secret internal detail")

    scenario.login(client, "member")
    monkeypatch.setattr(db.session, "commit", broken_commit)
    response = client.post(
        f"/tasks/{scenario.task_id}/toggle-complete",
        data={"status": "done"},
        follow_redirects=True,
    )
    monkeypatch.undo()
    html = response.get_data(as_text=True)
    assert response.status_code == 200
    assert "secret internal detail" not in html
    assert "タスクの状態を変更できませんでした。" in html


@pytest.mark.day(18)
def test_delete_project_with_tasks_deletes_its_tasks(client, scenario):
    # task.project_id は空にできないので、プロジェクトを消すならタスクも一緒に消す
    from app.models import Project
    from app.models.task import Task

    scenario.login(client, "member")
    response = client.post(f"/projects/{scenario.project_id}/delete/")
    assert response.headers["Location"] == "/projects/"
    db.session.expire_all()
    assert db.session.get(Project, scenario.project_id) is None
    assert db.session.get(Task, scenario.task_id) is None


@pytest.mark.day(17)
def test_admin_sees_all_projects_in_list(client, scenario):
    # 管理者はメンバーでなくても全プロジェクトが一覧に出る（編集・削除権と揃える）
    scenario.login(client, "admin")
    response = client.get("/projects/")
    assert b"Alpha Project" in response.data


@pytest.mark.day(17)
def test_member_list_still_excludes_other_projects(client, scenario):
    TestDataFactory.create_project(name="Other", created_by=scenario.admin_id)
    scenario.login(client, "member")
    response = client.get("/projects/")
    assert b"Alpha Project" in response.data
    assert b"Other" not in response.data


@pytest.mark.day(22)
def test_non_creator_member_sees_no_edit_delete_buttons(client, scenario):
    # プロジェクトのメンバーだが作成者でない。編集・削除を押すと拒否されるので、
    # ボタン自体を出さない（メンバー画面へのリンクは誰にでも出す）
    from app.models.user import User

    project = TestDataFactory.create_project(
        name="AdminPJ", created_by=scenario.admin_id
    )
    member = db.session.get(User, scenario.member_id)
    project.members.append(member)
    db.session.commit()

    scenario.login(client, "member")
    detail = client.get(f"/projects/{project.id}/").get_data(as_text=True)
    assert f"/projects/{project.id}/members/" in detail
    assert f"/projects/{project.id}/edit/" not in detail
    assert f"/projects/{project.id}/delete/" not in detail

    listing = client.get("/projects/").get_data(as_text=True)
    assert f"/projects/{project.id}/edit/" not in listing
    assert f"/projects/{project.id}/delete/" not in listing


@pytest.mark.day(19)
def test_create_task_rejects_non_member_assignee(client, scenario):
    # 担当者はプロジェクトのメンバーか管理者だけ。非メンバーを選ぶとフォームに戻す
    from app.models import Task

    scenario.login(client, "member")
    response = client.post(
        "/tasks/create/",
        data={
            "title": "Bad assignee",
            "project_id": scenario.project_id,
            "assignee_id": scenario.outsider_id,
            "status_id": "todo",
            "priority": 2,
        },
    )
    assert response.status_code == 200
    assert "メンバーから選んでください" in response.get_data(as_text=True)
    assert (
        db.session.execute(
            db.select(Task).filter_by(title="Bad assignee")
        ).scalar_one_or_none()
        is None
    )


@pytest.mark.day(19)
def test_create_task_accepts_member_or_admin_assignee(client, scenario):
    scenario.login(client, "member")
    for assignee_id in (scenario.member_id, scenario.admin_id):
        response = client.post(
            "/tasks/create/",
            data={
                "title": f"Task for {assignee_id}",
                "project_id": scenario.project_id,
                "assignee_id": assignee_id,
                "status_id": "todo",
                "priority": 2,
            },
        )
        assert response.status_code == 302


@pytest.mark.day(20)
def test_edit_task_rejects_non_member_assignee(client, scenario):
    from app.models import Task

    scenario.login(client, "member")
    response = client.post(
        f"/tasks/{scenario.task_id}/edit/",
        data={
            "title": "Write report",
            "project_id": scenario.project_id,
            "assignee_id": scenario.outsider_id,
            "status_id": "todo",
            "priority": 2,
        },
    )
    assert response.status_code == 200
    assert "メンバーから選んでください" in response.get_data(as_text=True)
    db.session.expire_all()
    assert db.session.get(Task, scenario.task_id).assignee_id == scenario.member_id
