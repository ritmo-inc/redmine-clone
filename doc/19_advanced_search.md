````markdown
# Day 19: 🔍 「探しやすく！」検索機能強化

---

## 今日のゴール

プロジェクトやステータス、担当者などの条件を組み合わせた高度な検索機能を完成させ、「欲しい情報がすぐ見つかる」システムを作る

---

## なぜこれを学ぶのか？

タスクが増えてくると「あのタスクどこだっけ？」という場面が増えます。キーワード検索だけでなく、プロジェクト、ステータス、担当者など複数の条件を組み合わせて検索できると、作業効率が大幅に向上します。

**例え話**: 図書館で本を探すとき、「タイトル」だけでなく「著者」「ジャンル」「出版年」でも絞り込めると、お目当ての本がすぐに見つかります。

---

## 実装内容

### 1. 高度な検索フォームの改善

```html
<!-- app/templates/search/index.html の拡張 -->
{% extends "base.html" %}
{% block title %}🔍 検索{% endblock %}

{% block content %}
<div class="container py-4">
  <h1 class="mb-4">🔍 タスク・プロジェクト検索</h1>

  <!-- 検索フォーム -->
  <div class="card mb-4">
    <div class="card-header">
      <h5 class="mb-0">検索条件</h5>
    </div>
    <div class="card-body">
      <form method="GET" action="{{ url_for('search.index') }}">
        <div class="row g-3">
          <!-- キーワード検索 -->
          <div class="col-md-6">
            <label class="form-label">キーワード</label>
            <div class="input-group">
              <input type="text" class="form-control" name="keyword"
                     value="{{ request.args.get('keyword', '') }}"
                     placeholder="タスク名や説明を検索...">
              <span class="input-group-text">🔍</span>
            </div>
            <small class="form-text text-muted">
              タスク名、説明、プロジェクト名を検索します
            </small>
          </div>

          <!-- プロジェクト選択 -->
          <div class="col-md-6">
            <label class="form-label">プロジェクト</label>
            <select class="form-select" name="project_id">
              <option value="">すべてのプロジェクト</option>
              {% for project in user_projects %}
              <option value="{{ project.id }}"
                      {% if request.args.get('project_id', type=int) == project.id %}selected{% endif %}>
                📁 {{ project.name }}
              </option>
              {% endfor %}
            </select>
          </div>

          <!-- ステータス選択 -->
          <div class="col-md-4">
            <label class="form-label">ステータス</label>
            <select class="form-select" name="status">
              <option value="">すべてのステータス</option>
              <option value="pending"
                      {% if request.args.get('status') == 'pending' %}selected{% endif %}>
                ⏳ 未着手
              </option>
              <option value="in_progress"
                      {% if request.args.get('status') == 'in_progress' %}selected{% endif %}>
                🔄 進行中
              </option>
              <option value="completed"
                      {% if request.args.get('status') == 'completed' %}selected{% endif %}>
                ✅ 完了
              </option>
            </select>
          </div>

          <!-- 優先度選択 -->
          <div class="col-md-4">
            <label class="form-label">優先度</label>
            <select class="form-select" name="priority">
              <option value="">すべての優先度</option>
              <option value="low"
                      {% if request.args.get('priority') == 'low' %}selected{% endif %}>
                🟢 低
              </option>
              <option value="medium"
                      {% if request.args.get('priority') == 'medium' %}selected{% endif %}>
                🟡 中
              </option>
              <option value="high"
                      {% if request.args.get('priority') == 'high' %}selected{% endif %}>
                🔴 高
              </option>
            </select>
          </div>

          <!-- 担当者選択 -->
          <div class="col-md-4">
            <label class="form-label">担当者</label>
            <select class="form-select" name="assignee_id">
              <option value="">すべての担当者</option>
              <option value="{{ current_user.id }}"
                      {% if request.args.get('assignee_id', type=int) == current_user.id %}selected{% endif %}>
                👤 自分のタスク
              </option>
              {% for user in team_members %}
              <option value="{{ user.id }}"
                      {% if request.args.get('assignee_id', type=int) == user.id %}selected{% endif %}>
                👥 {{ user.name }}
              </option>
              {% endfor %}
            </select>
          </div>

          <!-- 期限範囲 -->
          <div class="col-md-6">
            <label class="form-label">期限（開始）</label>
            <input type="date" class="form-control" name="due_from"
                   value="{{ request.args.get('due_from') }}">
          </div>

          <div class="col-md-6">
            <label class="form-label">期限（終了）</label>
            <input type="date" class="form-control" name="due_to"
                   value="{{ request.args.get('due_to') }}">
          </div>
        </div>

        <!-- 検索ボタン -->
        <div class="row mt-4">
          <div class="col-12 d-flex gap-2">
            <button type="submit" class="btn btn-primary">
              🔍 検索実行
            </button>
            <a href="{{ url_for('search.index') }}" class="btn btn-outline-secondary">
              🔄 条件クリア
            </a>

            <!-- クイック検索ボタン -->
            <div class="ms-auto">
              <button type="button" class="btn btn-outline-info" onclick="quickSearchMyTasks()">
                ⚡ 自分のタスク
              </button>
              <button type="button" class="btn btn-outline-warning" onclick="quickSearchOverdue()">
                ⚠️ 期限切れ
              </button>
            </div>
          </div>
        </div>
      </form>
    </div>
  </div>

  <!-- 検索結果サマリー -->
  {% if total_count > 0 %}
  <div class="alert alert-info">
    <strong>🎯 検索結果: {{ total_count }}件</strong>
    {% if request.args.get('keyword') %}
    「{{ request.args.get('keyword') }}」を含む
    {% endif %}
    {% if tasks %}
    タスク{{ tasks|length }}件
    {% endif %}
    {% if projects %}
    プロジェクト{{ projects|length }}件
    {% endif %}
  </div>
  {% endif %}

  <!-- タブ切り替え -->
  {% if tasks or projects %}
  <ul class="nav nav-tabs mb-4" id="searchTabs" role="tablist">
    <li class="nav-item" role="presentation">
      <button class="nav-link active" id="tasks-tab" data-bs-toggle="tab"
              data-bs-target="#tasks-content" type="button" role="tab">
        📋 タスク ({{ tasks|length }})
      </button>
    </li>
    <li class="nav-item" role="presentation">
      <button class="nav-link" id="projects-tab" data-bs-toggle="tab"
              data-bs-target="#projects-content" type="button" role="tab">
        📁 プロジェクト ({{ projects|length }})
      </button>
    </li>
  </ul>
  {% endif %}

  <!-- 検索結果 -->
  <div class="tab-content" id="searchTabsContent">
    <!-- タスク結果 -->
    <div class="tab-pane fade show active" id="tasks-content" role="tabpanel">
      {% if tasks %}
      <div class="row">
        {% for task in tasks %}
        <div class="col-lg-6 mb-3">
          <div class="card h-100">
            <div class="card-body">
              <div class="d-flex justify-content-between align-items-start mb-2">
                <h6 class="card-title mb-0">
                  <a href="{{ url_for('task.detail', task_id=task.id) }}"
                     class="text-decoration-none">
                    {{ task.title }}
                  </a>
                </h6>
                <div>
                  <span class="badge bg-{{ task.status.badge_color }} me-1">
                    {{ task.status.label }}
                  </span>
                  <span class="badge bg-{{ task.priority.badge_color }}">
                    {{ task.priority.label }}
                  </span>
                </div>
              </div>

              <!-- プロジェクト情報 -->
              <div class="text-muted small mb-2">
                📁 {{ task.project.name }}
                {% if task.assignee %}
                • 👤 {{ task.assignee.name }}
                {% endif %}
              </div>

              <!-- 説明（抜粋） -->
              {% if task.description %}
              <p class="text-muted small mb-2">
                {{ task.description[:100] }}{% if task.description|length > 100 %}...{% endif %}
              </p>
              {% endif %}

              <!-- 期限と作業時間 -->
              <div class="d-flex justify-content-between align-items-center">
                <small class="text-muted">
                  {% if task.due_at %}
                  📅 {{ task.due_at.strftime('%m/%d') }}
                  {% if task.is_overdue %}
                  <span class="text-danger">（期限切れ）</span>
                  {% endif %}
                  {% endif %}
                </small>
                {% if task.time_spent_minutes %}
                <small class="text-info">
                  ⏱️ {{ format_time(task.time_spent_minutes) }}
                </small>
                {% endif %}
              </div>
            </div>
          </div>
        </div>
        {% endfor %}
      </div>
      {% else %}
      <div class="text-center py-5">
        <div class="text-muted mb-3">
          <i class="fas fa-search fa-3x"></i>
        </div>
        <h5 class="text-muted">条件に一致するタスクが見つかりません</h5>
        <p class="text-muted">検索条件を変更してもう一度お試しください</p>
      </div>
      {% endif %}
    </div>

    <!-- プロジェクト結果 -->
    <div class="tab-pane fade" id="projects-content" role="tabpanel">
      {% if projects %}
      <div class="row">
        {% for project in projects %}
        <div class="col-lg-6 mb-3">
          <div class="card h-100">
            <div class="card-body">
              <h6 class="card-title">
                <a href="{{ url_for('project.detail', project_id=project.id) }}"
                   class="text-decoration-none">
                  📁 {{ project.name }}
                </a>
              </h6>

              {% if project.description %}
              <p class="text-muted small mb-2">
                {{ project.description[:100] }}{% if project.description|length > 100 %}...{% endif %}
              </p>
              {% endif %}

              <div class="d-flex justify-content-between align-items-center">
                <small class="text-muted">
                  📋 {{ project.tasks|length }}タスク
                  • 👥 {{ project.members|length }}メンバー
                </small>
                <small class="text-muted">
                  {{ project.updated_at.strftime('%m/%d') }}
                </small>
              </div>
            </div>
          </div>
        </div>
        {% endfor %}
      </div>
      {% else %}
      <div class="text-center py-5">
        <div class="text-muted mb-3">
          <i class="fas fa-folder fa-3x"></i>
        </div>
        <h5 class="text-muted">条件に一致するプロジェクトが見つかりません</h5>
      </div>
      {% endif %}
    </div>
  </div>

  <!-- 検索していない場合の初期画面 -->
  {% if total_count == 0 and not request.args.get('keyword') and not request.args.get('project_id') %}
  <div class="text-center py-5">
    <div class="text-muted mb-4">
      <i class="fas fa-search fa-4x"></i>
    </div>
    <h4 class="text-muted mb-3">タスクとプロジェクトを検索</h4>
    <p class="text-muted mb-4">
      キーワードや条件を指定して、必要な情報を素早く見つけましょう
    </p>

    <!-- クイックリンク -->
    <div class="row justify-content-center">
      <div class="col-md-8">
        <div class="row">
          <div class="col-md-6 mb-2">
            <a href="{{ url_for('search.index', assignee_id=current_user.id) }}"
               class="btn btn-outline-primary w-100">
              👤 自分のタスクを見る
            </a>
          </div>
          <div class="col-md-6 mb-2">
            <a href="{{ url_for('search.index', status='in_progress') }}"
               class="btn btn-outline-warning w-100">
              🔄 進行中のタスクを見る
            </a>
          </div>
          <div class="col-md-6 mb-2">
            <a href="{{ url_for('search.index', priority='high') }}"
               class="btn btn-outline-danger w-100">
              🔴 高優先度タスクを見る
            </a>
          </div>
          <div class="col-md-6 mb-2">
            <a href="{{ url_for('search.overdue') }}"
               class="btn btn-outline-danger w-100">
              ⚠️ 期限切れタスクを見る
            </a>
          </div>
        </div>
      </div>
    </div>
  </div>
  {% endif %}
</div>

<script>
// クイック検索機能
function quickSearchMyTasks() {
  const form = document.querySelector('form');
  const assigneeSelect = form.querySelector('select[name="assignee_id"]');
  assigneeSelect.value = '{{ current_user.id }}';
  form.submit();
}

function quickSearchOverdue() {
  const today = new Date().toISOString().split('T')[0];
  const form = document.querySelector('form');
  const dueTo = form.querySelector('input[name="due_to"]');
  const status = form.querySelector('select[name="status"]');

  dueTo.value = today;
  status.value = 'pending';
  form.submit();
}

// 検索結果のハイライト機能
document.addEventListener('DOMContentLoaded', function() {
  const keyword = '{{ request.args.get("keyword", "") }}';
  if (keyword) {
    highlightSearchTerms(keyword);
  }
});

function highlightSearchTerms(keyword) {
  const searchResults = document.querySelectorAll('.card-title, .card-text');
  searchResults.forEach(element => {
    const html = element.innerHTML;
    const regex = new RegExp(`(${keyword})`, 'gi');
    element.innerHTML = html.replace(regex, '<mark>$1</mark>');
  });
}
</script>
{% endblock %}
```
````

