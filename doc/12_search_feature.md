# Day 12: 🔍 検索・絞り込み機能

---

marp: true
theme: default
class:

- lead
- invert

style: |
.concept-box {
background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
color: white;
padding: 20px;
border-radius: 10px;
margin: 20px 0;
}
.example-box {
background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
color: white;
padding: 15px;
border-radius: 8px;
margin: 15px 0;
}
.checkpoint {
background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
color: white;
padding: 15px;
border-radius: 8px;
margin: 15px 0;
}

---

## 今日のゴール

**タスクとプロジェクトを検索して、必要な情報を素早く見つけられるようにする**

---

## なぜこれを学ぶのか？

<div class="concept-box">

**� 情報検索の重要性**

タスクが増えてくると**情報の発見**が最重要課題に！

- 過去のタスクから必要な情報を探す
- キーワードで関連タスクを一括表示
- プロジェクト横断での検索
- 効率的な情報管理の基礎

</div>

---

## 学習の進め方 📚

<div class="concept-box">
<strong>🎓 今日学ぶスキル</strong><br>
検索機能の実装を通じて、「SQL LIKE句」「部分一致検索」「複数条件検索」といったデータベース操作の核心を学びます。これは、あらゆるWebアプリケーションで使われる基本技術です！
</div>

### 今日のロードマップ：

1. **基本検索**：タイトルでの単純検索
2. **全文検索**：タイトル・説明文・コメントを横断検索
3. **複合検索**：検索 + フィルター の組み合わせ
4. **検索履歴**：よく使う検索を保存
5. **UI 改善**：使いやすい検索ボックス

---

## ステップ 1: まずは基本の検索ボックスを作ろう 🔍

最初は、タスクのタイトルを検索する簡単な機能から始めます：

<div class="step-box">
<strong>💡 なぜシンプルから？</strong><br>
いきなり複雑な機能を作ると、どこでエラーが起きているか分からなくなります。まず「動くもの」を作って、段階的に機能を追加するのがプログラミングの鉄則です！
</div>

<div class="code-block">

```python
# app/routes/task.py の index関数を拡張
@task_bp.route('/')
@login_required
def index():
    """タスク一覧表示（検索機能付き）"""

    page = request.args.get('page', 1, type=int)
    per_page = 9

    # フィルタリング機能（既存）
    status_filter = request.args.get('status', '')
    priority_filter = request.args.get('priority', '')

    # ✨ 新機能：検索機能
    search_query = request.args.get('search', '').strip()

    # 基本クエリから開始
    query = Task.query.filter_by(created_by=current_user.id)

    # 検索条件を追加
    if search_query:
        # タイトルに検索語が含まれるタスクを検索
        # ilike は大文字小文字を区別しない LIKE検索
        search_pattern = f'%{search_query}%'
        query = query.filter(Task.title.ilike(search_pattern))

    # 既存のフィルタリング
    if status_filter:
        query = query.filter(Task.status == TaskStatus(status_filter))

    if priority_filter:
        query = query.filter(Task.priority == TaskPriority(priority_filter))

    # 並び順とページネーション
    query = query.order_by(
        Task.status.asc(),
        Task.priority.desc(),
        Task.created_at.desc()
    )

    tasks = query.paginate(page=page, per_page=per_page, error_out=False)

    # 統計情報（検索結果に応じて変動）
    total_tasks = query.count()  # 検索結果の総数
    all_tasks = Task.query.filter_by(created_by=current_user.id).count()  # 全タスク数

    # （省略：completed_tasks の計算など）

    return render_template('task/index.html',
                         title='タスク一覧',
                         tasks=tasks,
                         stats=stats,
                         current_status=status_filter,
                         current_priority=priority_filter,
                         search_query=search_query)  # ← 検索クエリを追加
```

</div>

<div class="concept-box">
<strong>🎓 LIKE句とワイルドカード</strong><br>
<code>%{search_query}%</code>の<code>%</code>は「何文字でもOK」という意味です。つまり「会議」で検索すると「定期会議」「会議資料作成」「会議室予約」すべてにマッチします。これがWebサービスでよく使われる「部分一致検索」です！
</div>

---

## ステップ 2: 画面に検索ボックスを追加しよう 🎨

<div class="code-block">

