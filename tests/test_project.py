"""Project related tests"""
import pytest
from datetime import datetime, timedelta
from app.project.model import Project
from app.user.model import User

def test_project_list_view(auth_client):
    """プロジェクト一覧表示のテスト"""
    response = auth_client.get('/projects')
    assert response.status_code == 200
    assert b'プロジェクト一覧' in response.data

def test_project_creation(auth_client, app):
    """プロジェクト作成機能のテスト"""
    project_data = {
        'title': 'Test Project',
        'description': 'Test Description',
        'status': 'active',
        'start_date': datetime.now().strftime('%Y-%m-%d'),
        'end_date': (datetime.now() + timedelta(days=30)).strftime('%Y-%m-%d')
    }

    response = auth_client.post('/projects/new',
                              data=project_data,
                              follow_redirects=True)
    assert response.status_code == 200
    assert b'プロジェクトが作成されました' in response.data

def test_project_member_management(admin_client, auth_client, app):
    """プロジェクトメンバー管理機能のテスト"""
    with app.app_context():
        # プロジェクトとユーザーを作成
        project = Project(
            title='Member Test Project',
            status='active',
            start_date=datetime.now()
        )
        user = User.query.filter_by(email='user1@example.com').first()

        db.session.add(project)
        db.session.commit()

        # メンバー追加のテスト
        response = admin_client.post(
            f'/projects/{project.id}/members',
            data={'user_id': user.id},
            follow_redirects=True
        )
        assert response.status_code == 200
        assert b'メンバーが追加されました' in response.data

        # メンバー削除のテスト
        response = admin_client.delete(
            f'/projects/{project.id}/members/{user.id}',
            follow_redirects=True
        )
        assert response.status_code == 200
        assert b'メンバーが削除されました' in response.data

def test_project_status_update(auth_client, app):
    """プロジェクトのステータス更新テスト"""
    with app.app_context():
        project = Project(
            title='Status Test Project',
            status='active',
            start_date=datetime.now()
        )
        db.session.add(project)
        db.session.commit()

        response = auth_client.post(
            f'/projects/{project.id}/status',
            data={'status': 'completed'},
            follow_redirects=True
        )
        assert response.status_code == 200
        assert b'ステータスが更新されました' in response.data

        updated_project = Project.query.get(project.id)
        assert updated_project.status == 'completed'

def test_project_detail_view(auth_client, app):
    """プロジェクト詳細表示のテスト"""
    with app.app_context():
        project = Project.query.first()
        response = auth_client.get(f'/projects/{project.id}')
        assert response.status_code == 200
        assert project.title.encode() in response.data

def test_project_update(auth_client, app):
    """プロジェクト更新機能のテスト"""
    with app.app_context():
        project = Project.query.first()
        update_data = {
            'title': 'Updated Project',
            'description': 'Updated Description',
            'status': 'active',
            'start_date': datetime.now().strftime('%Y-%m-%d'),
            'end_date': (datetime.now() + timedelta(days=30)).strftime('%Y-%m-%d')
        }

        response = auth_client.post(
            f'/projects/{project.id}/update',
            data=update_data,
            follow_redirects=True
        )
        assert response.status_code == 200
        assert b'プロジェクトが更新されました' in response.data

        updated_project = Project.query.get(project.id)
        assert updated_project.title == 'Updated Project'