### 2. 検索ルートの強化

```python
# app/routes/search.py に機能追加

@search_bp.route("/overdue")
@login_required
def overdue():
    """
    期限切れタスクの一覧表示
    """
    from datetime import datetime

    # 期限切れタスクを取得
    overdue_tasks = Task.query.filter(
        and_(
            Task.due_at < datetime.now(),
            Task.status != TaskStatus.COMPLETED,
            or_(
                Task.assignee_id == current_user.id,
                Task.created_by == current_user.id
            )
        )
    ).order_by(Task.due_at.asc()).all()

    return render_template(
        'search/overdue.html',
        tasks=overdue_tasks,
        total_count=len(overdue_tasks)
    )


@search_bp.route("/api/suggestions")
@login_required
def api_suggestions():
    """
    検索候補のAPIエンドポイント
    """
    query = request.args.get('q', '').strip()

    if len(query) < 2:
        return jsonify([])

    suggestions = []

    # タスク名からの候補
    tasks = Task.query.filter(
        and_(
            Task.title.ilike(f'%{query}%'),
            or_(
                Task.assignee_id == current_user.id,
                Task.created_by == current_user.id
            )
        )
    ).limit(5).all()

    for task in tasks:
        suggestions.append({
            'type': 'task',
            'id': task.id,
            'title': task.title,
            'subtitle': f'📁 {task.project.name}',
            'url': url_for('task.detail', task_id=task.id)
        })

    # プロジェクト名からの候補
    projects = get_user_projects_with_keyword(query)[:3]
    for project in projects:
        suggestions.append({
            'type': 'project',
            'id': project.id,
            'title': project.name,
            'subtitle': f'📋 {project.tasks.count()}タスク',
            'url': url_for('project.detail', project_id=project.id)
        })

    return jsonify(suggestions)


def get_search_context():
    """
    検索画面で使用する共通データを取得
    """
    user_projects = get_user_projects()
    team_members = get_team_members()

    return {
        'user_projects': user_projects,
        'team_members': team_members
    }


def get_team_members():
    """
    チームメンバーの一覧を取得
    """
    # 自分が参加しているプロジェクトのメンバー
    user_projects = get_user_projects()
    member_ids = set()
    members = []

    for project in user_projects:
        for member in project.members:
            if member.id not in member_ids and member.id != current_user.id:
                members.append(member)
                member_ids.add(member.id)

        # プロジェクト作成者も追加
        if project.created_by != current_user.id and project.created_by not in member_ids:
            creator = User.query.get(project.created_by)
            if creator:
                members.append(creator)
                member_ids.add(creator.id)

    return sorted(members, key=lambda u: u.name)
```

