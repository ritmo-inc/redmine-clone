"""
初心者向けセキュリティガイド
学習用のセキュリティベストプラクティス

このファイルは教材の一部として、Web アプリケーションの
基本的なセキュリティ概念を理解するためのものです。
"""

# 🔐 セキュリティの基本概念

## 1. パスワードセキュリティ

### ❌ 絶対にやってはいけないこと

```python
# 平文でパスワードを保存（危険！）
user.password = "password123"

# データベースに直接パスワードを保存（危険！）
INSERT INTO users (password) VALUES ('password123');
```

### ✅ 正しい方法

```python
# パスワードをハッシュ化して保存
from werkzeug.security import generate_password_hash
user.password_hash = generate_password_hash("password123")

# パスワード確認時もハッシュで比較
from werkzeug.security import check_password_hash
is_valid = check_password_hash(user.password_hash, "password123")
```

## 2. 入力値検証（バリデーション）

### ❌ 危険な例

```python
# ユーザーの入力をそのまま使用（危険！）
name = request.form.get("name")
# nameがNoneや空文字の場合にエラーが発生
```

### ✅ 安全な例

```python
# 入力値を検証してから使用
name = request.form.get("name", "").strip()
if not name:
    flash("名前を入力してください。", "error")
    return redirect(...)
```

## 3. データベース操作

### ❌ SQL インジェクション脆弱性

```python
# 文字列連結によるSQL構築（危険！）
query = f"SELECT * FROM users WHERE email = '{email}'"
```

### ✅ 安全な ORM 使用

```python
# SQLAlchemyのORMを使用（安全）
user = User.query.filter_by(email=email).first()
```

## 4. エラーハンドリング

### ❌ セキュリティ情報の漏洩

```python
# 技術的なエラー情報をユーザーに表示（危険！）
except Exception as e:
    flash(f"Error: {str(e)}", "error")  # データベース情報等が漏洩
```

### ✅ ユーザーフレンドリーなエラー

```python
# 一般的なメッセージのみ表示（安全）
except Exception as e:
    logger.error(f"Database error: {str(e)}")  # ログには詳細を記録
    flash("処理に失敗しました。", "error")      # ユーザーには一般的なメッセージ
```

## 5. 設定管理

### ❌ ハードコーディング

```python
# コードに直接秘密情報を書く（危険！）
SECRET_KEY = "my-secret-key-123"
DATABASE_URL = "postgresql://user:pass@localhost/db"
```

### ✅ 環境変数使用

```python
# 環境変数から取得（安全）
SECRET_KEY = os.environ.get("SECRET_KEY")
if not SECRET_KEY:
    raise ValueError("SECRET_KEY must be set")
```

## 📚 さらに学ぶべきトピック

本番環境では以下の追加対策も重要です：

1. **HTTPS の使用** - 通信の暗号化
2. **レート制限** - 攻撃者による大量リクエストの防止
3. **CSRF 対策** - 悪意のあるリクエストの防止
4. **XSS 対策** - 悪意のあるスクリプト実行の防止
5. **ログ監視** - 異常なアクセスパターンの検出
6. **定期的なセキュリティ更新** - 脆弱性の修正

## 🎯 このプロジェクトでの実装

この Redmine クローンでは以下のセキュリティ機能を実装しています：

- パスワードハッシュ化（werkzeug.security 使用）
- 入力値検証（フォームバリデーション）
- ORM 使用による SQL インジェクション対策
- CSRF 保護（Flask-WTF 使用）
- エラーハンドリングの統一化

学習を進めながら、これらの機能がどのように実装されているか
確認してみましょう！
