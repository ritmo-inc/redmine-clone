"""Project related tests"""

from flask import Flask
from flask.testing import FlaskClient

from app import db
from app.project.model import Project, ProjectStatus
from app.task.model import Task


def test_project_list(auth_client: FlaskClient, app: Flask) -> None:
    """プロジェクト一覧表示のテスト"""
    # プロジェクト一覧ページにアクセス
    response = auth_client.get("/projects", follow_redirects=True)
    assert response.status_code == 200
    assert "プロジェクト".encode("utf-8") in response.data
    # サンプルプロジェクト名をチェック
    assert "テストプロジェクト1".encode("utf-8") in response.data


def test_project_create(auth_client: FlaskClient, app: Flask) -> None:
    """プロジェクト作成のテスト"""
    with app.app_context():
        # 作成前のプロジェクト数を確認
        project_count_before = Project.query.count()

        # 新規プロジェクトを作成
        response = auth_client.post(
            "/projects/new",
            data={
                "title": "Test Project",
                "description": "This is a test project",
                "status": ProjectStatus.ACTIVE.value,
            },
            follow_redirects=True,
        )
        assert response.status_code == 200
        assert "プロジェクトが作成されました".encode("utf-8") in response.data

        # プロジェクトが追加されたことを確認
        project_count_after = Project.query.count()
        assert project_count_after == project_count_before + 1

        # 作成されたプロジェクトの内容を確認
        project = Project.query.filter_by(title="Test Project").first()
        assert project is not None
        assert project.description == "This is a test project"
        assert project.status == ProjectStatus.ACTIVE.value


def test_project_details(auth_client: FlaskClient, app: Flask) -> None:
    """プロジェクト詳細表示のテスト"""
    with app.app_context():
        # 既存のプロジェクトを取得
        project = Project.query.first()
        assert project is not None

        # プロジェクト詳細ページにアクセス
        response = auth_client.get(f"/projects/{project.id}")
        assert response.status_code == 200
        assert project.title.encode("utf-8") in response.data
        assert project.description.encode("utf-8") in response.data

        # プロジェクトに関連するタスクが表示されているか確認
        tasks = Task.query.filter_by(project_id=project.id).all()
        for task in tasks:
            assert task.title.encode("utf-8") in response.data


def test_project_edit(auth_client: FlaskClient, app: Flask) -> None:
    """プロジェクト編集のテスト"""
    with app.app_context():
        # 既存のプロジェクトを取得
        project = Project.query.first()
        assert project is not None

        # プロジェクト編集ページにアクセス
        response = auth_client.get(f"/projects/{project.id}/edit")
        assert response.status_code == 200
        assert project.title.encode("utf-8") in response.data
        assert "プロジェクトを編集".encode("utf-8") in response.data

        # プロジェクトを編集
        new_title = "Updated Project Title"
        new_description = "Updated project description"
        response = auth_client.post(
            f"/projects/{project.id}/edit",
            data={
                "title": new_title,
                "description": new_description,
                "status": ProjectStatus.ACTIVE.value,
            },
            follow_redirects=True,
        )
        assert response.status_code == 200
        assert "プロジェクトを更新しました".encode("utf-8") in response.data

        # 更新されたプロジェクト情報を確認
        updated_project = Project.query.get(project.id)
        assert updated_project is not None
        assert updated_project.title == new_title
        assert updated_project.description == new_description


def test_project_delete(auth_client: FlaskClient, app: Flask) -> None:
    """プロジェクト削除のテスト"""
    with app.app_context():
        # 削除用のテストプロジェクトを作成
        new_project = Project(
            title="Project to Delete",
            description="This project will be deleted",
            status=ProjectStatus.ACTIVE.value,
            created_by=1,  # テスト用ユーザーID
        )
        db.session.add(new_project)
        db.session.commit()

        # 作成されたことを確認
        project = Project.query.filter_by(title="Project to Delete").first()
        assert project is not None

        # 削除前のプロジェクト数を確認
        project_count_before = Project.query.count()

        # プロジェクトを削除
        response = auth_client.post(
            f"/projects/{project.id}/delete", follow_redirects=True
        )
        assert response.status_code == 200
        assert "プロジェクトが削除されました".encode("utf-8") in response.data

        # 削除後のプロジェクト数を確認
        project_count_after = Project.query.count()
        assert project_count_after == project_count_before - 1

        # プロジェクトが削除されたことを確認
        deleted_project = Project.query.filter_by(title="Project to Delete").first()
        assert deleted_project is None


def test_project_status_change(auth_client: FlaskClient, app: Flask) -> None:
    """プロジェクトのステータス変更テスト"""
    with app.app_context():
        # 既存のプロジェクトを取得
        project = Project.query.first()
        assert project is not None

        # 現在のステータスを確認
        current_status = project.status
        new_status = (
            ProjectStatus.COMPLETED.value
            if current_status == ProjectStatus.ACTIVE.value
            else ProjectStatus.ACTIVE.value
        )

        # ステータスを変更
        response = auth_client.post(
            f"/projects/{project.id}/status",
            data={"status": new_status},
            follow_redirects=True,
        )
        assert response.status_code == 200
        assert "プロジェクトのステータスを更新しました".encode("utf-8") in response.data

        # 更新されたステータスを確認
        updated_project = Project.query.get(project.id)
        assert updated_project is not None
        assert updated_project.status == new_status
