# Day 9: 🎯 カンバンボード - タスクの視覚的管理

---

## 今日のゴール

昨日作ったプロジェクト機能に、実際のタスク管理画面を追加します。「To-Do」「進行中」「完了」の 3 つの列に分けたカンバンボード形式で、ドラッグ&ドロップでタスクを移動できる直感的なインターフェースを作ります。

---

## なぜこれを学ぶのか？

カンバンボードは、現代のプロジェクト管理で最も人気のある手法の一つです。Trello や Jira など、多くのツールで採用されており、視覚的にタスクの状況が分かるため、チーム全体の生産性向上に大きく貢献します。

**例え話**: 洗濯物を「洗う前」「洗濯中」「乾燥中」に分けて管理するように、タスクも段階別に整理すると分かりやすくなります。

---

## 実装内容

### 1. プロジェクト詳細テンプレートの実装

```html
<!-- app/templates/projects/detail.html -->
{% extends "base.html" %} {% block title %}{{ project.name }} -
プロジェクト詳細{% endblock %} {% block extra_css %}
<style>
  .kanban-board {
    min-height: 70vh;
    overflow-x: auto;
  }

  .kanban-column {
    min-height: 60vh;
    background: #f8f9fa;
    border-radius: 8px;
    padding: 1rem;
    margin-bottom: 1rem;
  }

  .kanban-header {
    background: white;
    border-radius: 6px;
    padding: 0.75rem;
    margin-bottom: 1rem;
    border-left: 4px solid;
    font-weight: 600;
  }

  .todo-header {
    border-left-color: #6c757d;
  }
  .progress-header {
    border-left-color: #007bff;
  }
  .completed-header {
    border-left-color: #28a745;
  }

  .task-card {
    background: white;
    border-radius: 6px;
    padding: 1rem;
    margin-bottom: 0.75rem;
    border: 1px solid #dee2e6;
    cursor: pointer;
    transition: all 0.2s ease;
    position: relative;
  }

  .task-card:hover {
    transform: translateY(-1px);
    box-shadow: 0 4px 8px rgba(0, 0, 0, 0.1);
  }

  .task-card.dragging {
    opacity: 0.5;
    transform: rotate(5deg);
  }

  .kanban-column.drag-over {
    background: #e3f2fd;
    border: 2px dashed #007bff;
  }

  .task-priority {
    position: absolute;
    top: 0.5rem;
    right: 0.5rem;
    width: 8px;
    height: 8px;
    border-radius: 50%;
  }

  .priority-low {
    background: #6c757d;
  }
  .priority-medium {
    background: #ffc107;
  }
  .priority-high {
    background: #dc3545;
  }

  .task-assignee {
    background: #007bff;
    color: white;
    width: 30px;
    height: 30px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 0.8rem;
    font-weight: bold;
  }

  .project-header {
    background: linear-gradient(
      135deg,
      {{project.color}} 0%,
      {{project.color}}dd 100%
    );
    color: white;
    border-radius: 15px;
    padding: 2rem;
  }

  .status-select {
    border: none;
    background: transparent;
    font-size: 0.8rem;
    padding: 0.25rem 0.5rem;
    border-radius: 4px;
  }

  .add-task-card {
    border: 2px dashed #dee2e6;
    background: transparent;
    color: #6c757d;
    transition: all 0.2s ease;
    text-align: center;
    padding: 2rem 1rem;
  }

  .add-task-card:hover {
    border-color: #007bff;
    color: #007bff;
    background: #f8f9fa;
  }
</style>
{% endblock %} {% block content %}
<div class="container-fluid">
  <!-- プロジェクトヘッダー -->
  <div class="project-header mb-4">
    <div class="row align-items-center">
      <div class="col-md-8">
        <h2 class="mb-0">{{ project.name }}</h2>
        {% if project.description %}
        <p class="mb-0 mt-2 opacity-75">{{ project.description }}</p>
        {% endif %}
        <div class="mt-3">
          <span class="badge bg-light text-dark me-2"
            >📋 {{ project.task_count }} タスク</span
          >
          <span class="badge bg-light text-dark me-2"
            >✅ {{ project.completed_task_count }} 完了</span
          >
          <span class="badge bg-light text-dark"
            >👥 {{ project.member_count + 1 }} メンバー</span
          >
        </div>
      </div>
      <div class="col-md-4 text-end">
        <div class="d-flex justify-content-end align-items-center">
          <div class="me-3">
            <div class="progress" style="width: 120px; height: 10px;">
              <div
                class="progress-bar bg-light"
                style="width: {{ project.progress_percentage }}%"
              ></div>
            </div>
            <small class="opacity-75"
              >{{ project.progress_percentage }}% 完了</small
            >
          </div>
          <a
            href="{{ url_for('projects.new_task', id=project.id) }}"
            class="btn btn-light"
          >
            ➕ タスク追加
          </a>
        </div>
      </div>
    </div>
  </div>

  <!-- カンバンボード -->
  <div class="kanban-board">
    <div class="row g-3">
      <!-- To-Do 列 -->
      <div class="col-md-4">
        <div class="kanban-column" data-status="todo">
          <div class="kanban-header todo-header">
            <div class="d-flex justify-content-between align-items-center">
              <span>📋 To-Do</span>
              <span class="badge bg-secondary">{{ todo_tasks|length }}</span>
            </div>
          </div>

          <!-- タスクカード -->
          {% for task in todo_tasks %} {% include 'projects/task_card.html' %}
          {% endfor %}

          <!-- タスク追加カード -->
          <div
            class="add-task-card"
            onclick="location.href='{{ url_for('projects.new_task', id=project.id) }}'"
          >
            <div>
              <h3 class="mb-2">➕</h3>
              <p class="mb-0">新しいタスクを追加</p>
            </div>
          </div>
        </div>
      </div>

      <!-- 進行中 列 -->
      <div class="col-md-4">
        <div class="kanban-column" data-status="in_progress">
          <div class="kanban-header progress-header">
            <div class="d-flex justify-content-between align-items-center">
              <span>🔄 進行中</span>
              <span class="badge bg-primary"
                >{{ in_progress_tasks|length }}</span
              >
            </div>
          </div>

          {% for task in in_progress_tasks %} {% include
          'projects/task_card.html' %} {% endfor %} {% if not in_progress_tasks
          %}
          <div class="text-center text-muted mt-4">
            <p>進行中のタスクがありません</p>
            <small>To-Doからタスクを移動してください</small>
          </div>
          {% endif %}
        </div>
      </div>

      <!-- 完了 列 -->
      <div class="col-md-4">
        <div class="kanban-column" data-status="completed">
          <div class="kanban-header completed-header">
            <div class="d-flex justify-content-between align-items-center">
              <span>✅ 完了</span>
              <span class="badge bg-success">{{ completed_tasks|length }}</span>
            </div>
          </div>

          {% for task in completed_tasks %} {% include 'projects/task_card.html'
          %} {% endfor %} {% if not completed_tasks %}
          <div class="text-center text-muted mt-4">
            <p>完了したタスクがありません</p>
            <small>🎉 最初のタスクを完了させましょう！</small>
          </div>
          {% endif %}
        </div>
      </div>
    </div>
  </div>
</div>

<!-- タスク詳細モーダル -->
<div class="modal fade" id="taskDetailModal" tabindex="-1">
  <div class="modal-dialog modal-lg">
    <div class="modal-content">
      <div class="modal-header">
        <h5 class="modal-title">タスク詳細</h5>
        <button
          type="button"
          class="btn-close"
          data-bs-dismiss="modal"
        ></button>
      </div>
      <div class="modal-body" id="taskDetailContent">
        <!-- Ajax でコンテンツを読み込み -->
      </div>
    </div>
  </div>
</div>

<script>
  // ドラッグ&ドロップ機能
  document.addEventListener("DOMContentLoaded", function () {
    const taskCards = document.querySelectorAll(".task-card");
    const columns = document.querySelectorAll(".kanban-column");

    taskCards.forEach((card) => {
      card.draggable = true;

      card.addEventListener("dragstart", function (e) {
        this.classList.add("dragging");
        e.dataTransfer.setData("text/plain", this.dataset.taskId);
      });

      card.addEventListener("dragend", function () {
        this.classList.remove("dragging");
      });
    });

    columns.forEach((column) => {
      column.addEventListener("dragover", function (e) {
        e.preventDefault();
        this.classList.add("drag-over");
      });

      column.addEventListener("dragleave", function () {
        this.classList.remove("drag-over");
      });

      column.addEventListener("drop", function (e) {
        e.preventDefault();
        this.classList.remove("drag-over");

        const taskId = e.dataTransfer.getData("text/plain");
        const newStatus = this.dataset.status;

        updateTaskStatus(taskId, newStatus);
      });
    });
  });

  // タスクステータス更新
  function updateTaskStatus(taskId, newStatus) {
    fetch(`/projects/tasks/${taskId}/update_status`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ status: newStatus }),
    })
      .then((response) => response.json())
      .then((data) => {
        if (data.success) {
          location.reload(); // ページをリロードして最新状態を表示
        } else {
          alert("エラー: " + data.message);
        }
      })
      .catch((error) => {
        console.error("Error:", error);
        alert("ステータス更新に失敗しました");
      });
  }

  // タスク詳細表示
  function showTaskDetail(taskId) {
    fetch(`/projects/tasks/${taskId}/detail`)
      .then((response) => response.text())
      .then((html) => {
        document.getElementById("taskDetailContent").innerHTML = html;
        new bootstrap.Modal(document.getElementById("taskDetailModal")).show();
      });
  }

  // ステータス選択変更
  function changeTaskStatus(taskId, newStatus) {
    updateTaskStatus(taskId, newStatus);
  }
</script>
{% endblock %}
```