```html
<!-- app/templates/task/index.html のフィルターセクションを拡張 -->

<!-- 既存のフィルターカードの前に検索ボックスを追加 -->
<div class="card mb-4">
  <div class="card-header">
    <h6 class="mb-0">🔍 タスク検索</h6>
  </div>
  <div class="card-body">
    <form method="GET" class="row g-3">
      <!-- ✨ 検索ボックス -->
      <div class="col-md-6">
        <label for="search" class="form-label">キーワード検索</label>
        <div class="input-group">
          <span class="input-group-text">
            <i class="fas fa-search"></i>
          </span>
          <input
            type="text"
            name="search"
            id="search"
            class="form-control"
            placeholder="タスクのタイトルを検索..."
            value="{{ search_query }}"
            autocomplete="off"
          />
          {% if search_query %}
          <a
            href="{{ url_for('task.index') }}"
            class="btn btn-outline-secondary"
          >
            <i class="fas fa-times"></i>
          </a>
          {% endif %}
        </div>
      </div>

      <!-- 既存のフィルター -->
      <div class="col-md-3">
        <label for="status" class="form-label">ステータス</label>
        <select name="status" id="status" class="form-select">
          <!-- 省略：既存のオプション -->
        </select>
      </div>

      <div class="col-md-3">
        <label for="priority" class="form-label">優先度</label>
        <select name="priority" id="priority" class="form-select">
          <!-- 省略：既存のオプション -->
        </select>
      </div>

      <!-- 検索・フィルター実行ボタン -->
      <div class="col-12">
        <div class="d-flex gap-2">
          <button type="submit" class="btn btn-primary">
            <i class="fas fa-search me-2"></i>検索・フィルター
          </button>
          <a
            href="{{ url_for('task.index') }}"
            class="btn btn-outline-secondary"
          >
            <i class="fas fa-refresh me-2"></i>リセット
          </a>
        </div>
      </div>

      <!-- 隠しフィールド：ページネーション維持用 -->
      <input type="hidden" name="page" value="1" />
    </form>
  </div>
</div>

<!-- 検索結果表示 -->
{% if search_query %}
<div class="alert alert-info d-flex justify-content-between align-items-center">
  <div>
    <strong>🔍 検索結果:</strong>
    「{{ search_query }}」で検索 → {{ tasks.total }}件見つかりました
  </div>
  <a href="{{ url_for('task.index') }}" class="btn btn-sm btn-outline-primary">
    検索をクリア
  </a>
</div>
{% endif %}
```

</div>

---

## ステップ 3: より賢い全文検索を実装しよう 🧠

タイトルだけでなく、説明文やコメントからも検索できるようにします：

<div class="step-box">
<strong>💡 全文検索の威力</strong><br>
「今日の会議で話したあの件」と思った時、タイトルに「会議」が入っていなくても、説明文やコメントに「会議」と書いてあれば見つかります。これが全文検索の便利さです！
</div>

<div class="code-block">

```python
# app/routes/task.py の検索部分を改良
from sqlalchemy import or_

@task_bp.route('/')
@login_required
def index():
    # （省略：前の部分は同じ）

    # ✨ 改良版：全文検索
    if search_query:
        search_pattern = f'%{search_query}%'

        # タスクのタイトル・説明文から検索
        task_search = or_(
            Task.title.ilike(search_pattern),
            Task.description.ilike(search_pattern)
        )

        # コメントからも検索（JOINを使用）
        from app.models.comment import Comment
        comment_search = query.join(Comment, Task.id == Comment.task_id, isouter=True)\
                             .filter(Comment.content.ilike(search_pattern))

        # タスク検索とコメント検索を組み合わせ
        query = query.filter(
            or_(
                task_search,
                Task.id.in_(comment_search.with_entities(Task.id).subquery())
            )
        ).distinct()  # 重複を除去

    # （省略：残りの部分は同じ）
```

</div>

<div class="concept-box">
<strong>🎓 SQL JOINの活用</strong><br>
<code>JOIN</code>は複数のテーブルを組み合わせる強力な機能です。ここでは「タスク」と「コメント」テーブルを結合して、コメント内容も含めた検索を実現しています。
</div>

---

## ステップ 4: 検索体験を向上させよう ✨

<div class="search-demo">
<strong>🎯 検索体験の改善ポイント</strong><br>
・リアルタイム検索（入力中に候補表示）<br>
・検索履歴機能<br>
・ハイライト表示<br>
・検索候補（サジェスト）
</div>

まずは、検索結果のハイライト表示から：

<div class="code-block">

