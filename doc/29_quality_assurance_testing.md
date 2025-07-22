# Day 29: 品質保証とテスト戦略

---

## 今日のゴール

アプリケーションの品質を保証するための戦略を学び、継続的な品質向上の考え方を理解します。

---

## なぜこれを学ぶのか？

実用的な Web アプリケーションでは、機能追加や修正時にバグが混入するリスクがあります。品質保証の考え方を理解することで、安心してシステムを改善できる環境を作ります。

---

## 実装内容

### 1. 品質保証の基本概念

品質保証には以下の要素があります：

- **機能テスト**: 実装した機能が期待通り動作するか確認
- **ユーザビリティテスト**: 実際のユーザーが使いやすいか確認
- **パフォーマンステスト**: システムが適切な速度で動作するか確認
- **セキュリティテスト**: 不正アクセスなどの脅威に対応できるか確認

これは**料理を作った後の味見**のように、完成品が品質基準を満たしているかチェックする作業です。

### 2. 手動テストの実施

以下の項目を手動で確認してください：

**基本機能テスト**

- ユーザー登録・ログインが正常に動作する
- プロジェクト作成・編集・削除が正常に動作する
- タスク作成・編集・削除が正常に動作する
- 時間記録機能が正常に動作する
- 通知機能が正常に動作する

**ユーザビリティテスト**

- 画面遷移が分かりやすい
- エラーメッセージが理解しやすい
- スマートフォンでも使いやすい
- ボタンや リンクが押しやすい位置にある

---

## ポイント解説

### 品質保証の考え方

品質保証は「バグを見つける」のではなく「ユーザーにとって価値のあるシステム」を作ることが目的です。これは**お客様に喜んでもらう料理を作る**のと同じ心構えです。

### 継続的な改善

一度品質をチェックしたら終わりではなく、継続的に改善していくことが重要です。

---

## 今日の成果

以下の品質チェックを実施してください：

```bash
# アプリケーションの起動確認
task run

# 基本機能の動作確認
# - ブラウザで http://localhost:5001 にアクセス
# - 各機能を実際に操作して動作確認
```

### チェックリスト

- [ ] すべての画面が正常に表示される
- [ ] ユーザー認証が正常に動作する
- [ ] CRUD 操作が正常に動作する
- [ ] エラーハンドリングが適切に動作する
- [ ] スマートフォンでも適切に表示される

---

## まとめ

- 品質保証の基本概念と重要性を理解
- 手動テストによる品質確認手法を習得
- 継続的な品質改善の考え方を学習

## 更新履歴

- Day 29: 初版作成（教材向けに内容を調整）

## 実装内容

### 1. 単体テストの実装

```python
# tests/test_models.py
import pytest
from app.models import User, Project, Task
from app import create_app, db

@pytest.fixture
def app():
    """テスト用アプリケーション"""
    app = create_app('testing')
    with app.app_context():
        db.create_all()
        yield app
        db.drop_all()

@pytest.fixture
def client(app):
    """テストクライアント"""
    return app.test_client()

class TestUserModel:
    """ユーザーモデルのテスト"""

    def test_user_creation(self, app):
        """ユーザー作成のテスト"""
        with app.app_context():
            user = User(
                username='testuser',
                email='test@example.com',
                name='Test User'
            )
            user.set_password('password123')
            db.session.add(user)
            db.session.commit()

            assert user.id is not None
            assert user.username == 'testuser'
            assert user.check_password('password123')
            assert not user.check_password('wrongpassword')

    def test_user_password_hashing(self, app):
        """パスワードハッシュ化のテスト"""
        with app.app_context():
            user = User(username='testuser', email='test@example.com')
            user.set_password('password123')

            # パスワードがハッシュ化されていることを確認
            assert user.password_hash != 'password123'
            assert user.check_password('password123')

class TestProjectModel:
    """プロジェクトモデルのテスト"""

    def test_project_creation(self, app):
        """プロジェクト作成のテスト"""
        with app.app_context():
            user = User(username='owner', email='owner@example.com')
            db.session.add(user)
            db.session.commit()

            project = Project(
                title='Test Project',
                description='Test Description',
                created_by=user.id
            )
            db.session.add(project)
            db.session.commit()

            assert project.id is not None
            assert project.title == 'Test Project'
            assert project.created_by == user.id
```

### 2. 機能テストの実装

