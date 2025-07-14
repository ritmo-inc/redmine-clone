# Day 2: データベース設計とユーザーモデルの理解

## 今日のゴール

データベースの基本概念を理解し、ユーザー認証機能の土台となる User モデルを学習する。

## なぜこれを学ぶのか？

Web アプリケーションにおいて、データベースは「情報の宝庫」です。これは、図書館の本棚のようなもので、情報を整理して保管し、必要な時に素早く取り出せるようにします。

ユーザー認証機能は、あなたの家の鍵のようなものです。正しい鍵を持つ人だけが中に入れるように、正しいユーザーだけがアプリケーションにアクセスできるようにします。

## 実装内容

### 1. データベースの基本概念

#### データベースとは？

データベースは、情報を体系的に整理して保存するシステムです。今回は SQLite という軽量なデータベースを使用します。

#### テーブルとは？

テーブルは、データベース内の情報を整理する「表」のようなものです。Excel の表をイメージしてください。

#### レコードとカラム

- **レコード（行）**: 一つの情報のまとまり（例：一人のユーザー情報）
- **カラム（列）**: 情報の種類（例：名前、メールアドレス、パスワード）

### 2. User モデルの設計

現在の User モデルを確認してみましょう：

```python
# app/models/user.py
from datetime import datetime
from typing import Optional
from flask_login import UserMixin
from werkzeug.security import check_password_hash, generate_password_hash
from app.models import db

class User(UserMixin, db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    first_name = db.Column(db.String(50), nullable=False)
    last_name = db.Column(db.String(50), nullable=False)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
```

### 3. 各フィールドの説明

#### 主キー（Primary Key）

```python
id = db.Column(db.Integer, primary_key=True)
```

- 各ユーザーを一意に識別する ID
- 自動的に連番が割り当てられる

#### 基本情報

```python
username = db.Column(db.String(80), unique=True, nullable=False)
email = db.Column(db.String(120), unique=True, nullable=False)
```

- `unique=True`: 重複を許可しない
- `nullable=False`: 空値を許可しない

#### セキュリティ

```python
password_hash = db.Column(db.String(255), nullable=False)
```

- パスワードは暗号化して保存
- 元のパスワードは保存しない（セキュリティ上の理由）

#### 管理情報

```python
is_active = db.Column(db.Boolean, default=True, nullable=False)
created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
```

### 4. データベースの初期化

データベースを初期化するスクリプトを作成しました：

```python
# init_db.py
#!/usr/bin/env python3
"""
データベース初期化スクリプト
"""
import os
import sys

# プロジェクトルートをパスに追加
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from app import create_app
from app.models import db

def init_database() -> None:
    """データベースを初期化する"""
    app = create_app()

    with app.app_context():
        # データベーステーブルを作成
        db.create_all()
        print("Database tables created successfully!")

if __name__ == "__main__":
    init_database()
```

### 5. データベースの操作

#### 作成・実行方法

```bash
# データベースを初期化
poetry run python init_db.py

# アプリケーションを起動
poetry run python wsgi.py
```

## ポイント解説

### 1. パスワードのセキュリティ

パスワードを保存する時は、「ハッシュ化」という暗号化を行います。これは、元のパスワードを推測できないように変換することです。

```python
def set_password(self, password: str) -> None:
    """パスワードをハッシュ化して保存"""
    self.password_hash = generate_password_hash(password)

def check_password(self, password: str) -> bool:
    """パスワードが正しいかチェック"""
    return check_password_hash(self.password_hash, password)
```

### 2. Flask-Login との連携

`UserMixin`を継承することで、Flask-Login が提供する認証機能を使用できます：

- `is_authenticated`: ユーザーが認証済みかどうか
- `is_active`: ユーザーがアクティブかどうか
- `is_anonymous`: 匿名ユーザーかどうか
- `get_id()`: ユーザー ID を取得

### 3. データベースの制約

- **NOT NULL 制約**: 必須フィールドの設定
- **UNIQUE 制約**: 重複を防ぐ設定
- **DEFAULT 値**: デフォルト値の設定

## 今日の成果

1. データベースの基本概念を理解しました
2. User モデルの設計を学習しました
3. セキュリティを考慮したパスワード処理を理解しました
4. データベース初期化スクリプトを作成しました

## まとめ

- データベースは情報を整理して保存するシステム
- User モデルは認証機能の土台となる重要な設計
- パスワードは必ずハッシュ化して保存する
- 適切な制約を設定することでデータの整合性を保つ

## 更新履歴

- Day 2: 初版作成
