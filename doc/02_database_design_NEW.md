# Day 2: データベース設計とユーザーモデルの基盤構築

---

## 今日のゴール

現在のアプリケーションの基盤となるデータベース設計を理解し、ユーザー認証機能の土台となる User モデルを段階的に構築する

---

## なぜこれを学ぶのか？

データベースは Web アプリケーションの**「図書館の書庫」**です。図書館で本を適切に整理して保管するように、データベースでは情報を整理して保管し、必要な時に素早く取り出せるようにします。

ユーザー認証機能は、**オフィスビルの入館証システム**のようなものです。正しい入館証を持つ人だけがビルにアクセスできるように、正しいユーザーだけがアプリケーションにアクセスできるようにします。

---

## 実装内容

### 1. データベースマイグレーションの設定

まずは、データベースの変更を管理する仕組みを準備します：

```bash
# Flask-Migrateの初期化
poetry run flask db init

# 環境変数の設定
export FLASK_APP=wsgi.py
```

### 2. 基本的な User モデルの作成

完成版の User モデルを段階的に構築していきます。まずは基本的な構造から：

```python
# app/models/user.py
"""User model - Day 2: 基本的なユーザーモデル"""

from datetime import datetime
from typing import Optional

from flask_login import UserMixin
from sqlalchemy.orm import Mapped, mapped_column
from werkzeug.security import check_password_hash, generate_password_hash

from app import db


class User(UserMixin, db.Model):
    """ユーザーモデル - 認証とプロフィール管理"""
    __tablename__ = "user"

    # 基本フィールド
    id: Mapped[int] = mapped_column(db.Integer, primary_key=True)
    name: Mapped[str] = mapped_column(db.String(120), unique=True, nullable=False)
    email: Mapped[str] = mapped_column(db.String(120), unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(db.String(255), nullable=False)

    # 管理者・アクティブフラグ
    is_admin: Mapped[bool] = mapped_column(db.Boolean, default=False)
    is_active: Mapped[bool] = mapped_column(db.Boolean, default=True)

    # タイムスタンプ
    created_at: Mapped[datetime] = mapped_column(
        db.DateTime, nullable=False, default=datetime.utcnow
    )
    updated_at: Mapped[datetime] = mapped_column(
        db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    def set_password(self, password: str) -> None:
        """パスワードをハッシュ化して設定"""
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        """パスワードが正しいかチェック"""
        return check_password_hash(self.password_hash, password)

    def __repr__(self) -> str:
        return f"User('{self.name}', '{self.email}')"
```

### 3. models パッケージの初期化

```python
# app/models/__init__.py
"""Models package initialization"""

from app.models.user import User

__all__ = ['User']
```

### 4. アプリケーションの更新

`app/__init__.py` に User モデルの import を追加：

```python
# app/__init__.py (更新部分のみ)

def create_app(config_object=None):
    # ... 既存のコード ...

    # モデルのインポート（マイグレーション実行のため）
    from app.models.user import User

    # ... 既存のコード ...

    return app

# ユーザーローダーの実装
@login_manager.user_loader
def load_user(user_id):
    """ユーザーローダー - ログイン情報を更新"""
    from app.models.user import User

    try:
        user = User.query.get(int(user_id))
        if user:
            # ログイン時に情報を更新（後日実装予定）
            db.session.commit()
        return user
    except (ValueError, TypeError) as e:
        return None
    except Exception as e:
        return None
```

### 5. 初回マイグレーションの実行

```bash
# マイグレーションファイルの生成
poetry run flask db migrate -m "Initial migration: User model"

# データベースへの適用
poetry run flask db upgrade
```

### 6. 基本的なテストデータの作成

```python
# init_db.py (作成)
"""データベース初期化スクリプト"""

from app import create_app, db
from app.models.user import User

app = create_app()

def init_database():
    """データベースを初期化し、テストユーザーを作成"""
    with app.app_context():
        # テーブルの作成
        db.create_all()

        # 既存ユーザーがいない場合のみ作成
        if User.query.first() is None:
            # 管理者ユーザーの作成
            admin_user = User(
                name='admin',
                email='admin@example.com',
                is_admin=True
            )
            admin_user.set_password('password123')

            # 一般ユーザーの作成
            test_user = User(
                name='testuser',
                email='test@example.com',
                is_admin=False
            )
            test_user.set_password('password123')

            db.session.add(admin_user)
            db.session.add(test_user)
            db.session.commit()

            print("✅ 初期ユーザーを作成しました")
            print("👤 管理者: admin / password123")
            print("👤 一般: testuser / password123")
        else:
            print("✅ データベースは既に初期化されています")

if __name__ == '__main__':
    init_database()
```

