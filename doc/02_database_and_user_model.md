# Day 2: データベース設計とユーザーモデルの理解

## 今日のゴール

タスク管理アプリケーションの基盤となるデータベースの基本概念を理解し、ユーザー認証機能の土台となる User モデルを詳しく学習する。

## なぜこれを学ぶのか？

アプリケーションは、データなしには存在できません。ユーザーの情報、タスクの内容、プロジェクトの詳細など、すべてがデータベースに保存されます。これは、図書館の本の管理システムのようなものです。本（データ）を整理し、誰がいつ借りたか（ユーザー情報）を記録し、効率的に検索できる仕組みが必要です。

今日学ぶ User モデルは、アプリケーションの「人」の部分を担当する重要な基盤です。

## 実装内容

### 1. データベースの基本概念

データベースは、以下のような階層構造を持っています：

```
データベース
├── テーブル (Table)
│   ├── 行 (Row/Record) = 1件のデータ
│   └── 列 (Column/Field) = データの項目
└── リレーション (Relationship) = テーブル間の関係
```

### 2. User モデルの構造理解

現在の User モデルを確認してみましょう：

```python
# app/models/user.py の主要な部分
class User(UserMixin, db.Model):
    __tablename__ = "user"

    # 基本情報
    id: Mapped[int] = mapped_column(db.Integer, primary_key=True)
    name: Mapped[str] = mapped_column(db.String(120), unique=True, nullable=False)
    email: Mapped[str] = mapped_column(db.String(120), unique=True, nullable=False)
    password: Mapped[str] = mapped_column(db.String(255), nullable=False)

    # 追加情報
    department: Mapped[Optional[str]] = mapped_column(db.String(120), nullable=True)
    display_name: Mapped[Optional[str]] = mapped_column(db.String(120), nullable=True)
    is_admin: Mapped[bool] = mapped_column(db.Boolean, default=False)
    is_active: Mapped[bool] = mapped_column(db.Boolean, default=True)

    # タイムスタンプ
    created_at: Mapped[datetime] = mapped_column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
```

### 3. 各フィールドの詳細理解

#### 基本情報フィールド

- **id**: 主キー。各ユーザーを一意に識別する番号
- **name**: ユーザー名。重複不可（unique=True）
- **email**: メールアドレス。重複不可でログイン時に使用
- **password**: パスワード。ハッシュ化して保存（セキュリティ対策）

#### 追加情報フィールド

- **department**: 部署名。任意項目（nullable=True）
- **display_name**: 表示名。システム内での表示に使用
- **is_admin**: 管理者権限フラグ。True/False
- **is_active**: アクティブ状態。無効化されたユーザーは False

#### タイムスタンプフィールド

- **created_at**: 作成日時。自動設定
- **updated_at**: 更新日時。レコード更新時に自動更新

### 4. セキュリティ機能の理解

User モデルには、重要なセキュリティ機能が実装されています：

```python
def set_password(self, password: str) -> None:
    """パスワードをハッシュ化して設定"""
    self.password = generate_password_hash(password)

def check_password(self, password: str) -> bool:
    """パスワードが正しいかチェック"""
    return check_password_hash(self.password, password)
```

### 5. データベースの実際の確認

現在のデータベースの状態を確認してみましょう：

```bash
# SQLiteデータベースの確認
poetry run python -c "from app import create_app, db; app = create_app(); app.app_context().push(); print('Users:', db.session.query(User).count())"
```

## ポイント解説

### 1. なぜパスワードをハッシュ化するのか？

パスワードをそのままデータベースに保存することは、家の鍵を玄関に置いておくようなものです。もしデータベースが漏洩しても、ハッシュ化されたパスワードから元のパスワードを逆算することは非常に困難です。

### 2. 主キー（Primary Key）の重要性

主キーは、テーブル内の各行を一意に識別するためのフィールドです。これは、住民票の番号のようなもので、同じ名前の人がいても、番号で区別できます。

### 3. nullable=True と nullable=False の使い分け

- **nullable=False**: 必須項目。空の値は許可されない
- **nullable=True**: 任意項目。空の値も許可される

これは、履歴書の記入で「氏名」は必須だが、「趣味」は任意であることと同じです。

## 今日の成果

1. データベースの基本概念を理解しました
2. User モデルの構造と各フィールドの役割を把握しました
3. セキュリティ機能（パスワードハッシュ化）の重要性を学びました
4. データベース設計の基本原則を習得しました

## まとめ

- データベースは、アプリケーションの「記憶装置」として機能
- User モデルは、認証機能の土台となる重要なコンポーネント
- セキュリティを考慮した設計が、安全なアプリケーション開発の基本
- 適切なデータ型とフィールド設計が、後の開発効率に大きく影響

## 更新履歴

- Day 2: 初版作成