### 2. タスクカードのコンポーネント

```html
<!-- app/templates/projects/task_card.html -->
<div class="task-card" data-task-id="{{ task.id }}" onclick="showTaskDetail({{ task.id }})">
    <!-- 優先度インジケーター -->
    <div class="task-priority priority-{{ task.priority }}"></div>

    <div class="d-flex justify-content-between align-items-start mb-2">
        <h6 class="card-title mb-0">{{ task.title }}</h6>
        <select class="status-select" onchange="changeTaskStatus({{ task.id }}, this.value)" onclick="event.stopPropagation()">
            <option value="todo" {% if task.status == 'todo' %}selected{% endif %}>📋 To-Do</option>
            <option value="in_progress" {% if task.status == 'in_progress' %}selected{% endif %}>🔄 進行中</option>
            <option value="completed" {% if task.status == 'completed' %}selected{% endif %}>✅ 完了</option>
        </select>
    </div>

    {% if task.description %}
        <p class="card-text text-muted small mb-2">
            {{ task.description[:60] }}{% if task.description|length > 60 %}...{% endif %}
        </p>
    {% endif %}

    <div class="d-flex justify-content-between align-items-center">
        <div class="d-flex align-items-center">
            <!-- 担当者 -->
            {% if task.assigned_to %}
                <div class="task-assignee me-2" title="{{ task.assigned_to.display_name or task.assigned_to.username }}">
                    {{ (task.assigned_to.display_name or task.assigned_to.username)[0].upper() }}
                </div>
            {% else %}
                <div class="task-assignee me-2 bg-secondary" title="未割り当て">
                    ?
                </div>
            {% endif %}

            <!-- 期限 -->
            {% if task.due_date %}
                <small class="text-muted">
                    📅 {{ task.due_date.strftime('%m/%d') }}
                    {% if task.is_overdue %}
                        <span class="text-danger">⚠️</span>
                    {% endif %}
                </small>
            {% endif %}
        </div>

        <div class="d-flex align-items-center">
            <!-- 優先度バッジ -->
            <span class="badge badge-{{ task.priority_badge_class }} me-1">
                {% if task.priority == 'low' %}低
                {% elif task.priority == 'medium' %}中
                {% elif task.priority == 'high' %}高{% endif %}
            </span>
        </div>
    </div>

    <!-- 期限切れ警告 -->
    {% if task.is_overdue %}
        <div class="alert alert-danger alert-sm mt-2 mb-0">
            ⚠️ 期限切れです
        </div>
    {% endif %}
</div>
```

