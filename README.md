# Redmine クローン - 30日間完成教材

Redmine にインスパイアされた、Flask ベースの本格的なタスク管理システム教材です。  
30日間の段階的な学習プログラムで、プロダクションレベルのWebアプリケーション開発を習得できます。

## 🎯 教材の特徴

- **段階的な学習**: Day 1〜30の体系的なカリキュラム
- **実践的な実装**: 実際のプロダクトと同等の機能
- **モダンな技術**: Flask, SQLAlchemy, Bootstrap 5
- **品質重視**: セキュリティ、パフォーマンス、UI/UX
- **完全な教材**: 詳細なドキュメントとコメント

## 📚 学習進度 (Day 27 完了 - 教材実装完了)

### Phase 1: 基礎機能 (Day 1-15) ✅
- [x] 環境構築とプロジェクト初期化
- [x] ユーザー認証システム
- [x] プロジェクト管理機能
- [x] タスク管理システム
- [x] 時間記録機能

### Phase 2: 高度な機能 (Day 16-24) ✅
- [x] プロジェクト管理拡張
- [x] 検索・フィルタリング
- [x] コメント・添付ファイル
- [x] 通知システム
- [x] ダッシュボード
- [x] レポート・CSV出力
- [x] UI/UX・モバイル対応
- [x] 一括操作機能
- [x] テンプレート・ワークフロー

### Phase 3: 分析・最適化・完成 (Day 25-27) ✅
- [x] **Day 25**: データ可視化・分析機能
- [x] **Day 26**: ユーザー管理・パフォーマンス
- [x] **Day 27**: セキュリティ強化・最終調整

**🎉 30日間教材の中核機能は Day 27 で完成済み！**  
残りのDay 28-30は追加のUI/UX改善や最終品質保証として位置づけ

## 🚀 主な実装機能

### ✅ 完成済み機能
- **認証システム**: ログイン、ログアウト、パスワードリセット
- **プロジェクト管理**: CRUD操作、メンバー管理、権限制御
- **タスク管理**: 作成、編集、ステータス管理、優先度設定
- **時間記録**: 作業時間の記録、レポート生成
- **検索機能**: 高度な検索、フィルタリング、保存された検索
- **コメント・添付**: タスクへのコメント、ファイル添付
- **通知システム**: リアルタイム通知、メール通知
- **ダッシュボード**: 個人・プロジェクト別ダッシュボード
- **レポート機能**: CSV出力、データ可視化
- **一括操作**: 複数タスクの一括更新・削除
- **テンプレート**: タスクテンプレート、ワークフロー自動化
- **データ分析**: Chart.js による可視化、統計情報
- **ユーザープロファイル**: プロファイル管理、アバター、設定
- **セキュリティ**: レート制限、ファイル検証、監査ログ
- **パフォーマンス**: 監視機能、最適化、キャッシュ

### 🛡️ セキュリティ機能
- CSRF保護
- ファイルアップロード制限
- パスワード強度チェック
- レート制限
- 監査ログ
- エラーハンドリング

## 🛠 技術仕様

- **Python**: 3.11.11
- **フレームワーク**: Flask 2.3+
- **データベース**: SQLite (開発) / PostgreSQL (本番)
- **ORM**: SQLAlchemy 2.0
- **UI**: Bootstrap 5, Chart.js
- **認証**: Flask-Login
- **タスク管理**: Poetry
- **品質保証**: Black, isort, mypy, flake8

## 📖 教材ドキュメント

各日の学習内容は `doc/` フォルダに詳しく記載されています：

- `doc/01_setup_environment.md` - 環境構築
- `doc/25_data_visualization_analytics.md` - データ可視化
- `doc/26_user_management_performance.md` - ユーザー管理
- `doc/27_security_performance_final.md` - セキュリティ強化
- その他、全30日分の教材を提供

## クイックスタート

### asdf の使用

```bash
# まだasdfをインストールしていない場合
git clone https://github.com/asdf-vm/asdf.git ~/.asdf --branch v0.13.1

# シェルに追加（bashの場合）
echo '. "$HOME/.asdf/asdf.sh"' >> ~/.bashrc
echo '. "$HOME/.asdf/completions/asdf.bash"' >> ~/.bashrc

# Pythonプラグインの追加
asdf plugin add python

# Python 3.11.11のインストール
asdf install python 3.11.11
asdf global python 3.11.11

# Poetryのインストール
curl -sSL https://install.python-poetry.org | python3 -
```

### プロジェクトのセットアップ

1. リポジトリをクローン:

   ```bash
   git clone https://github.com/yourusername/redmine-clone.git
   cd redmine-clone
   ```

2. 依存関係のインストール:

   ```bash
   poetry install
   ```

3. 環境ファイルの作成:

   ```bash
   cp .env.example .env
   ```

4. データベースの初期化とセットアップ:

   ```bash
   task setup  # データベース初期化 + サンプルデータ投入
   ```

