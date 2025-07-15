# Day 2: データベース設計とユーザーモデル

## 今日のゴール

データベースの基本概念を理解し、ユーザー認証機能の土台となる User モデルを実装します。

## なぜこれを学ぶのか？

Web アプリケーションにおいて、データベースは**「図書館の書庫」**です。図書館で本を適切に整理して保管するように、データベースでは情報を整理して保管し、必要な時に素早く取り出せるようにします。

ユーザー認証機能は、**オフィスビルの入館証**のようなものです。正しい入館証を持つ人だけがビルにアクセスできるように、正しいユーザーだけがアプリケーションにアクセスできるようにします。

## 実装内容

### 1. データベースの基本概念

#### SQLAlchemy 2.0 の新しい型注釈

このプロジェクトでは、SQLAlchemy 2.0 の最新機能を使用しています：

```python
from sqlalchemy.orm import Mapped, mapped_column

class User(UserMixin, db.Model):
    __tablename__ = "user"

    # 新しい型注釈の書き方
    id: Mapped[int] = mapped_column(db.Integer, primary_key=True)
    name: Mapped[str] = mapped_column(db.String(120), unique=True, nullable=False)
```

**新しい書き方のメリット:**

- 型安全性の向上（IDE がエラーを検出）
- コードの可読性向上
- 現代的な Python の書き方

### 2. 完全な User モデルの設計

現在の User モデルは以下の構造になっています：

```python
# app/models/user.py
class User(UserMixin, db.Model):
    __tablename__ = "user"

    # 基本フィールド
    id: Mapped[int] = mapped_column(db.Integer, primary_key=True)
    name: Mapped[str] = mapped_column(db.String(120), unique=True, nullable=False)
    email: Mapped[str] = mapped_column(db.String(120), unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(db.String(255), nullable=False)

    # プロファイル情報
    display_name: Mapped[Optional[str]] = mapped_column(db.String(120), nullable=True)
    department: Mapped[Optional[str]] = mapped_column(db.String(120), nullable=True)

    # 権限・状態
    is_admin: Mapped[bool] = mapped_column(db.Boolean, default=False)
    is_active: Mapped[bool] = mapped_column(db.Boolean, default=True)

    # タイムスタンプ
    created_at: Mapped[datetime] = mapped_column(db.DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )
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