### 3. タスク作成フォームテンプレート

```html
<!-- app/templates/projects/new_task.html -->
{% extends "base.html" %}

{% block title %}新しいタスク - {{ project.name }}{% endblock %}

{% block content %}
<div class="container">
    <div class="row justify-content-center">
        <div class="col-md-8">
            <!-- ヘッダー -->
            <div class="mb-4">
                <nav aria-label="breadcrumb">
                    <ol class="breadcrumb">
                        <li class="breadcrumb-item"><a href="{{ url_for('projects.index') }}">プロジェクト</a></li>
                        <li class="breadcrumb-item"><a href="{{ url_for('projects.detail', id=project.id) }}">{{ project.name }}</a></li>
                        <li class="breadcrumb-item active">新しいタスク</li>
                    </ol>
                </nav>
                <h2>➕ 新しいタスクを作成</h2>
                <p class="text-muted">プロジェクト「{{ project.name }}」にタスクを追加します</p>
            </div>

            <!-- フォーム -->
            <div class="card">
                <div class="card-body">
                    <form method="POST">
                        <!-- タスクタイトル -->
                        <div class="mb-3">
                            <label for="title" class="form-label">
                                <strong>タスクタイトル</strong> <span class="text-danger">*</span>
                            </label>
                            <input type="text" class="form-control" id="title" name="title"
                                   placeholder="例: ユーザー登録機能の実装" required maxlength="200">
                            <div class="form-text">何をする必要があるかを簡潔に書いてください</div>
                        </div>

                        <!-- 説明 -->
                        <div class="mb-3">
                            <label for="description" class="form-label">
                                <strong>詳細説明</strong>
                            </label>
                            <textarea class="form-control" id="description" name="description" rows="4"
                                      placeholder="タスクの詳細、注意点、参考資料などを記載してください"></textarea>
                        </div>

                        <div class="row">
                            <!-- 優先度 -->
                            <div class="col-md-4">
                                <div class="mb-3">
                                    <label for="priority" class="form-label">
                                        <strong>優先度</strong>
                                    </label>
                                    <select class="form-select" id="priority" name="priority">
                                        <option value="low">🟢 低い</option>
                                        <option value="medium" selected>🟡 普通</option>
                                        <option value="high">🔴 高い</option>
                                    </select>
                                </div>
                            </div>

                            <!-- 担当者 -->
                            <div class="col-md-4">
                                <div class="mb-3">
                                    <label for="assigned_to_id" class="form-label">
                                        <strong>担当者</strong>
                                    </label>
                                    <select class="form-select" id="assigned_to_id" name="assigned_to_id">
                                        <option value="">未割り当て</option>
                                        {% for member in members %}
                                            <option value="{{ member.id }}" {% if member.id == current_user.id %}selected{% endif %}>
                                                {{ member.display_name or member.username }}
                                                {% if member.id == current_user.id %}(自分){% endif %}
                                                {% if member.id == project.owner_id %}(オーナー){% endif %}
                                            </option>
                                        {% endfor %}
                                    </select>
                                </div>
                            </div>

                            <!-- 期限 -->
                            <div class="col-md-4">
                                <div class="mb-3">
                                    <label for="due_date" class="form-label">
                                        <strong>期限</strong>
                                    </label>
                                    <input type="date" class="form-control" id="due_date" name="due_date"
                                           min="{{ datetime.now().strftime('%Y-%m-%d') }}">
                                    <div class="form-text">期限を設定すると進捗管理がしやすくなります</div>
                                </div>
                            </div>
                        </div>

                        <!-- 送信ボタン -->
                        <div class="d-flex justify-content-between">
                            <a href="{{ url_for('projects.detail', id=project.id) }}" class="btn btn-secondary">
                                ← キャンセル
                            </a>
                            <button type="submit" class="btn btn-primary">
                                ✅ タスクを作成
                            </button>
                        </div>
                    </form>
                </div>
            </div>

            <!-- 使い方ヒント -->
            <div class="card mt-4">
                <div class="card-header">
                    <h6 class="mb-0">💡 効果的なタスク作成のコツ</h6>
                </div>
                <div class="card-body">
                    <ul class="mb-0">
                        <li><strong>具体的なタイトル</strong>: 「修正」ではなく「ログイン画面のバリデーション修正」</li>
                        <li><strong>適切な優先度</strong>: 緊急度と重要度を考慮して設定</li>
                        <li><strong>現実的な期限</strong>: 余裕を持ったスケジュールで品質を保つ</li>
                        <li><strong>担当者の明確化</strong>: 責任の所在を明確にして効率化</li>
                    </ul>
                </div>
            </div>
        </div>
    </div>
</div>
{% endblock %}
```