### 7. 動作確認用のルートの追加

```python
# app/__init__.py (テスト用ルートの追加)

def create_app(config_object=None):
    # ... 既存のコード ...

    # Day 2 テスト用ルート
    @app.route('/users')
    def list_users():
        from app.models.user import User
        users = User.query.all()
        user_list = '<h2>👥 登録ユーザー一覧</h2><ul>'
        for user in users:
            admin_badge = ' 👑' if user.is_admin else ''
            user_list += f'<li>{user.name} ({user.email}){admin_badge}</li>'
        user_list += '</ul>'
        return f'''
        <div style="font-family: Arial, sans-serif; max-width: 800px; margin: 50px auto; padding: 20px;">
            <h1>🎓 Day 2: データベース設計完了！</h1>
            {user_list}
            <p><a href="/">← トップページに戻る</a></p>
        </div>
        '''

    # ... 既存のコード ...

    return app
```

### 8. Taskfile.yml の更新

```yaml
# Taskfile.yml (init-db タスクの更新)
version: "3"

tasks:
  run:
    desc: "開発サーバーを起動"
    cmd: poetry run python wsgi.py

  shell:
    desc: "Flaskシェルを起動"
    cmd: poetry run flask shell

  install:
    desc: "依存関係をインストール"
    cmd: poetry install

  init-db:
    desc: "データベースを初期化"
    cmd: |
      export FLASK_APP=wsgi.py
      poetry run flask db init || true
      poetry run flask db migrate -m "Initial migration" || true
      poetry run flask db upgrade || true
      poetry run python init_db.py

  reset-db:
    desc: "データベースをリセット"
    cmd: |
      rm -rf migrations/ instance/
      task init-db
```

---

## ポイント解説

### 1. SQLAlchemy 2.0 の新しい型注釈

現在のアプリでは、最新の SQLAlchemy 2.0 の型注釈を使用しています：

```python
# 新しい書き方
id: Mapped[int] = mapped_column(db.Integer, primary_key=True)
name: Mapped[str] = mapped_column(db.String(120), unique=True, nullable=False)
```

**メリット:**

- 型安全性の向上（IDE がエラーを検出）
- コードの可読性向上
- 現代的な Python の書き方

### 2. パスワードセキュリティ

パスワードは絶対に**平文で保存してはいけません**。これは、**家の鍵を玄関先に置いておく**ようなものです。

```python
def set_password(self, password: str) -> None:
    """パスワードをハッシュ化して設定"""
    self.password_hash = generate_password_hash(password)
```

Werkzeug の`generate_password_hash`を使って安全にハッシュ化します。

### 3. Flask-Login との連携

`UserMixin`を継承することで、Flask-Login が要求する以下のメソッドが自動的に実装されます：

- `is_authenticated`
- `is_active`
- `is_anonymous`
- `get_id()`

---

## 今日の成果

以下の手順で動作確認をしてください：

```bash
# 1. データベースの初期化
task init-db

# 2. サーバーの起動
task run

# 3. ブラウザでの確認
# http://localhost:5000 - トップページ
# http://localhost:5000/users - ユーザー一覧
```

**期待される結果:**

- トップページに「Day 2: データベース設計完了！」が表示
- `/users` ページで管理者ユーザー(admin)と一般ユーザー(testuser)が表示される
- 管理者には 👑 マークが付いている

---

## まとめ

- SQLAlchemy 2.0 を使った現代的なモデル設計を実装
- パスワードハッシュ化によるセキュアな認証基盤を構築
- Flask-Migrate によるデータベースバージョン管理を導入
- テストデータ作成による動作確認環境を整備

---

**明日は**: 今日作成した User モデルを使って、ログイン・ログアウト機能を実装し、実際の認証システムを動作させます！
