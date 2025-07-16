# 🔰 初心者向けガイド - Redmine Clone 教材

## はじめに

この教材は **プログラミング初心者でも 30 日間で Web アプリケーションを作れるようになる** ことを目標としています。

## 📚 このリポジトリの使い方

### 1. 改善されたファイル構造（最新の初心者向け統一構造）

```
app/
├── routes/              # 📁 すべての機能（統一構造）
│   ├── user.py         # ユーザー機能（ログイン、登録など）
│   ├── project.py      # プロジェクト機能（プロジェクト作成、管理など）
│   ├── task.py         # タスク機能（タスク作成、管理など）
│   ├── main.py         # メイン機能（ダッシュボードなど）
│   ├── notification.py # 通知機能（簡略版）
│   ├── search_simple.py # 検索機能（シンプル版）
│   └── ...             # その他の機能
├── models/             # 📁 データベース設計
├── forms/              # 📁 フォーム設計
├── templates/          # 📁 画面デザイン（HTML）
└── static/             # 📁 CSS、JavaScript等
```

**重要**: 複雑なファイルは削除され、初心者が理解しやすいシンプルなファイルのみが残されています。

### 2. 学習の進め方

**Step 1**: 基本概念の理解

- ユーザー登録・ログイン機能から始める
- HTML フォームとサーバー処理の関係を理解

**Step 2**: データベース操作

- ユーザー情報の保存・取得
- 基本的な CRUD 操作を学習

**Step 3**: 機能拡張

- プロジェクト機能の追加
- タスク機能の追加

## 🚫 初心者が避けるべき複雑な機能

初心者のうちは以下の機能には手を出さないでください：

- **API 作成**: REST API や JSON 形式のデータ処理（削除済み）
- **複雑なセキュリティ**: CSRF 保護、レート制限など（簡略化済み）
- **高度な設計パターン**: リポジトリパターン、サービス層など（削除済み）
- **型アノテーション**: `Optional[str]`, `List[Dict[str, Any]]` など（削除済み）

## 💡 初心者向けコーディングのコツ

### 1. 一度に一つの機能だけ作る

```python
# ❌ 複雑すぎる例
@app.route("/api/tasks", methods=["GET", "POST", "PUT", "DELETE"])
def handle_tasks():
    # 複数の処理が混在

# ✅ シンプルな例
@app.route("/task/new", methods=["GET", "POST"])
def create_task():
    # 一つの処理に集中
```

### 2. 変数名は日本語で理解できるようにする

```python
# ❌ 分かりにくい例
u = User.query.filter_by(e=email).first()

# ✅ 分かりやすい例
user = User.query.filter_by(email=email).first()
```

### 3. エラー処理はシンプルに

```python
# ❌ 複雑すぎる例
try:
    # 複雑な処理
except (ValidationError, IntegrityError, SQLAlchemyError) as e:
    # 複雑なエラー処理

# ✅ シンプルな例
try:
    # シンプルな処理
except Exception as e:
    flash("エラーが発生しました", "error")
```

## 🎯 30 日間の学習計画

| 週     | 学習内容               | 目標                       |
| ------ | ---------------------- | -------------------------- |
| 1 週目 | 環境構築・ユーザー機能 | ログイン機能完成           |
| 2 週目 | プロジェクト機能       | プロジェクト作成・一覧表示 |
| 3 週目 | タスク機能             | タスク作成・編集・削除     |
| 4 週目 | 機能改善・デプロイ     | 完成品のデプロイ           |

## 🔗 参考リンク

- [Flask 公式ドキュメント（日本語）](https://flask.palletsprojects.com/en/2.3.x/)
- [HTML 基礎](https://developer.mozilla.org/ja/docs/Learn/HTML)
- [CSS 基礎](https://developer.mozilla.org/ja/docs/Learn/CSS)

---

**重要**: この教材は初心者向けに作られています。分からないことがあっても焦らず、一歩ずつ進めてください。