5. 開発サーバーの実行:
   ```bash
   task run  # または poetry run flask run
   ```

アプリケーションは http://127.0.0.1:5000 で利用できます。

### デフォルトアカウント

```
管理者: admin@example.com / password123
一般ユーザー: user@example.com / password123
```

アプリケーションは http://localhost:5000 で利用可能になります

### 🎮 デフォルトログイン情報

サンプルデータ読み込み後は以下でログインできます：

**管理者アカウント:**
- メール: `admin@example.com`
- パスワード: `password123`

**一般ユーザーアカウント:**
- メール: `user1@example.com` / `user2@example.com`
- パスワード: `password123`

## 開発

### VSCode のセットアップ

1. 推奨拡張機能のインストール:

   - VSCode を開く
   - Ctrl/Cmd + Shift + P を押す
   - "Show Recommended Extensions"と入力
   - すべての推奨拡張機能をインストール

2. Python インタープリターの設定:
   - Ctrl/Cmd + Shift + P を押す
   - "Python: Select Interpreter"と入力
   - .venv フォルダからインタープリターを選択

### 🧪 テストの実行

```bash
poetry run pytest  # 基本テスト実行
poetry run pytest --cov=app --cov-report=term-missing  # カバレッジ付き
```

### 🎨 コード品質管理

フォーマットとリント:

```bash
task format  # または以下を個別実行
poetry run black app/
poetry run isort app/ --profile black
poetry run mypy app/ --ignore-missing-imports
```

### 📊 開発用コマンド

便利なタスクコマンド（Taskfile.yml定義）:

```bash
task run      # サーバー起動
task format   # コードフォーマット
task test     # テスト実行
task db-init  # データベース初期化
task seed     # サンプルデータ作成
```

## データベースマイグレーション

マイグレーションの作成:

```bash
poetry run flask db migrate -m "migration description"
```

マイグレーションの適用:

```bash
poetry run flask db upgrade
```

マイグレーションの巻き戻し:

```bash
poetry run flask db downgrade
```

## 📁 プロジェクト構造

```
app/
├── __init__.py              # アプリケーションファクトリ
├── core/                   # コア機能
│   ├── analytics_service.py # データ分析
│   ├── dashboard_service.py # ダッシュボード
│   ├── error_handler.py    # エラーハンドリング
│   ├── notification_service.py # 通知
│   ├── performance.py      # パフォーマンス監視
│   ├── security.py         # セキュリティ
│   └── workflow_service.py # ワークフロー
├── models/                 # データモデル
│   ├── user.py            # ユーザーモデル
│   ├── project.py         # プロジェクトモデル
│   ├── task.py            # タスクモデル
│   ├── notification.py    # 通知モデル
│   └── ...
├── routes/                 # ルート定義
│   ├── auth.py            # 認証
│   ├── dashboard.py       # ダッシュボード
│   ├── profile.py         # プロファイル
│   ├── report.py          # レポート
│   └── ...
├── forms/                  # フォーム定義
├── templates/             # Jinja2テンプレート
│   ├── base.html          # ベーステンプレート
│   ├── profile/           # プロファイル関連
│   ├── report/            # レポート関連
│   ├── errors/            # エラーページ
│   └── ...
└── static/                # 静的アセット
    ├── css/               # CSS
    ├── js/                # JavaScript
    └── uploads/           # アップロードファイル

doc/                       # 教材ドキュメント
migrations/                # データベースマイグレーション
tests/                     # テストファイル
```

## 🚀 本番デプロイ

### Render デプロイ

1. このリポジトリをフォーク
2. Render で新しい Web サービスを作成
3. フォークしたリポジトリを接続
4. 環境変数の設定:
   - `PYTHON_VERSION`: 3.11.11
   - `SECRET_KEY`: あなたのシークレットキー
   - `DATABASE_URL`: PostgreSQL接続URL
   - `FLASK_ENV`: production

### Docker デプロイ

```bash
# Dockerイメージのビルド
docker build -t redmine-clone .

# コンテナの実行
docker run -p 5000:5000 redmine-clone
```

## 🤝 貢献・開発参加

1. リポジトリをフォーク
2. 機能ブランチを作成 (`git checkout -b feature/amazing-feature`)
3. 変更をコミット (`git commit -m 'Add some amazing feature'`)
4. ブランチにプッシュ (`git push origin feature/amazing-feature`)
5. プルリクエストを作成

## 📄 ライセンス

このプロジェクトは教材用途で作成されています。詳細は [LICENSE](LICENSE) ファイルを参照してください。

## 🙋‍♂️ サポート

質問や問題がある場合は、[Issues](https://github.com/ritmo-inc/redmine-clone/issues) で報告してください。

---

**開発者向け注意**: このプロジェクトは教材として作成されているため、実際のプロダクション環境での使用前には、追加のセキュリティ対策とテストが必要です。
