---
marp: true
theme: default
class:
  - lead
  - invert

style: |
  .list-hero {
    background: linear-gradient(135deg, #f59e0b 0%, #d97706 100%);
    color: white;
    padding: 30px;
    border-radius: 15px;
    margin: 20px 0;
    text-align: center;
    box-shadow: 0 8px 32px rgba(245, 158, 11, 0.3);
  }
  .feature-card {
    background: linear-gradient(135deg, #1e293b 0%, #334155 100%);
    border: 2px solid #f59e0b;
    border-radius: 12px;
    padding: 20px;
    margin: 15px 0;
    box-shadow: 0 4px 16px rgba(0, 0, 0, 0.2);
  }
  .columns {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 1rem;
  }
  .code-block {
    background: #0f172a;
    border: 1px solid #334155;
    border-radius: 8px;
    padding: 20px;
    margin: 15px 0;
    font-family: 'JetBrains Mono', monospace;
  }
  .ui-demo {
    background: linear-gradient(135deg, #8b5cf6 0%, #a855f7 100%);
    color: white;
    padding: 20px;
    border-radius: 10px;
    margin: 15px 0;
  }
---

# Day 4: 📋 タスク一覧・詳細表示

<div class="list-hero">
  <h2>📊 データの可視化</h2>
  <p>作成したタスクを美しく表示しよう</p>
</div>

---

### 🎯 今日の学習目標

この1日の学習を完了すると、以下のスキルが身につきます：

| 学習目標 | 実務での活用場面 | 習得レベル |
|---------|---------------|----------|
| **クエリビルダー活用** | 効率的なデータ検索・フィルタリング | ✅ 条件付きデータ取得ができる |
| **テンプレートループ処理** | 動的なリスト表示機能 | ✅ データを美しく一覧表示できる |
| **ページネーション実装** | 大量データの効率表示 | ✅ パフォーマンスの良いページング |
| **フィルタリング機能** | ユーザビリティの高い検索UI | ✅ 多条件での絞り込み機能 |
| **ソート機能** | データの並び替え表示 | ✅ ユーザーのニーズに応じた表示 |
| **詳細ページ設計** | 情報を分かりやすく表示 | ✅ 直感的な詳細ビューが作れる |

### 💼 実務での価値

**なぜ一覧・詳細表示を学ぶのか？**
- **管理画面**の基礎となる重要なUI パターン
- **大量データ処理**のパフォーマンス最適化手法
- **ユーザビリティ設計**の実践スキル
- **検索・フィルタリング**は現代Webアプリの必須機能

---

## 今日のゴール 🎯

**タスク一覧と詳細表示機能を完成させ、作成したタスクを美しく表示・管理できるシステムを作る**

<div class="highlight">
実用的なタスク管理の核となる「見る・探す・詳細確認」機能の実装
</div>

---

## なぜこれを学ぶのか？ 🤔

昨日タスクを作成できるようになりましたが、作ったタスクを**見やすく表示**し、**簡単に見つけられる**ようにしなければ実用的ではありません。

<div class="columns">

**例え話：図書館システム**

- 本（タスク）を追加できても
- きれいに整理された本棚（一覧）
- 詳細な目録（詳細表示）
  がなければ使い物になりません

**今日実現すること**

- 📚 美しいタスク一覧表示
- 🔍 詳細情報の確認
- 🎨 直感的な UI/UX
- ⚡ 素早いアクセス

</div>

---

## 実装内容 🛠️

### 📊 Day 4 実装ステップ一覧

| カテゴリ | 内容 | 所要時間 |
|---------|------|----------|
| **ページネーション** | 大量タスクの分割表示 | 30分 |
| **フィルタリング** | ステータス・優先度での絞り込み | 45分 |
| **ソート機能** | 並び替え機能の実装 | 30分 |
| **詳細表示改善** | 見やすい詳細画面 | 25分 |
| **UI/UX改善** | ユーザビリティ向上 | 40分 |
| **合計** | - | **約170分** |

<div class="concept-box">
<strong>🎓 今日の学習の進め方</strong><br>
大きな機能を一気に作るのではなく、「小さな改善を積み重ねる」方式で進めます。これは実際の開発現場でも使われる「インクリメンタル開発」の手法です！
</div>

### 📋 ページネーション・フィルタリング パラメータ一覧

| パラメータ | タイプ | デフォルト値 | 用途 | 例 |
|-----------|--------|------------|------|-----|
| `page` | int | 1 | 現在のページ番号 | `?page=2` |
| `per_page` | int | 9 | 1ページの表示件数 | システム固定 |
| `status` | string | all | ステータスフィルタ | `?status=todo` |
| `priority` | string | all | 優先度フィルタ | `?priority=high` |
| `sort` | string | created_desc | 並び順 | `?sort=priority_desc` |

### ステップ 1: まずはページネーション機能を追加しよう 📄

<div class="real-world">
<strong>💼 なぜページネーションが必要？</strong><br>
タスクが100個、1000個と増えた時、全部を一度に表示すると画面が重くなってしまいます。Gmailでも、Twitterでも、必ずページ分けされてますよね？これがページネーションです。
</div>

まずは既存の`index`関数にページネーション機能だけを追加してみましょう：

<div class="code-block">

```python
# app/routes/task.py の index関数を以下のように修正
@task_bp.route('/')
@login_required
def index():
    """タスク一覧表示（ページネーション対応）"""

    # 1. ページ番号を取得（デフォルトは1ページ目）
    page = request.args.get('page', 1, type=int)
    per_page = 9  # 1ページあたり9件表示（3×3のグリッド）

    # 2. ユーザーのタスクをページネーション付きで取得
    tasks = Task.query.filter_by(created_by=current_user.id)\
                     .order_by(Task.created_at.desc())\
                     .paginate(page=page, per_page=per_page, error_out=False)

    return render_template('task/index.html',
                         title='タスク一覧',
                         tasks=tasks)
```

</div>

<div class="concept-box">
<strong>💡 コードの解説</strong><br>
<code>paginate()</code>は「魔法のメソッド」です！これ一つで「指定したページの分だけデータを取得」「総ページ数の計算」「前後ページの判定」を全部やってくれます。
</div>

---

### ステップ 2: 統計情報を追加して達成感をアップ 📊

次に、「どれだけ頑張ったか」が見える統計情報を追加しましょう：

<div class="code-block">

```python
# さっきの index関数に統計情報を追加
@task_bp.route('/')
@login_required
def index():
    """タスク一覧表示（統計情報付き）"""

    page = request.args.get('page', 1, type=int)
    per_page = 9

    # タスクの取得（前と同じ）
    tasks = Task.query.filter_by(created_by=current_user.id)\
                     .order_by(Task.created_at.desc())\
                     .paginate(page=page, per_page=per_page, error_out=False)

    # ✨ 新機能：統計情報の計算
    total_tasks = Task.query.filter_by(created_by=current_user.id).count()
    completed_tasks = Task.query.filter_by(
        created_by=current_user.id,
        status=TaskStatus.COMPLETED
    ).count()

    # 完了率を計算（0除算を避ける）
    completion_rate = round((completed_tasks / total_tasks * 100) if total_tasks > 0 else 0, 1)

    # 統計情報をまとめる
    stats = {
        'total': total_tasks,
        'completed': completed_tasks,
        'remaining': total_tasks - completed_tasks,
        'completion_rate': completion_rate
    }

    return render_template('task/index.html',
                         title='タスク一覧',
                         tasks=tasks,
                         stats=stats)  # ← 統計情報を追加
```

</div>

<div class="real-world">
<strong>🌟 実務での活用例</strong><br>
「今月は80%完了した！」という達成感は、ユーザーの継続利用につながります。GitHubのコントリビューション、LINEの歩数計など、成功するアプリには必ず「進捗の可視化」があります。
</div>

---

### ステップ 3: フィルタリング機能で必要なタスクを素早く検索 🔍

最後に、「完了済みだけ見たい」「高優先度だけ見たい」というニーズに応えるフィルタリング機能を追加：

<div class="code-block">

```python
# 最終版の index関数
@task_bp.route('/')
@login_required
def index():
    """タスク一覧表示（フィルタリング対応）"""

    page = request.args.get('page', 1, type=int)
    per_page = 9

    # ✨ 新機能：フィルタリング
    status_filter = request.args.get('status', '')
    priority_filter = request.args.get('priority', '')

    # 基本クエリから開始
    query = Task.query.filter_by(created_by=current_user.id)

    # 条件によってクエリを追加していく
    if status_filter:
        query = query.filter(Task.status == TaskStatus(status_filter))

    if priority_filter:
        query = query.filter(Task.priority == TaskPriority(priority_filter))

    # 並び順：未完了→完了、高優先度→低優先度、新しい→古い
    query = query.order_by(
        Task.status.asc(),      # 未完了を先頭に
        Task.priority.desc(),   # 高優先度を先頭に
        Task.created_at.desc()  # 新しいものを先頭に
    )

    # ページネーション実行
    tasks = query.paginate(page=page, per_page=per_page, error_out=False)

    # 統計情報（前と同じ）
    total_tasks = Task.query.filter_by(created_by=current_user.id).count()
    completed_tasks = Task.query.filter_by(
        created_by=current_user.id,
        status=TaskStatus.COMPLETED
    ).count()

    stats = {
        'total': total_tasks,
        'completed': completed_tasks,
        'remaining': total_tasks - completed_tasks,
        'completion_rate': round((completed_tasks / total_tasks * 100) if total_tasks > 0 else 0, 1)
    }

    return render_template('task/index.html',
                         title='タスク一覧',
                         tasks=tasks,
                         stats=stats,
                         current_status=status_filter,      # ← フィルタ状態を画面に渡す
                         current_priority=priority_filter)  # ← フィルタ状態を画面に渡す
```

</div>

<div class="concept-box">
<strong>🎓 学習のポイント</strong><br>
このように「段階的に機能を追加していく」のが、実際の開発スタイルです。いきなり完璧を目指さず、「動くものを作って→改善する」を繰り返します。
</div>

---

### ステップ 4: 画面側の基本構造を作ろう 🎨

ここまででバックエンド（Python 側）の機能は完成しました。次は画面側を作っていきます。

まずは基本的なヘッダー部分から：

<div class="code-block">

```html
<!-- app/templates/task/index.html の基本構造 -->
{% extends "base.html" %} {% block content %}
<div class="container-fluid">
  <!-- ✨ ステップ4-1: ページのヘッダー -->
  <div class="d-flex justify-content-between align-items-center mb-4">
    <div>
      <h1 class="mb-1">📋 タスク一覧</h1>
      <p class="text-muted mb-0">
        あなたの進捗状況：{{ stats.total }}個のタスク
      </p>
    </div>
    <a href="{{ url_for('task.create') }}" class="btn btn-primary btn-lg">
      <i class="fas fa-plus"></i> 新しいタスク
    </a>
  </div>

  <!-- 他の部分は次のステップで追加 -->
</div>
{% endblock %}
```

</div>

<div class="concept-box">
<strong>💡 なぜヘッダーから作るの？</strong><br>
Webページは「上から下に」見るものなので、最初に目に入るヘッダー部分から作ると、全体の印象が決まります。また、動作確認もしやすくなります。
</div>

---

### ステップ 5: 統計情報のカードを追加 📊

次に、さっき計算した統計情報を美しく表示するカードを追加：

<div class="code-block">

```html
<!-- さっきのHTMLの「他の部分は次のステップで追加」の部分に以下を追加 -->

<!-- ✨ ステップ5: 統計情報カード -->
<div class="row mb-4">
  <div class="col-md-3">
    <div class="card bg-primary text-white">
      <div class="card-body text-center">
        <h3 class="mb-1">{{ stats.total }}</h3>
        <small>総タスク数</small>
      </div>
    </div>
  </div>
  <div class="col-md-3">
    <div class="card bg-success text-white">
      <div class="card-body text-center">
        <h3 class="mb-1">{{ stats.completed }}</h3>
        <small>完了済み</small>
      </div>
    </div>
  </div>
  <div class="col-md-3">
    <div class="card bg-warning text-dark">
      <div class="card-body text-center">
        <h3 class="mb-1">{{ stats.remaining }}</h3>
        <small>未完了</small>
      </div>
    </div>
  </div>
  <div class="col-md-3">
    <div class="card bg-info text-white">
      <div class="card-body text-center">
        <h3 class="mb-1">{{ stats.completion_rate }}%</h3>
        <small>完了率</small>
      </div>
    </div>
  </div>
</div>
```

</div>

<div class="real-world">
<strong>🌟 色の意味を考えよう</strong><br>
青（primary）→ 情報、緑（success）→ 成功・完了、黄（warning）→ 注意・未完了、水色（info）→ 統計情報。色には「意味」があるので、適当に選ばず、ユーザーが直感的に理解できる色を選びましょう。
</div>

---

### ステップ 6: フィルター機能の画面を作ろう 🔍

続いて、フィルタリング機能の画面部分：

<div class="code-block">

```html
<!-- さらに追加 -->

    <!-- ✨ ステップ6: フィルターセクション -->
    <div class="card mb-4">
        <div class="card-header">
            <h6 class="mb-0">🔍 フィルター機能</h6>
        </div>
        <div class="card-body">
            <form method="GET" class="row g-3">
                <div class="col-md-4">
                    <label for="status" class="form-label">ステータス</label>
                    <select name="status" id="status" class="form-select">
                        <option value="">すべて</option>
                        <option value="TODO" {% if current_status == 'TODO' %}selected{% endif %}>
                            📝 未着手
                        </option>
                        <option value="IN_PROGRESS" {% if current_status == 'IN_PROGRESS' %}selected{% endif %}>
                            🔄 進行中
                        </option>
                        <option value="COMPLETED" {% if current_status == 'COMPLETED' %}selected{% endif %}>
                            ✅ 完了
                        </option>
                    </select>
                </div>
                <div class="col-md-4">
                    <label for="priority" class="form-label">優先度</label>
                    <select name="priority" id="priority" class="form-select">
                        <option value="">すべて</option>
                        <option value="HIGH" {% if current_priority == 'HIGH' %}selected{% endif %}>
                            🔥 高
                        </option>
                        <option value="MEDIUM" {% if current_priority == 'MEDIUM' %}selected{% endif %}>
                            ⚡ 中
                        </option>
                        <option value="LOW" {% if current_priority == 'LOW' %}selected{% endif %}>
                            📋 低
                        </option>
                    </select>
                </div>
                <div class="col-md-4">
                    <label class="form-label">&nbsp;</label>
                    <div>
                        <button type="submit" class="btn btn-outline-primary">
                            <i class="fas fa-filter"></i> フィルター適用
                        </button>
                        <a href="{{ url_for('task.index') }}" class="btn btn-outline-secondary">
                            <i class="fas fa-times"></i> クリア
                        </a>
                    </div>
                </div>
            </form>
        </div>
    </div>
```

</div>

<div class="concept-box">
<strong>🎓 フォームの仕組み</strong><br>
<code>method="GET"</code>により、フォームの内容がURLの末尾に付きます（例：<code>?status=TODO&priority=HIGH</code>）。これをPython側で<code>request.args.get()</code>で受け取って処理しています。
</div>

---

### ここまでの動作確認をしよう！ ✅

<div class="success">

まずはここまでの部分を保存して、動作確認してみましょう：

1. **サーバー起動**

   ```bash
   task run
   ```

2. **ブラウザでアクセス**

   - `http://localhost:5000/tasks/` にアクセス
   - 統計情報カードが表示されているか確認
   - フィルターが動作するか確認

3. **動作テスト**
   - いくつかタスクを作成
   - フィルターで絞り込みテスト
   - 統計情報が正しく表示されるかチェック

</div>

---

### ステップ 7: タスクカードの基本形を作ろう 🎴

いよいよタスクを表示するカード部分を作ります。まずは 1 つのタスクを表示する基本形から：

<div class="code-block">

```html
<!-- タスク表示部分（シンプル版） -->

<!-- ✨ ステップ7: タスクカード（基本版） -->
{% if tasks.items %}
<div class="row">
  {% for task in tasks.items %}
  <div class="col-md-6 col-lg-4 mb-4">
    <div class="card h-100 shadow-sm">
      <!-- カードヘッダー：優先度とステータス -->
      <div class="card-header bg-light d-flex justify-content-between">
        <span
          class="badge
                        {% if task.priority.value == 'HIGH' %}bg-danger{% elif task.priority.value == 'MEDIUM' %}bg-warning{% else %}bg-secondary{% endif %}"
        >
          {{ task.priority.label }}
        </span>
        <span
          class="badge
                        {% if task.status.value == 'COMPLETED' %}bg-success{% elif task.status.value == 'IN_PROGRESS' %}bg-info{% else %}bg-light text-dark{% endif %}"
        >
          {{ task.status.label }}
        </span>
      </div>

      <!-- カードボディ：タスクの内容 -->
      <div class="card-body">
        <h5 class="card-title">{{ task.title }}</h5>
        {% if task.description %}
        <p class="card-text text-muted">
          {{ task.description[:50] }}{% if task.description|length > 50 %}...{%
          endif %}
        </p>
        {% endif %}
        <small class="text-muted">
          作成日: {{ task.created_at.strftime('%m/%d') }}
        </small>
      </div>

      <!-- カードフッター：アクションボタン -->
      <div class="card-footer bg-transparent">
        <a
          href="{{ url_for('task.detail', task_id=task.id) }}"
          class="btn btn-outline-info btn-sm"
          >詳細</a
        >
        <a
          href="{{ url_for('task.edit', task_id=task.id) }}"
          class="btn btn-outline-primary btn-sm"
          >編集</a
        >
      </div>
    </div>
  </div>
  {% endfor %}
</div>
{% else %}
<!-- タスクが無い場合の表示 -->
<div class="text-center py-5">
  <div class="display-1 mb-3">📝</div>
  <h3 class="text-muted">まだタスクがありません</h3>
  <p class="text-muted">最初のタスクを作成してみましょう！</p>
  <a href="{{ url_for('task.create') }}" class="btn btn-primary btn-lg">
    <i class="fas fa-plus"></i> タスクを作成
  </a>
</div>
{% endif %}
```

</div>

<div class="concept-box">
<strong>🎓 Jinjaテンプレートの基本</strong><br>
<code>{% for task in tasks.items %}</code>でループ、<code>{{ task.title }}</code>で値の表示、<code>{% if task.description %}</code>で条件分岐。これがJinjaテンプレートの基本文法です！
</div>

---

### ステップ 8: ページネーションを追加 📄

最後に、ページ送り機能を追加します：

<div class="code-block">

```html
<!-- さっきのHTMLの最後に追加 -->

<!-- ✨ ステップ8: ページネーション -->
{% if tasks.pages > 1 %}
<nav aria-label="ページネーション" class="mt-4">
  <ul class="pagination justify-content-center">
    <!-- 前へボタン -->
    {% if tasks.has_prev %}
    <li class="page-item">
      <a
        class="page-link"
        href="{{ url_for('task.index',
                    page=tasks.prev_num,
                    status=current_status,
                    priority=current_priority) }}"
      >
        ← 前へ
      </a>
    </li>
    {% endif %}

    <!-- ページ番号 -->
    {% for page_num in tasks.iter_pages() %} {% if page_num %} {% if page_num !=
    tasks.page %}
    <li class="page-item">
      <a
        class="page-link"
        href="{{ url_for('task.index',
                            page=page_num,
                            status=current_status,
                            priority=current_priority) }}"
      >
        {{ page_num }}
      </a>
    </li>
    {% else %}
    <li class="page-item active">
      <span class="page-link">{{ page_num }}</span>
    </li>
    {% endif %} {% else %}
    <li class="page-item disabled">
      <span class="page-link">…</span>
    </li>
    {% endif %} {% endfor %}

    <!-- 次へボタン -->
    {% if tasks.has_next %}
    <li class="page-item">
      <a
        class="page-link"
        href="{{ url_for('task.index',
                    page=tasks.next_num,
                    status=current_status,
                    priority=current_priority) }}"
      >
        次へ →
      </a>
    </li>
    {% endif %}
  </ul>
</nav>
{% endif %}
```

</div>

---

### 4. タスク詳細表示の拡張

<div class="feature-card">

**詳細表示で追加する情報**

- ✅ 作成・更新・完了日時の詳細表示
- 📊 タスクの進捗状況
- 🏷️ カテゴリ分けの準備
- 🔗 関連タスクへのナビゲーション

</div>

### 🎨 CSSクラスとBootstrapコンポーネント

| クラス名 | 用途 | 効果 |
|---------|------|------|
| `task-card` | タスクカード | ホバー時に浮き上がる |
| `completed-task` | 完了タスク | 透明度を下げて打ち消し線 |
| `badge-priority-high` | 高優先度バッジ | 赤色表示 |
| `badge-priority-medium` | 中優先度バッジ | 黄色表示 |
| `badge-priority-low` | 低優先度バッジ | 緑色表示 |
| `filter-buttons` | フィルタボタン群 | 横並びレイアウト |
| `pagination` | ページネーション | 中央寄せで表示 |

---

### 5. おしゃれな CSS 追加

<div class="code-block">

```css
/* app/static/css/style.css */
.task-card {
  transition: all 0.3s ease;
  border-radius: 12px;
}

.task-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 8px 25px rgba(0, 0, 0, 0.1) !important;
}

.completed-task {
  opacity: 0.8;
}

.completed-task .card-title {
  position: relative;
}

.completed-task .card-title::before {
  content: "";
  position: absolute;
  top: 50%;
  left: 0;
  right: 0;
  height: 2px;
  background: #28a745;
  border-radius: 2px;
}

.badge {
  font-size: 0.75rem;
  padding: 0.375rem 0.75rem;
}

.progress-ring {
  width: 60px;
  height: 60px;
}

.progress-ring-circle {
  transition: stroke-dasharray 0.35s;
  transform: rotate(-90deg);
  transform-origin: 50% 50%;
}
```

</div>

---

## ポイント解説 💡

<div class="columns">

### 1. **ページネーション**

大量のタスクでも快適に表示できるように、1 ページあたりの表示件数を制限し、ページ送り機能を実装

### 2. **フィルタリング機能**

ステータスや優先度で絞り込むことで、必要なタスクをすぐに見つけられる

</div>

<div class="columns">

### 3. **統計情報表示**

一目で進捗状況が分かる統計カードで、モチベーション向上をサポート

### 4. **レスポンシブデザイン**

スマートフォンでも美しく表示される、モダンなカードレイアウト

</div>

---

## 今日の成果 🎉

<div class="success">

以下の手順で動作確認をしてください：

1. **サーバー起動**

   ```bash
   python run.py
   ```

2. **ブラウザでアクセス**

   - タスク一覧: `http://localhost:5000/tasks/`
   - 複数のタスクを作成して表示を確認

3. **機能テスト**
   - フィルタリング機能の動作確認
   - ページネーションの動作確認
   - 統計情報の表示確認

</div>

---

## まとめ ✨

<div class="highlight">

**今日実装した機能**

- 📊 統計情報付きダッシュボード
- 🔍 ステータス・優先度フィルター
- 📄 ページネーション機能
- 🎨 美しいカードデザイン
- 📱 レスポンシブ対応

</div>

**明日はタスクの編集・削除機能を実装し、完全な CRUD 操作を完成させます！**

---

### 🧠 理解度チェック（5分）

以下の質問に答えて、今日の学習内容を確認しましょう：

| 質問 | 回答欄 | 解答例 |
|------|--------|--------|
| 大量データを効率的に表示する仕組みは？ | _____________ | ページネーション |
| SQLAlchemyで条件付き検索を行うメソッドは？ | _____________ | filter_by() |
| テンプレートでリストをループ処理する構文は？ | _____________ | {% for item in items %} |
| データを並び替える機能の名前は？ | _____________ | ソート |
| 条件に応じてデータを絞り込む機能は？ | _____________ | フィルタリング |

### ✅ セルフチェックリスト

今日の学習で以下ができるようになったかチェック：
- [ ] 統計情報付きダッシュボードを作成できる
- [ ] ページネーション機能を実装できる
- [ ] フィルタリング機能を実装できる
- [ ] ソート機能を実装できる
- [ ] 詳細ページを作成できる
- [ ] テンプレートでのループ処理が理解できた
- [ ] SQLAlchemyのクエリビルダーが使える
- [ ] カードデザインでの一覧表示ができる
- [ ] レスポンシブ対応の重要性が理解できた
- [ ] 明日のCRUD完成が楽しみになった

**実務レベル到達度**: 今日の内容で、実用的な管理画面が作れるレベルに到達しました！

<div class="info">
お疲れさまでした！ワクワクするようなタスク一覧が完成しましたね 🚀
</div>
