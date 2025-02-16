"""User authentication and account management tests"""
import pytest
from flask_login import current_user
from app.user.model import User

def test_login_success(client, app):
    """ログイン成功のテスト"""
    response = client.post('/login', data={
        'email': 'user1@example.com',
        'password': 'password'
    }, follow_redirects=True)
    assert response.status_code == 200
    assert b'ログインしました' in response.data

def test_login_failure(client):
    """ログイン失敗のテスト"""
    response = client.post('/login', data={
        'email': 'user1@example.com',
        'password': 'wrongpassword'
    }, follow_redirects=True)
    assert response.status_code == 200
    assert b'メールアドレスまたはパスワードが正しくありません' in response.data

def test_logout(auth_client):
    """ログアウトのテスト"""
    response = auth_client.get('/logout', follow_redirects=True)
    assert response.status_code == 200
    assert b'ログアウトしました' in response.data

def test_register_user(client):
    """ユーザー登録のテスト"""
    response = client.post('/register', data={
        'name': 'Test User',
        'email': 'test@example.com',
        'password': 'testpassword',
        'password_confirm': 'testpassword'
    }, follow_redirects=True)
    assert response.status_code == 200
    assert b'アカウントが作成されました' in response.data

def test_account_update(auth_client, app):
    """アカウント情報更新のテスト"""
    with app.app_context():
        response = auth_client.post('/account', data={
            'name': 'Updated Name',
            'email': 'user1@example.com',
            'department': '新しい部署'
        }, follow_redirects=True)
        assert response.status_code == 200
        assert b'アカウント情報が更新されました' in response.data

        user = User.query.filter_by(email='user1@example.com').first()
        assert user.name == 'Updated Name'
        assert user.department == '新しい部署'

def test_password_change(auth_client):
    """パスワード変更のテスト"""
    response = auth_client.post('/account/password', data={
        'current_password': 'password',
        'new_password': 'newpassword',
        'new_password_confirm': 'newpassword'
    }, follow_redirects=True)
    assert response.status_code == 200
    assert b'パスワードが変更されました' in response.data

def test_admin_user_management(admin_client, app):
    """管理者によるユーザー管理機能のテスト"""
    with app.app_context():
        # ユーザー一覧の表示
        response = admin_client.get('/users')
        assert response.status_code == 200
        assert b'ユーザー一覧' in response.data

        # 新規ユーザーの作成
        response = admin_client.post('/users/new', data={
            'name': 'New User',
            'email': 'newuser@example.com',
            'password': 'password',
            'department': 'テスト部門',
            'is_admin': False,
            'is_active': True
        }, follow_redirects=True)
        assert response.status_code == 200
        assert b'ユーザーが作成されました' in response.data

        new_user = User.query.filter_by(email='newuser@example.com').first()
        assert new_user is not None

        # ユーザーの無効化
        response = admin_client.post(f'/users/{new_user.id}/deactivate',
                                   follow_redirects=True)
        assert response.status_code == 200
        assert b'ユーザーが無効化されました' in response.data

        updated_user = User.query.get(new_user.id)
        assert not updated_user.is_active

def test_unauthorized_access(client):
    """未認証アクセスのテスト"""
    # 保護されたページへのアクセス
    response = client.get('/account', follow_redirects=True)
    assert response.status_code == 200
    assert b'このページにアクセスするにはログインが必要です' in response.data

    # 管理者ページへのアクセス
    response = client.get('/users', follow_redirects=True)
    assert response.status_code == 200
    assert b'このページにアクセスする権限がありません' in response.data
