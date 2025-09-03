---
marp: true
theme: default
class:
  - lead
  - invert

style: |
  .production-hero {
    background: linear-gradient(135deg, #3b82f6 0%, #1d4ed8 100%);
    color: white;
    padding: 30px;
    border-radius: 15px;
    margin: 20px 0;
    text-align: center;
    box-shadow: 0 8px 32px rgba(59, 130, 246, 0.3);
  }
  .feature-card {
    background: linear-gradient(135deg, #1e293b 0%, #334155 100%);
    border: 2px solid #3b82f6;
    border-radius: 12px;
    padding: 20px;
    margin: 15px 0;
    box-shadow: 0 4px 16px rgba(0, 0, 0, 0.2);
  }
  .code-block {
    background: #0f172a;
    border: 1px solid #334155;
    border-radius: 8px;
    padding: 20px;
    margin: 15px 0;
    font-family: 'JetBrains Mono', monospace;
  }
  .success {
    background: linear-gradient(135deg, #10b981 0%, #059669 100%);
    color: white;
    padding: 15px;
    border-radius: 8px;
    margin: 15px 0;
  }
---

# Day 20: 🌐 Render での本番デプロイ

<div class="production-hero">
  <h2>🎯 ついに公開！</h2>
  <p>20日間の成果を世界に発信しよう</p>
</div>

---

## 今日学ぶこと 🎯

昨日準備したアプリケーションを実際に Render へデプロイし、世界中からアクセス可能な Web アプリケーションとして公開します。

---

### 📊 実装ステップ一覧

| パート | 内容 | ステップ数 | 所要時間 |
|--------|------|-----------|----------|
| **Part 1** | GitHubリポジトリ準備 | 2ステップ | 10分 |
| **Part 2** | Renderアカウント作成 | 2ステップ | 10分 |
| **Part 3** | データベース作成 | 2ステップ | 15分 |
| **Part 4** | Webサービス作成 | 3ステップ | 20分 |
| **Part 5** | 環境変数設定 | 2ステップ | 10分 |
| **Part 6** | デプロイ実行 | 2ステップ | 15分 |
| **Part 7** | 動作確認 | 2ステップ | 10分 |
| **合計** | - | **15ステップ** | **約90分** |

---

### 🌍 デプロイプロセス概要

| ステップ | 作業内容 | プラットフォーム | 時間 |
|--------|----------|--------------|------|
| **1. リポジトリ準備** | コードプッシュ | GitHub | 10分 |
| **2. アカウント連携** | GitHubログイン | Render | 10分 |
| **3. データベース設定** | PostgreSQL作成 | Render | 15分 |
| **4. アプリ設定** | Web Service作成 | Render | 20分 |
| **5. 環境設定** | 環境変数設定 | Render | 10分 |
| **6. デプロイ実行** | 自動ビルド | Render | 15分 |
| **7. 動作確認** | アプリテスト | ブラウザ | 10分 |

---

### 📝 必須設定項目

| 設定項目 | 値の例 | 用途 |
|----------|-------|------|
| **FLASK_ENV** | production | 本番モード指定 |
| **SECRET_KEY** | 自動生成 | セッション暗号化 |
| **DATABASE_URL** | 自動設定 | DB接続情報 |
| **ADMIN_PASSWORD** | ユーザー指定 | 初期管理者PW |
| **PYTHON_VERSION** | 3.11.0 | Pythonバージョン |

---

### 🔧 Renderサービス設定

| 設定項目 | 値 | 理由 |
|----------|-------|------|
| **Runtime** | Python 3 | Flaskアプリケーション |
| **Build Command** | ./build.sh | カスタムビルド |
| **Start Command** | gunicorn wsgi:app | WSGIサーバー |
| **Plan** | Free | 無料プラン |
| **Region** | Oregon (US West) | レイテンシ最適化 |

---

### 🚑 トラブルシューティング表

| エラー内容 | 原因 | 解決方法 |
|-----------|------|----------|
| **Python version not found** | Pythonバージョン未指定 | runtime.txt作成 |
| **Database connection error** | DB URL設定ミス | 環境変数確認 |
| **Static files 表示エラー** | スタティックファイル配信エラー | ルート追加 |
| **Adminログイン不可** | 初期ユーザー未作成 | シェルで確認 |

---

## なぜこれを学ぶのか？

20 日間かけて作成したタスク管理アプリケーションを、**実際に使える形で世界に公開**するため。これが開発者としての大きな達成感となります！

---

## 実装内容

### ステップ 1: GitHub リポジトリの準備

まず、コードを GitHub にプッシュします：

```bash
# .gitignoreファイルを確認・更新
echo "
# Python
__pycache__/
*.pyc
*.pyo
*.pyd
.Python
env/
venv/
.venv/

# Flask
instance/
.flaskenv

# Database
*.db
*.sqlite

# Environment variables
.env

# IDE
.vscode/
.idea/

# Logs
*.log
logs/

# OS
.DS_Store
Thumbs.db
" > .gitignore

# Gitで管理（まだしていない場合）
git add .
git commit -m "Ready for Render deployment"
git push origin main
```

### ステップ 2: Render アカウントの作成

1. **Render サイトにアクセス**: https://render.com
2. **GitHub でサインアップ**: 「Sign Up」→「GitHub」を選択
3. **GitHub リポジトリ連携**: Render にリポジトリアクセスを許可

### ステップ 3: PostgreSQL データベースの作成

1. **Render ダッシュボード**で「New」→「PostgreSQL」を選択
2. **データベース設定**:
   - Name: `redmine-clone-db`
   - Database Name: `redmine_clone`
   - User: `redmine_user`
   - Region: `Oregon (US West)`
   - Plan: `Free` を選択
3. **Create Database**をクリック

### ステップ 4: Web サービスの作成

1. **Render ダッシュボード**で「New」→「Web Service」を選択
2. **GitHub リポジトリを選択**:
   - 先ほど連携したリポジトリを選択
   - 「Connect」をクリック
3. **サービス設定**:
   - Name: `redmine-clone`
   - Region: `Oregon (US West)`
   - Branch: `main`
   - Runtime: `Python 3`
   - Build Command: `./build.sh`
   - Start Command: `gunicorn wsgi:app`
   - Plan: `Free` を選択

### ステップ 5: 環境変数の設定

**Environment Variables**セクションで以下を設定：

```bash
# 必須環境変数
FLASK_ENV=production
PYTHON_VERSION=3.11.0

# データベース接続（自動生成される値を使用）
DATABASE_URL=[Renderが自動設定]

# セキュリティ
SECRET_KEY=[Auto-generate]  # Renderの自動生成機能を使用

# 管理者パスワード
ADMIN_PASSWORD=your-secure-password-here
```

### ステップ 6: ビルドスクリプトの作成

```bash
#!/usr/bin/env bash
# build.sh

set -o errexit

echo "🚀 Renderデプロイを開始します..."

# 依存関係のインストール
echo "📦 依存関係をインストール中..."
pip install --upgrade pip
pip install -r requirements.txt

# データベースマイグレーション
echo "🗃️ データベースを準備中..."
python -c "
import os
os.environ.setdefault('FLASK_APP', 'wsgi.py')
"

flask db upgrade

# 管理者ユーザーの作成
echo "👤 管理者ユーザーを準備中..."
python -c "
from app import create_app, db
from app.models.user import User
import os

app = create_app('production')
with app.app_context():
    # 既存の管理者をチェック
    admin = User.query.filter_by(username='admin').first()
    if not admin:
        admin = User(
            username='admin',
            email='admin@example.com',
            display_name='システム管理者',
            is_admin=True
        )
        admin.set_password(os.environ.get('ADMIN_PASSWORD', 'admin123'))
        db.session.add(admin)
        db.session.commit()
        print('✅ 管理者ユーザーを作成しました')
    else:
        print('✅ 管理者ユーザーは既に存在します')
"

echo "✅ ビルド完了！"
```

### ステップ 7: requirements.txt の最終確認

```txt
# requirements.txt
Flask==3.0.0
Flask-SQLAlchemy==3.1.1
Flask-Migrate==4.0.5
Flask-Login==0.6.3
Flask-WTF==1.2.1
WTForms==3.1.1
email-validator==2.1.0.post1
Werkzeug==3.0.1
gunicorn==21.2.0
psycopg2-binary==2.9.9
python-dotenv==1.0.0
```

### ステップ 8: デプロイの実行

1. **Create Web Service**をクリック
2. **自動デプロイ開始**: Render が自動的にビルドを開始
3. **ログ確認**: デプロイログでエラーがないか確認
4. **デプロイ完了**: 数分後に`https://your-app-name.onrender.com`でアクセス可能

### ステップ 9: デプロイ後の確認

```bash
# ローカルでデプロイ状況をチェック
curl https://your-app-name.onrender.com/health

# または、ブラウザで以下を確認：
# 1. https://your-app-name.onrender.com にアクセス
# 2. 管理者でログイン（admin / 設定したパスワード）
# 3. タスク作成・編集・削除が正常に動作するか
# 4. プロジェクト管理機能が動作するか
```

### ステップ 10: カスタムドメインの設定（オプション）

無料プランでもカスタムドメインが使用可能：

1. **Settings** → **Custom Domains**
2. **Add Custom Domain**でドメインを追加
3. **DNS 設定**で CNAME レコードを設定：
   ```
   CNAME www your-app-name.onrender.com
   ```

### ステップ 11: 監視とアラートの設定

```python
# app/routes/health.py（新規作成）
from flask import Blueprint, jsonify
from app import db
from app.models.user import User

health_bp = Blueprint('health', __name__)

@health_bp.route('/health')
def health_check():
    """ヘルスチェックエンドポイント"""
    try:
        # データベース接続確認
        user_count = User.query.count()

        return jsonify({
            'status': 'healthy',
            'database': 'connected',
            'users': user_count,
            'message': 'アプリケーションは正常に動作しています'
        }), 200

    except Exception as e:
        return jsonify({
            'status': 'unhealthy',
            'error': str(e),
            'message': 'アプリケーションに問題があります'
        }), 500

@health_bp.route('/version')
def version():
    """バージョン情報"""
    return jsonify({
        'app': 'Redmine Clone',
        'version': '1.0.0',
        'author': 'Redmineクローン教材',
        'description': '21日間で作成したタスク管理アプリケーション'
    })
```

### ステップ 12: 継続的デプロイの確認

```bash
# 小さな変更をコミットしてデプロイテスト
echo "<!-- Updated: $(date) -->" >> app/templates/base.html
git add .
git commit -m "Test automatic deployment"
git push origin main

# Renderダッシュボードでデプロイ状況を確認
```

---

## トラブルシューティング

### よくある問題と解決方法

#### 1. ビルドエラー: Python version not found

```bash
# runtime.txtファイルを作成
echo "python-3.11.0" > runtime.txt
git add runtime.txt
git commit -m "Add Python version specification"
git push origin main
```

#### 2. データベース接続エラー

```bash
# 環境変数DATABASe_URLを確認
# Renderダッシュボード → Environment → DATABASE_URL
```

#### 3. Static files が表示されない

```python
# app/__init__.py に追加
@app.route('/static/<path:filename>')
def serve_static(filename):
    return send_from_directory('static', filename)
```

#### 4. 管理者ユーザーでログインできない

```bash
# Renderのシェルアクセスで確認
# Dashboard → Shell → "Open Shell"
python -c "
from app import create_app, db
from app.models.user import User
app = create_app('production')
with app.app_context():
    admin = User.query.filter_by(username='admin').first()
    print(f'Admin exists: {admin is not None}')
"
```

---

## ポイント解説

**Render デプロイの特徴**

1. **Zero Configuration**: 複雑な設定が不要
2. **自動 HTTPS**: SSL 証明書が自動で設定
3. **自動スケーリング**: トラフィックに応じてスケール
4. **GitHub 連携**: push すると自動デプロイ

デプロイは大事な発表会と同じです。**十分な準備と適切な練習で、必ず良い結果が得られます**！

---

## 今日の成果確認

🎉 **おめでとうございます！あなたのアプリケーションが世界中からアクセス可能になりました！**

| 確認項目 | URL例 | 期待する動作 |
|---------|-------|-------------|
| **アプリアクセス** | https://your-app-name.onrender.com | アプリが正常表示される |
| **ユーザー登録** | /register | アカウント作成が動作する |
| **ログイン機能** | /login | 管理者ログインが動作する |
| **タスク管理** | /tasks | CRUD操作が全て動作する |
| **プロジェクト管理** | /projects | プロジェクト機能が動作する |
| **レスポンシブ対応** | モバイル端末 | スマホでも正常表示される |
| **HTTPS接続** | https://... | SSL証明書が有効 |

**デプロイURL例**: `https://redmine-clone-abc123.onrender.com`

---

## まとめ

- **世界公開**: 21 日間の成果が実際に使えるアプリケーションに
- **継続的デプロイ**: Git で管理されたコードが自動デプロイ
- **本番レベル**: セキュリティとパフォーマンスを考慮した設定
- **拡張可能**: 今後の機能追加も簡単にデプロイ可能

明日は完成祝賀と今後の発展について学びます！