### 4. メインアプリケーションでのルート登録

```python
# app/__init__.py の更新（Blueprintの登録）
from app.routes.projects import projects_bp

def create_app():
    # ... 既存のコード ...

    # Blueprintの登録
    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(simple_bp)
    app.register_blueprint(projects_bp)  # 追加

    return app
```

### 5. ナビゲーションの更新

```html
<!-- app/templates/includes/navbar.html の更新 -->
<ul class="navbar-nav me-auto">
  {% if current_user.is_authenticated %}
  <li class="nav-item">
    <a class="nav-link" href="{{ url_for('main.dashboard') }}">
      🏠 ダッシュボード
    </a>
  </li>
  <li class="nav-item">
    <a class="nav-link" href="{{ url_for('projects.index') }}">
      👥 プロジェクト
    </a>
  </li>
  <li class="nav-item">
    <a class="nav-link" href="{{ url_for('simple.todos_list') }}">
      ✅ 個人タスク
    </a>
  </li>
  <li class="nav-item">
    <a class="nav-link" href="{{ url_for('simple.notes_list') }}"> 📝 メモ </a>
  </li>
  {% endif %}
</ul>
```

---

## ポイント解説

### 1. カンバンボードの設計思想

カンバンボードは**作業の見える化**が最大の特徴です：