```python
# app/core/search_helpers.py（新規作成）
import re

def highlight_search_term(text, search_term, max_length=100):
    """検索語をハイライトして、適切な長さに切り詰める

    Args:
        text: 検索対象のテキスト
        search_term: 検索語
        max_length: 表示する最大文字数

    Returns:
        ハイライト済みのHTML文字列
    """
    if not text or not search_term:
        return text[:max_length] + ('...' if len(text) > max_length else '')

    # 検索語を<mark>タグで囲む（大文字小文字無視）
    pattern = re.escape(search_term)
    highlighted = re.sub(
        f'({pattern})',
        r'<mark class="bg-warning">\1</mark>',
        text,
        flags=re.IGNORECASE
    )

    # 検索語周辺のテキストを抽出
    search_pos = text.lower().find(search_term.lower())
    if search_pos != -1:
        # 検索語の前後50文字ずつ表示
        start = max(0, search_pos - 50)
        end = min(len(text), search_pos + len(search_term) + 50)

        result = text[start:end]
        if start > 0:
            result = '...' + result
        if end < len(text):
            result = result + '...'

        # ハイライトを適用
        result = re.sub(
            f'({pattern})',
            r'<mark class="bg-warning">\1</mark>',
            result,
            flags=re.IGNORECASE
        )

        return result

    return highlighted[:max_length] + ('...' if len(highlighted) > max_length else '')

def get_search_suggestions(user_id, partial_query):
    """検索候補を取得"""
    if len(partial_query) < 2:
        return []

    # よく使われるタスクタイトルから候補を生成
    from app.models.task import Task
    suggestions = Task.query.filter_by(created_by=user_id)\
                           .filter(Task.title.ilike(f'%{partial_query}%'))\
                           .with_entities(Task.title)\
                           .distinct()\
                           .limit(5)\
                           .all()

    return [suggestion.title for suggestion in suggestions]
```

</div>

---

## ステップ 5: 検索結果の表示を改良しよう 🎨

<div class="code-block">

```html
<!-- app/templates/task/index.html のタスクカード表示部分を改良 -->

{% if tasks.items %}
<div class="row">
  {% for task in tasks.items %}
  <div class="col-md-6 col-lg-4 mb-4">
    <div class="card h-100 shadow-sm task-card">
      <!-- カードヘッダー（既存と同じ） -->

      <!-- カードボディ（検索ハイライト対応） -->
      <div class="card-body">
        <h5 class="card-title">
          {% if search_query %} {{ highlight_search_term(task.title,
          search_query) | safe }} {% else %} {{ task.title }} {% endif %}
        </h5>

        {% if task.description %}
        <p class="card-text text-muted small">
          {% if search_query %} {{ highlight_search_term(task.description,
          search_query, 100) | safe }} {% else %} {{ task.description[:80] }}{%
          if task.description|length > 80 %}...{% endif %} {% endif %}
        </p>
        {% endif %}

        <!-- 検索にヒットしたコメントを表示 -->
        {% if search_query %} {% for comment in task.comments %} {% if
        search_query.lower() in comment.content.lower() %}
        <div class="mt-2 p-2 bg-light rounded">
          <small class="text-muted d-block">
            <i class="fas fa-comment me-1"></i>
            {{ comment.user.name }}のコメント:
          </small>
          <small>
            {{ highlight_search_term(comment.content, search_query, 150) | safe
            }}
          </small>
        </div>
        {% endif %} {% endfor %} {% endif %}

        <!-- 作成日時など（既存と同じ） -->
      </div>

      <!-- カードフッター（既存と同じ） -->
    </div>
  </div>
  {% endfor %}
</div>
{% else %}
<!-- 検索結果が空の場合 -->
<div class="text-center py-5">
  <div class="display-1 mb-4">🔍</div>
  {% if search_query %}
  <h3 class="text-muted mb-3">
    「{{ search_query }}」に一致するタスクが見つかりません
  </h3>
  <p class="text-muted mb-4">
    • キーワードを変えて検索してみてください<br />
    • フィルター条件を確認してください<br />
    • 新しいタスクを作成することもできます
  </p>
  <div>
    <a
      href="{{ url_for('task.index') }}"
      class="btn btn-outline-secondary me-3"
    >
      <i class="fas fa-refresh"></i> 検索をクリア
    </a>
    <a href="{{ url_for('task.create') }}" class="btn btn-primary">
      <i class="fas fa-plus"></i> 新しいタスクを作成
    </a>
  </div>
  {% else %}
  <h3 class="text-muted mb-3">まだタスクがありません</h3>
  <p class="text-muted mb-4">最初のタスクを作成してみましょう！</p>
  <a href="{{ url_for('task.create') }}" class="btn btn-primary btn-lg">
    <i class="fas fa-plus"></i> タスクを作成
  </a>
  {% endif %}
</div>
{% endif %}
```