### 3. 期限切れタスク専用ページ

```html
<!-- app/templates/search/overdue.html -->
{% extends "base.html" %} {% block title %}⚠️ 期限切れタスク{% endblock %} {%
block content %}
<div class="container py-4">
  <div class="d-flex justify-content-between align-items-center mb-4">
    <h1 class="text-danger">⚠️ 期限切れタスク</h1>
    <a href="{{ url_for('search.index') }}" class="btn btn-outline-secondary">
      🔍 検索画面に戻る
    </a>
  </div>

  {% if tasks %}
  <div class="alert alert-warning">
    <strong>📢 注意:</strong> {{ total_count }}件のタスクが期限を過ぎています。
    優先的に対応することをお勧めします。
  </div>

  <!-- タスク一覧 -->
  <div class="row">
    {% for task in tasks %}
    <div class="col-lg-6 mb-3">
      <div class="card border-danger h-100">
        <div class="card-header bg-danger text-white">
          <div class="d-flex justify-content-between align-items-center">
            <h6 class="mb-0">{{ task.title }}</h6>
            <span class="badge bg-white text-danger">
              {{ (now() - task.due_at).days }}日遅れ
            </span>
          </div>
        </div>
        <div class="card-body">
          <div class="text-muted small mb-2">
            📁 {{ task.project.name }} {% if task.assignee %} • 👤 {{
            task.assignee.name }} {% endif %}
          </div>

          {% if task.description %}
          <p class="small mb-2">
            {{ task.description[:80] }}{% if task.description|length > 80
            %}...{% endif %}
          </p>
          {% endif %}

          <div class="d-flex justify-content-between align-items-center">
            <small class="text-danger">
              📅 期限: {{ task.due_at.strftime('%Y年%m月%d日') }}
            </small>
            <span class="badge bg-{{ task.priority.badge_color }}">
              {{ task.priority.label }}
            </span>
          </div>
        </div>
        <div class="card-footer">
          <div class="d-flex gap-2">
            <a
              href="{{ url_for('task.detail', task_id=task.id) }}"
              class="btn btn-outline-primary btn-sm"
            >
              📋 詳細
            </a>
            {% if task.can_edit(current_user) %}
            <form
              method="POST"
              action="{{ url_for('task.change_status', task_id=task.id) }}"
              class="d-inline"
            >
              <input type="hidden" name="new_status" value="completed" />
              <button type="submit" class="btn btn-success btn-sm">
                ✅ 完了にする
              </button>
            </form>
            {% endif %}
          </div>
        </div>
      </div>
    </div>
    {% endfor %}
  </div>
  {% else %}
  <div class="text-center py-5">
    <div class="text-success mb-3">
      <i class="fas fa-check-circle fa-4x"></i>
    </div>
    <h4 class="text-success">🎉 期限切れタスクはありません！</h4>
    <p class="text-muted">すべてのタスクが期限内に管理されています。</p>
    <a href="{{ url_for('main.home') }}" class="btn btn-primary">
      🏠 ホームに戻る
    </a>
  </div>
  {% endif %}
</div>
{% endblock %}
```