- **To-Do**: まだ手を付けていないタスク
- **進行中**: 現在作業中のタスク
- **完了**: 終わったタスク

**例え話**: 料理で「材料準備」「調理中」「完成」に分けるのと同じで、今どの段階かが一目で分かります。

### 2. ドラッグ&ドロップの実装

```javascript
card.addEventListener("dragstart", function (e) {
  this.classList.add("dragging");
  e.dataTransfer.setData("text/plain", this.dataset.taskId);
});
```

HTML5 のドラッグ&ドロップ API を使って、直感的な操作を実現しています。

**例え話**: 付箋を壁のボードで移動させるように、マウスでタスクを移動できます。

### 3. 担当者とアクセス権限

```python
def is_member(self, user):
    """ユーザーがプロジェクトメンバーかどうか"""
    if self.owner_id == user.id:
        return True
    return any(member.user_id == user.id for member in self.members)
```

プロジェクトメンバーのみがタスクを操作できる権限管理を実装しています。

---

## 今日の成果

### 動作確認手順

1. **プロジェクトの確認**

   - 昨日作成したプロジェクトの詳細画面にアクセス
   - カンバンボード形式でタスクが表示されることを確認

2. **タスク作成の確認**

   - 「タスク追加」ボタンから新しいタスクを作成
   - タイトル、説明、優先度、担当者、期限を設定
   - 作成後にカンバンボードに表示されることを確認

3. **ドラッグ&ドロップの確認**

   - タスクカードをドラッグして異なる列に移動
   - ステータスが更新されることを確認
   - ページリロード後も変更が保持されることを確認

4. **レスポンシブデザインの確認**
   - スマートフォンサイズでカンバンボードが適切に表示される
   - タッチデバイスでもタスク操作ができる

### 期待される結果

- ✅ 3 列のカンバンボードが表示される
- ✅ タスクがドラッグ&ドロップで移動できる
- ✅ タスクの詳細情報が適切に表示される
- ✅ 担当者と期限が視覚的に分かる
- ✅ 優先度が色で区別される
- ✅ 進捗がリアルタイムで更新される

---

## まとめ

今日は本格的なプロジェクト管理画面を実装しました！

**今日実装した機能**:

- ✅ カンバンボード形式のタスク表示
- ✅ ドラッグ&ドロップによる直感的な操作
- ✅ タスクの詳細情報表示
- ✅ 担当者・期限・優先度の管理
- ✅ レスポンシブデザイン対応
- ✅ リアルタイムなステータス更新

**明日の予告**: チーム機能をさらに強化して、プロジェクトメンバーの招待機能と、高度な検索・フィルタリング機能を実装します。本格的なチーム開発環境の完成に向けて進みましょう！