</div>

---

## ステップ 6: リアルタイム検索候補を追加 🚀

JavaScript を使って、入力中に検索候補を表示する機能を追加：

<div class="code-block">

```javascript
// app/static/js/search.js（新規作成）
document.addEventListener("DOMContentLoaded", function () {
  const searchInput = document.getElementById("search");
  const suggestionsContainer = document.createElement("div");
  suggestionsContainer.className = "search-suggestions";
  searchInput.parentNode.appendChild(suggestionsContainer);

  let debounceTimer;

  searchInput.addEventListener("input", function () {
    const query = this.value.trim();

    // デバウンス：入力停止から300ms後に実行
    clearTimeout(debounceTimer);
    debounceTimer = setTimeout(() => {
      if (query.length >= 2) {
        fetchSuggestions(query);
      } else {
        hideSuggestions();
      }
    }, 300);
  });

  function fetchSuggestions(query) {
    fetch(`/api/search/suggestions?q=${encodeURIComponent(query)}`)
      .then((response) => response.json())
      .then((suggestions) => {
        showSuggestions(suggestions);
      })
      .catch((error) => {
        console.error("検索候補の取得に失敗:", error);
      });
  }

  function showSuggestions(suggestions) {
    if (suggestions.length === 0) {
      hideSuggestions();
      return;
    }

    let html = '<ul class="list-unstyled mb-0">';
    suggestions.forEach((suggestion) => {
      html += `
                <li class="search-suggestion-item p-2 border-bottom cursor-pointer">
                    <i class="fas fa-search me-2 text-muted"></i>
                    ${suggestion}
                </li>
            `;
    });
    html += "</ul>";

    suggestionsContainer.innerHTML = html;
    suggestionsContainer.style.display = "block";

    // 候補クリック時の処理
    suggestionsContainer
      .querySelectorAll(".search-suggestion-item")
      .forEach((item) => {
        item.addEventListener("click", function () {
          searchInput.value = this.textContent.trim();
          hideSuggestions();
          // 検索実行
          searchInput.form.submit();
        });
      });
  }

  function hideSuggestions() {
    suggestionsContainer.style.display = "none";
  }

  // 外側クリックで候補を隠す
  document.addEventListener("click", function (e) {
    if (
      !searchInput.contains(e.target) &&
      !suggestionsContainer.contains(e.target)
    ) {
      hideSuggestions();
    }
  });
});
```

</div>

---

## 動作確認をしてみよう！ ✅

<div class="success">

検索機能をテストしてみましょう：

1. **基本検索テスト**

   - いくつかタスクを作成
   - タイトルの一部で検索してみる
   - 大文字小文字を変えて検索してみる

2. **全文検索テスト**

   - 説明文に特定のキーワードを含むタスクを作成
   - そのキーワードで検索してみる
   - コメントにキーワードを含めて検索してみる

3. **検索+フィルターテスト**
   - 検索語を入力した状態でステータスフィルターを適用
   - 複数条件での絞り込みが正常に動作するか確認

</div>

---

## 今日学んだポイント 💡

<div class="columns">

### 1. **SQL 検索テクニック**

LIKE 句、ILIKE 句、ワイルドカード（%）を使った柔軟な検索

### 2. **JOIN とサブクエリ**

複数テーブルにまたがる検索のための SQL 技術

</div>

<div class="columns">

### 3. **UX の向上**

検索結果のハイライト、候補表示で使いやすさを向上

### 4. **パフォーマンス考慮**

デバウンス、適切なインデックス設計の重要性

</div>

---

## まとめ ✨

<div class="highlight">

**今日実装した機能**

- 🔍 タイトル・説明文・コメントの全文検索
- 🎯 検索結果のハイライト表示
- 🚀 リアルタイム検索候補
- 🔧 検索とフィルターの組み合わせ
- 📊 検索結果の統計情報

</div>

**明日はモバイル対応を強化して、スマートフォンでも快適に使えるレスポンシブデザインを完成させます！**

<div class="info">
お疲れさまでした！検索機能で情報の発見がぐっと楽になりましたね 🚀
</div>