---

## ポイント解説

### 1. 複合検索の実装

**AND 条件と OR 条件**: 複数の検索条件を組み合わせて、より精密な検索が可能になりました。

**直感的な UI**: 条件をフォームで選択するだけで、複雑な検索が簡単に実行できます。

### 2. クイック検索機能

**よく使う検索をワンクリック**: 「自分のタスク」「期限切れ」など、頻繁に使用する検索パターンをボタン一つで実行。

**検索結果のハイライト**: 検索キーワードが結果内で強調表示され、見つけやすくなります。

### 3. 期限管理の強化

**期限切れタスクの専用ページ**: 注意が必要なタスクを一覧表示し、優先的な対応を促します。

**視覚的な警告**: 危険色（赤）を使用して、緊急性を分かりやすく表現。

---

## 動作確認

### 1. 高度検索の確認

1. 複数の条件を組み合わせて検索実行
2. 検索結果でキーワードがハイライトされることを確認
3. タブ切り替えでタスクとプロジェクトが分かれて表示されることを確認

### 2. クイック検索の確認

1. 「自分のタスク」ボタンで自分のタスクのみが表示されることを確認
2. 「期限切れ」ボタンで期限切れタスクが表示されることを確認

---

## 今日の成果

🎉 **検索機能が大幅にパワーアップ！**

**完成した機能**:

- 複数条件による高度検索
- クイック検索ボタン
- 期限切れタスクの専用管理
- 検索結果のハイライト表示

**実用性**: ★★★★★ - 情報管理の効率が劇的に向上

**明日への期待**: Day 20 では統計ダッシュボードを強化して、数字で成果を実感できるようになります！

---

## まとめ

- 複数条件を組み合わせた柔軟な検索が可能になった
- よく使う検索パターンをワンクリックで実行できるようになった
- 期限切れタスクを見逃しにくくなった
- 検索結果の視認性が向上した

**情報アクセスの革命**: 必要な情報に素早くアクセスできることで、作業効率が大幅に向上します！

```

```