```python
# tests/test_routes.py
import pytest
from flask import url_for
from app.models import User

class TestAuthentication:
    """認証機能のテスト"""

    def test_login_page(self, client):
        """ログインページの表示テスト"""
        response = client.get('/auth/login')
        assert response.status_code == 200
        assert b'login' in response.data.lower()

    def test_user_registration(self, client, app):
        """ユーザー登録のテスト"""
        with app.app_context():
            response = client.post('/auth/register', data={
                'username': 'newuser',
                'email': 'newuser@example.com',
                'name': 'New User',
                'password': 'password123',
                'password_confirm': 'password123'
            }, follow_redirects=True)

            assert response.status_code == 200

            # ユーザーが作成されたか確認
            user = User.query.filter_by(username='newuser').first()
            assert user is not None
            assert user.email == 'newuser@example.com'

    def test_login_logout(self, client, app):
        """ログイン・ログアウトのテスト"""
        with app.app_context():
            # テストユーザーを作成
            user = User(username='testuser', email='test@example.com')
            user.set_password('password123')
            db.session.add(user)
            db.session.commit()

            # ログイン
            response = client.post('/auth/login', data={
                'username': 'testuser',
                'password': 'password123'
            }, follow_redirects=True)
            assert response.status_code == 200

            # ログアウト
            response = client.get('/auth/logout', follow_redirects=True)
            assert response.status_code == 200

class TestTaskManagement:
    """タスク管理機能のテスト"""

    def test_task_creation(self, client, app):
        """タスク作成のテスト"""
        with app.app_context():
            # テスト用データの準備
            user = User(username='testuser', email='test@example.com')
            user.set_password('password123')
            db.session.add(user)

            project = Project(title='Test Project', created_by=1)
            db.session.add(project)
            db.session.commit()

            # ログイン
            client.post('/auth/login', data={
                'username': 'testuser',
                'password': 'password123'
            })

            # タスク作成
            response = client.post('/task/new', data={
                'title': 'Test Task',
                'description': 'Test Description',
                'project_id': project.id,
                'priority_id': 2,
                'status_id': 1
            }, follow_redirects=True)

            assert response.status_code == 200
```

### 3. パフォーマンステストの基盤

```python
# tests/test_performance.py
import time
import pytest
from app.models import User, Project, Task

class TestPerformance:
    """パフォーマンステスト"""

    def test_dashboard_load_time(self, client, app):
        """ダッシュボード読み込み時間のテスト"""
        with app.app_context():
            # テストデータの準備
            user = User(username='perfuser', email='perf@example.com')
            user.set_password('password123')
            db.session.add(user)
            db.session.commit()

            # ログイン
            client.post('/auth/login', data={
                'username': 'perfuser',
                'password': 'password123'
            })

            # ダッシュボード読み込み時間を測定
            start_time = time.time()
            response = client.get('/')
            end_time = time.time()

            load_time = end_time - start_time

            assert response.status_code == 200
            assert load_time < 2.0  # 2秒以内での応答を期待

    def test_large_task_list_performance(self, client, app):
        """大量タスク一覧のパフォーマンステスト"""
        with app.app_context():
            # 大量のテストデータを作成
            user = User(username='perfuser2', email='perf2@example.com')
            user.set_password('password123')
            db.session.add(user)

            project = Project(title='Perf Test Project', created_by=1)
            db.session.add(project)
            db.session.commit()

            # 100個のタスクを作成
            for i in range(100):
                task = Task(
                    title=f'Task {i}',
                    project_id=project.id,
                    created_by=user.id
                )
                db.session.add(task)
            db.session.commit()

            # ログイン
            client.post('/auth/login', data={
                'username': 'perfuser2',
                'password': 'password123'
            })

            # タスク一覧読み込み時間を測定
            start_time = time.time()
            response = client.get('/task/')
            end_time = time.time()

            load_time = end_time - start_time

            assert response.status_code == 200
            assert load_time < 3.0  # 3秒以内での応答を期待
```

### 4. テスト設定ファイル

```python
# tests/conftest.py
import pytest
import tempfile
import os
from app import create_app, db
from app.models import User, Project

@pytest.fixture(scope='session')
def app():
    """テスト用アプリケーションインスタンス"""
    # テスト用の一時データベース
    db_fd, db_path = tempfile.mkstemp()

    app = create_app({
        'TESTING': True,
        'DATABASE_URL': f'sqlite:///{db_path}',
        'WTF_CSRF_ENABLED': False
    })

    with app.app_context():
        db.create_all()
        yield app
        db.drop_all()

    os.close(db_fd)
    os.unlink(db_path)

@pytest.fixture
def client(app):
    """テストクライアント"""
    return app.test_client()

@pytest.fixture
def test_user(app):
    """テスト用ユーザー"""
    with app.app_context():
        user = User(
            username='testuser',
            email='test@example.com',
            name='Test User'
        )
        user.set_password('password123')
        db.session.add(user)
        db.session.commit()
        return user
```

## ポイント解説

### テスト戦略の重要性

テストは品質保証の基盤です：

1. **回帰テスト**: 既存機能が壊れていないことを確認
2. **パフォーマンステスト**: システムの性能維持
3. **セキュリティテスト**: 脆弱性の早期発見

### テストの種類

- **単体テスト**: 個別の関数・メソッドのテスト
- **統合テスト**: 複数のコンポーネントの連携テスト
- **機能テスト**: ユーザー視点での機能テスト
- **パフォーマンステスト**: 性能・負荷テスト

### テスト自動化のメリット

- **継続的品質保証**: コード変更のたびに自動実行
- **開発効率向上**: 手動テストの工数削減
- **品質の可視化**: テスト結果による品質の定量化

## 今日の成果

テストを実行して以下を確認してください：

```bash
# テストの実行
task test

# カバレッジの確認
task coverage

# パフォーマンステストの実行
task perf-test
```

## まとめ

- 単体テスト・機能テスト・パフォーマンステストを実装
- テスト自動化により継続的な品質保証を実現
- 品質指標の可視化でシステムの健全性を監視

## 更新履歴

- Day 29: 初版作成
