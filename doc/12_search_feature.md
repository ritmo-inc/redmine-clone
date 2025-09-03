---
marp: true
theme: default
class:
  - lead
  - invert

style: |
  .search-hero {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    padding: 30px;
    border-radius: 15px;
    margin: 20px 0;
    text-align: center;
    box-shadow: 0 10px 30px rgba(102, 126, 234, 0.3);
  }
  .feature-box {
    background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
    color: white;
    padding: 20px;
    border-radius: 12px;
    margin: 20px 0;
    box-shadow: 0 8px 25px rgba(240, 147, 251, 0.25);
  }
  .code-elegant {
    background: linear-gradient(135deg, #2d3748 0%, #1a1a1a 100%);
    color: #f7fafc;
    padding: 20px;
    border-radius: 10px;
    margin: 15px 0;
    border-left: 4px solid #667eea;
  }
  .tip-box {
    background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
    color: white;
    padding: 15px;
    border-radius: 8px;
    margin: 15px 0;
    box-shadow: 0 6px 20px rgba(79, 172, 254, 0.2);
  }
---

# Day 12: 🔍 シンプル検索機能

<div class="search-hero">

### 🎯 今日の学習目標

この1日の学習を完了すると、以下のスキルが身につきます：

| 学習目標 | 実務での活用場面 | 習得レベル |
|---------|---------------|----------|
| **全文検索実装** | サイト内検索・商品検索機能 | ✅ LIKE演算子とワイルドカード検索 |
| **複合検索条件** | 高度なフィルタリング機能 | ✅ 複数条件の組み合わせ検索 |
| **検索パフォーマンス最適化** | 大規模データベース対応 | ✅ インデックス活用と効率的なクエリ |
| **検索UI設計** | 直感的な検索インターフェース | ✅ リアルタイム検索・サジェスト機能 |
| **検索結果の表示改善** | ユーザビリティ向上 | ✅ ハイライト表示・関連度順並び替え |
| **検索履歴管理** | ユーザー体験向上 | ✅ 過去の検索キーワード保存・再利用 |

### 💼 実務での価値

**なぜ検索機能を学ぶのか？**
- **情報アクセス効率化**（大量データから必要情報を即座に発見）
- **ユーザビリティ向上**（使いやすい検索UI設計）
- **データベース最適化**（効率的な検索クエリ設計）
- **ビジネス価値向上**（顧客の情報発見体験改善）

---

## 今日学ぶこと 🎯

**タスクとプロジェクトに基本的な検索機能を追加し、必要な情報を素早く見つけられるようにする**

データの海から必要な情報を瞬時に発見する、スマートな検索システムを構築！

---

### 📊 実装ステップ一覧

| パート | 内容 | ステップ数 | 所要時間 |
|--------|------|-----------|----------|
| **Part 1** | タスク検索機能 | 2ステップ | 20分 |
| **Part 2** | 検索フォーム作成 | 2ステップ | 15分 |
| **Part 3** | プロジェクト検索 | 2ステップ | 15分 |
| **Part 4** | 検索結果表示 | 1ステップ | 10分 |
| **合計** | - | **7ステップ** | **約60分** |

---

### 🔍 検索機能概要

| 検索対象 | 検索フィールド | 検索方式 | 機能説明 |
|---------|---------------|----------|----------|
| **タスク** | タイトル・説明 | 部分一致（大文字小文字区別なし） | contains/ilike使用 |
| **プロジェクト** | プロジェクト名・説明 | 部分一致（大文字小文字区別なし） | contains/ilike使用 |
| **検索結果** | 件数表示 | 動的カウント | ヒット件数の表示 |
| **検索クリア** | リセット機能 | URL遷移 | 検索状態のリセット |

---

### 🛠️ 検索実装技術

| 技術要素 | 実装方法 | 備考 |
|---------|----------|------|
| **SQL演算子** | LIKE/ILIKE | PostgreSQL対応 |
| **OR条件** | db.or_() | 複数フィールド検索 |
| **ワイルドカード** | %検索語% | 前後任意文字許可 |
| **パラメータ取得** | request.args.get() | GETパラメータ処理 |

</div>

---

## なぜこれを学ぶのか？ 🤔

タスクが増えてくると、**特定のタスクを見つけるのが大変**になってきます。

<div class="feature-box">

💡 **検索機能の重要性**

実際の業務では、数百、数千のタスクを扱うことも！
検索機能があることで、ユーザーの生産性が劇的に向上します。

**例え話**: 巨大な図書館で本を探すとき、司書さん（検索機能）がいると一瞬で目当ての本が見つかるのと同じですね！

</div>

---

## 実装内容 🛠️

### ステップ 1: タスク検索機能の追加

<div class="code-elegant">

まず、既存のタスク一覧に検索機能を追加しましょう：

```python
# app/routes/task.py の index関数を拡張
@task_bp.route('/')
@login_required
def index():
    page = request.args.get('page', 1, type=int)
    per_page = 10

    # 検索クエリの取得
    search_query = request.args.get('search', '').strip()

    # 基本クエリ
    query = Task.query

    # 検索条件の追加
    if search_query:
        query = query.filter(
            Task.title.contains(search_query) |
            Task.description.contains(search_query)
        )

    # ページネーション
    tasks = query.paginate(
        page=page,
        per_page=per_page,
        error_out=False
    )

    return render_template(
        'task/list.html',
        tasks=tasks,
        search_query=search_query
    )
```

</div>

---

<div class="tip-box">

💡 **検索のコツ**

- **contains()**: 部分一致検索（大文字小文字区別あり）
- **ilike()**: 大文字小文字を区別しない検索
- **|**: OR 条件（タイトルまたは説明に含まれる）

</div>
        # タイトルまたは説明に検索語が含まれるタスクを検索
        search_pattern = f'%{search_query}%'
        query = query.filter(
            db.or_(
                Task.title.ilike(search_pattern),
                Task.description.ilike(search_pattern)
            )
        )

    # 既存のフィルタリング（ステータス、優先度など）
    status_filter = request.args.get('status', '')
    if status_filter:
        query = query.filter(Task.status == TaskStatus(status_filter))

    # 並び順とページネーション
    tasks = query.order_by(Task.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )

    return render_template('task/index.html',
                         title='タスク一覧',
                         tasks=tasks,
                         search_query=search_query)

````

### ステップ 2: 検索フォームの追加

タスク一覧画面に検索ボックスを追加します：

```html
<!-- app/templates/task/index.html の検索フォーム -->
<div class="card mb-4">
  <div class="card-header">
    <h6 class="mb-0">🔍 タスク検索</h6>
  </div>
  <div class="card-body">
    <form method="GET" class="row g-3">
      <div class="col-md-8">
        <div class="input-group">
          <span class="input-group-text">
            <i class="fas fa-search"></i>
          </span>
          <input
            type="text"
            name="search"
            class="form-control"
            placeholder="タスクのタイトルや説明を検索..."
            value="{{ search_query }}"
          />
        </div>
      </div>

      <div class="col-md-4">
        <button type="submit" class="btn btn-primary">
          <i class="fas fa-search me-2"></i>検索
        </button>
        <a href="{{ url_for('task.index') }}" class="btn btn-outline-secondary ms-2">
          <i class="fas fa-times me-2"></i>クリア
        </a>
      </div>
    </form>
  </div>
</div>

<!-- 検索結果の表示 -->
{% if search_query %}
<div class="alert alert-info">
  「{{ search_query }}」の検索結果: {{ tasks.total }}件
</div>
{% endif %}
````

### ステップ 3: プロジェクト検索の追加

同様にプロジェクト一覧にも検索機能を追加します：

```python
# app/routes/project.py の index関数を拡張
@project_bp.route('/')
@login_required
def index():
    page = request.args.get('page', 1, type=int)
    per_page = 10

    # 検索クエリの取得
    search_query = request.args.get('search', '').strip()

    # 基本クエリ
    query = Project.query.filter_by(is_active=True)

    # 検索条件の追加
    if search_query:
        search_pattern = f'%{search_query}%'
        query = query.filter(
            db.or_(
                Project.name.ilike(search_pattern),
                Project.description.ilike(search_pattern)
            )
        )

    projects = query.order_by(Project.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )

    return render_template('project/index.html',
                         title='プロジェクト一覧',
                         projects=projects,
                         search_query=search_query)
```

### ステップ 4: 検索フォームの作成

```python
# app/forms/search.py（新規作成）
from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField, SelectField
from wtforms.validators import Optional, Length

class SearchForm(FlaskForm):
    """検索フォーム"""
    search = StringField('検索キーワード',
                        validators=[Optional(), Length(max=100)],
                        render_kw={'placeholder': 'キーワードを入力...'})

    category = SelectField('カテゴリー',
                          choices=[
                              ('', '全て'),
                              ('task', 'タスク'),
                              ('project', 'プロジェクト')
                          ],
                          validators=[Optional()])

    submit = SubmitField('検索')
```

---

## ポイント解説

**基本検索機能の重要な概念**

1. **LIKE 演算子**: `ilike()` を使った大文字小文字を区別しない部分一致検索
2. **OR 条件**: `db.or_()` を使って複数のフィールドから検索
3. **ワイルドカード**: `%検索語%` で前後に任意の文字を許可
4. **ユーザビリティ**: 検索結果の件数表示とクリア機能

検索機能は図書館で本を探すようなものです。**適切なキーワードがあれば、たくさんの本の中から目的の1冊がすぐに見つかります**。

---

## 今日の成果確認

このステップで学んだ機能の動作確認：

| 確認項目 | 検索例 | 期待する動作 |
|---------|-------|-------------|
| **タスク検索** | 「会議」で検索 | タイトルや説明に「会議」が含まれるタスクが表示 |
| **プロジェクト検索** | 「開発」で検索 | プロジェクト名や説明に「開発」が含まれるものが表示 |
| **検索結果件数** | 任意の検索語 | 「○件の検索結果」が表示される |
| **検索クリア** | クリアボタン | 検索状態がリセットされ全件表示に戻る |

---

## まとめ

- **基本検索**: LIKE 演算子による部分一致検索を実装
- **複数フィールド検索**: タイトルと説明の両方から検索可能
- **ユーザビリティ**: 検索結果表示とクリア機能で UX 向上
- **拡張性**: 将来的により高度な検索機能を追加する基盤が完成

明日はコメント機能で、タスクにコミュニケーション機能を追加します！

---

### 🧠 理解度チェック（5分）

以下の質問に答えて、今日の学習内容を確認しましょう：

| 質問 | 回答欄 | 解答例 |
|------|--------|--------|
| 部分一致検索に使うSQL演算子は？ | _____________ | LIKE |
| ワイルドカードで任意の文字列を表す記号は？ | _____________ | % |
| 複数の検索条件を組み合わせるSQL演算子は？ | _____________ | OR |
| 検索結果をフィルタリングするSQLAlchemyメソッドは？ | _____________ | filter() |
| 検索パフォーマンスを向上させる仕組みは？ | _____________ | インデックス |

### ✅ セルフチェックリスト

今日の学習で以下ができるようになったかチェック：
- [ ] LIKE演算子を使った部分一致検索ができる
- [ ] 複数フィールドにまたがる検索ができる
- [ ] 検索フォームを実装できる
- [ ] 検索結果の表示・フィルタリングができる
- [ ] 検索履歴の管理ができる
- [ ] 検索パフォーマンスの重要性が理解できた
- [ ] 全文検索の基本原理が分かった
- [ ] ユーザビリティを考慮した検索UI設計ができる
- [ ] 大量データでの検索最適化を意識できる
- [ ] 明日のコメント機能が楽しみになった

**実務レベル到達度**: 今日の内容で、実用的な検索機能付きWebアプリが作れるレベルに到達しました！
