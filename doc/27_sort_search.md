# Day 27: 📊 「並び替えて見やすく！」ソート・検索強化

---

## 今日のゴール

タスク一覧の並び替え機能と高度な検索機能を完成させ、「クリック一つで情報整理ができる」システムを作る

---

## なぜこれを学ぶのか？

情報が増えてくると「探したいものがすぐに見つからない」という問題が発生します。適切なソート機能と検索機能があることで、大量のデータの中から必要な情報を瞬時に見つけることができます。

**例え話**: 図書館の本を「著者名順」「出版日順」「ジャンル別」に並び替えられるように、タスクも「期限順」「優先度順」「プロジェクト別」に整理できることで、目的の情報に素早くアクセスできます。

---

## 実装内容

### 1. 高度なソート機能の実装

```python
# app/core/sorting.py
"""
Day 27: 高度なソート機能

【初心者向け解説】
タスクやプロジェクトの並び替えロジックを定義します。
複数の条件を組み合わせた複合ソートも実装します。
"""

from sqlalchemy import asc, desc, case, func
from app.models.task import Task, TaskStatus, TaskPriority
from app.models.project import Project

class TaskSorter:
    """タスクのソート機能"""

    SORT_OPTIONS = {
        'due_date_asc': {
            'label': '期限が近い順',
            'description': '期限の近いタスクから表示',
            'icon': '📅↑'
        },
        'due_date_desc': {
            'label': '期限が遠い順',
            'description': '期限の遠いタスクから表示',
            'icon': '📅↓'
        },
        'priority_desc': {
            'label': '優先度が高い順',
            'description': '重要なタスクから表示',
            'icon': '🔥↓'
        },
        'priority_asc': {
            'label': '優先度が低い順',
            'description': '優先度の低いタスクから表示',
            'icon': '🔥↑'
        },
        'status_progress': {
            'label': 'ステータス順（進行中優先）',
            'description': '進行中→未着手→完了の順',
            'icon': '🔄'
        },
        'created_desc': {
            'label': '作成日が新しい順',
            'description': '最近作成されたタスクから表示',
            'icon': '🆕↓'
        },
        'created_asc': {
            'label': '作成日が古い順',
            'description': '古いタスクから表示',
            'icon': '🆕↑'
        },
        'updated_desc': {
            'label': '更新日が新しい順',
            'description': '最近更新されたタスクから表示',
            'icon': '🔄↓'
        },
        'title_asc': {
            'label': 'タイトル順（A-Z）',
            'description': 'タイトルのアルファベット順',
            'icon': '📝↑'
        },
        'workload_desc': {
            'label': '作業時間が多い順',
            'description': '時間のかかるタスクから表示',
            'icon': '⏱️↓'
        }
    }

    @staticmethod
    def apply_sort(query, sort_key='due_date_asc'):
        """クエリにソート条件を適用"""

        if sort_key == 'due_date_asc':
            # 期限なしは最後、期限ありは期限順
            return query.order_by(
                case((Task.due_at.is_(None), 1), else_=0),
                Task.due_at.asc(),
                Task.priority.desc()  # 同じ期限なら優先度順
            )

        elif sort_key == 'due_date_desc':
            return query.order_by(
                Task.due_at.desc(),
                Task.priority.desc()
            )

        elif sort_key == 'priority_desc':
            return query.order_by(
                Task.priority.desc(),
                case((Task.due_at.is_(None), 1), else_=0),
                Task.due_at.asc()
            )

        elif sort_key == 'priority_asc':
            return query.order_by(
                Task.priority.asc(),
                Task.due_at.asc()
            )

        elif sort_key == 'status_progress':
            # 進行中 > 未着手 > 完了の順
            status_order = case(
                (Task.status == TaskStatus.IN_PROGRESS, 1),
                (Task.status == TaskStatus.PENDING, 2),
                (Task.status == TaskStatus.COMPLETED, 3),
                else_=4
            )
            return query.order_by(
                status_order,
                Task.priority.desc(),
                Task.due_at.asc()
            )

        elif sort_key == 'created_desc':
            return query.order_by(Task.created_at.desc())

        elif sort_key == 'created_asc':
            return query.order_by(Task.created_at.asc())

        elif sort_key == 'updated_desc':
            return query.order_by(Task.updated_at.desc())

        elif sort_key == 'title_asc':
            return query.order_by(Task.title.asc())

        elif sort_key == 'workload_desc':
            return query.order_by(
                Task.time_spent_minutes.desc().nullslast(),
                Task.priority.desc()
            )

        else:
            # デフォルト: 期限順
            return TaskSorter.apply_sort(query, 'due_date_asc')


class ProjectSorter:
    """プロジェクトのソート機能"""

    SORT_OPTIONS = {
        'updated_desc': {
            'label': '最近更新された順',
            'description': 'アクティブなプロジェクトから表示',
            'icon': '🔄↓'
        },
        'created_desc': {
            'label': '作成日が新しい順',
            'description': '新しいプロジェクトから表示',
            'icon': '🆕↓'
        },
        'name_asc': {
            'label': 'プロジェクト名順（A-Z）',
            'description': '名前のアルファベット順',
            'icon': '📝↑'
        },
        'task_count_desc': {
            'label': 'タスク数が多い順',
            'description': 'タスクの多いプロジェクトから表示',
            'icon': '📋↓'
        },
        'completion_rate_desc': {
            'label': '進捗率が高い順',
            'description': '完了に近いプロジェクトから表示',
            'icon': '📊↓'
        }
    }

    @staticmethod
    def apply_sort(query, sort_key='updated_desc'):
        """プロジェクトクエリにソート条件を適用"""

        if sort_key == 'updated_desc':
            return query.order_by(Project.updated_at.desc())

        elif sort_key == 'created_desc':
            return query.order_by(Project.created_at.desc())

        elif sort_key == 'name_asc':
            return query.order_by(Project.name.asc())

        elif sort_key == 'task_count_desc':
            # タスク数でソート（サブクエリを使用）
            task_count = func.count(Task.id).label('task_count')
            return query.outerjoin(Task)\
                .group_by(Project.id)\
                .order_by(task_count.desc())

        else:
            return ProjectSorter.apply_sort(query, 'updated_desc')
```

### 2. 高度な検索機能の実装

```python
# app/core/search.py
"""
Day 27: 高度な検索機能

【初心者向け解説】
複数の条件を組み合わせた検索機能を実装します。
"""

from sqlalchemy import or_, and_, func
from app.models.task import Task, TaskStatus, TaskPriority
from app.models.project import Project
from app.models.user import User
from app.models.comment import Comment

class TaskSearcher:
    """タスク検索機能"""

    @staticmethod
    def search(query, search_params):
        """
        複合検索を実行

        search_params: {
            'keyword': str,              # キーワード検索
            'status': list,              # ステータス
            'priority': list,            # 優先度
            'assignee_id': int,          # 担当者
            'project_id': int,           # プロジェクト
            'due_date_from': date,       # 期限開始日
            'due_date_to': date,         # 期限終了日
            'has_due_date': bool,        # 期限設定有無
            'is_overdue': bool,          # 期限切れ
            'created_by': int,           # 作成者
            'has_comments': bool,        # コメント有無
            'work_time_min': int,        # 最小作業時間
            'work_time_max': int,        # 最大作業時間
        }
        """

        # キーワード検索
        keyword = search_params.get('keyword', '').strip()
        if keyword:
            # タイトル、説明、コメントから検索
            keyword_filter = or_(
                Task.title.ilike(f'%{keyword}%'),
                Task.description.ilike(f'%{keyword}%'),
                Task.comments.any(Comment.content.ilike(f'%{keyword}%'))
            )
            query = query.filter(keyword_filter)

        # ステータス検索
        status_list = search_params.get('status', [])
        if status_list:
            status_enums = []
            for status in status_list:
                try:
                    status_enums.append(TaskStatus(status))
                except ValueError:
                    pass
            if status_enums:
                query = query.filter(Task.status.in_(status_enums))

        # 優先度検索
        priority_list = search_params.get('priority', [])
        if priority_list:
            priority_enums = []
            for priority in priority_list:
                try:
                    priority_enums.append(TaskPriority(priority))
                except ValueError:
                    pass
            if priority_enums:
                query = query.filter(Task.priority.in_(priority_enums))

        # 担当者検索
        assignee_id = search_params.get('assignee_id')
        if assignee_id:
            query = query.filter(Task.assignee_id == assignee_id)

        # プロジェクト検索
        project_id = search_params.get('project_id')
        if project_id:
            query = query.filter(Task.project_id == project_id)

        # 期限範囲検索
        due_date_from = search_params.get('due_date_from')
        due_date_to = search_params.get('due_date_to')
        if due_date_from:
            query = query.filter(Task.due_at >= due_date_from)
        if due_date_to:
            query = query.filter(Task.due_at <= due_date_to)

        # 期限設定有無
        has_due_date = search_params.get('has_due_date')
        if has_due_date is not None:
            if has_due_date:
                query = query.filter(Task.due_at.isnot(None))
            else:
                query = query.filter(Task.due_at.is_(None))

        # 期限切れ検索
        is_overdue = search_params.get('is_overdue')
        if is_overdue:
            from datetime import datetime
            query = query.filter(
                and_(
                    Task.due_at < datetime.now(),
                    Task.status != TaskStatus.COMPLETED
                )
            )

        # 作成者検索
        created_by = search_params.get('created_by')
        if created_by:
            query = query.filter(Task.created_by == created_by)

        # コメント有無
        has_comments = search_params.get('has_comments')
        if has_comments is not None:
            if has_comments:
                query = query.filter(Task.comments.any())
            else:
                query = query.filter(~Task.comments.any())

        # 作業時間範囲
        work_time_min = search_params.get('work_time_min')
        work_time_max = search_params.get('work_time_max')
        if work_time_min is not None:
            query = query.filter(Task.time_spent_minutes >= work_time_min)
        if work_time_max is not None:
            query = query.filter(Task.time_spent_minutes <= work_time_max)

        return query

    @staticmethod
    def get_search_suggestions(keyword, limit=5):
        """検索候補を取得"""
        if not keyword or len(keyword) < 2:
            return []

        # タスクタイトルからの候補
        task_suggestions = Task.query.filter(
            Task.title.ilike(f'%{keyword}%')
        ).with_entities(Task.title).distinct().limit(limit).all()

        suggestions = [title[0] for title in task_suggestions]

        # プロジェクト名からの候補も追加
        if len(suggestions) < limit:
            project_suggestions = Project.query.filter(
                Project.name.ilike(f'%{keyword}%')
            ).with_entities(Project.name).distinct().limit(limit - len(suggestions)).all()

            suggestions.extend([name[0] for name in project_suggestions])

        return suggestions
```

### 3. 改良されたタスク一覧ページ

```html
<!-- app/templates/task/advanced_list.html -->
{% extends "base.html" %}
{% block title %}📋 タスク一覧（高度検索）{% endblock %}

{% block content %}
<div class="container py-4">
  <!-- ヘッダー -->
  <div class="d-flex justify-content-between align-items-center mb-4">
    <h1>📋 タスク一覧</h1>
    <div>
      <a href="{{ url_for('task.create') }}" class="btn btn-primary">
        ➕ 新しいタスク
      </a>
      <button class="btn btn-outline-secondary" type="button" data-bs-toggle="collapse"
              data-bs-target="#advancedSearch">
        🔍 高度な検索
      </button>
    </div>
  </div>

  <!-- 高度な検索フォーム -->
  <div class="collapse mb-4" id="advancedSearch">
    <div class="card">
      <div class="card-header">
        <h6 class="mb-0">🔍 高度な検索・フィルター</h6>
      </div>
      <div class="card-body">
        <form method="GET" class="row g-3">
          <!-- キーワード検索 -->
          <div class="col-md-6">
            <label class="form-label">キーワード</label>
            <div class="input-group">
              <input type="text" class="form-control" name="keyword"
                     value="{{ search_params.keyword or '' }}"
                     placeholder="タイトル、説明、コメントから検索..."
                     id="searchKeyword">
              <button class="btn btn-outline-secondary" type="button"
                      onclick="clearSearch()">クリア</button>
            </div>
            <div id="searchSuggestions" class="list-group position-absolute"
                 style="z-index: 1000; display: none;"></div>
          </div>

          <!-- ステータス -->
          <div class="col-md-3">
            <label class="form-label">ステータス</label>
            <div class="form-check-group">
              <div class="form-check">
                <input class="form-check-input" type="checkbox" name="status"
                       value="pending" id="status_pending"
                       {% if 'pending' in search_params.status %}checked{% endif %}>
                <label class="form-check-label" for="status_pending">未着手</label>
              </div>
              <div class="form-check">
                <input class="form-check-input" type="checkbox" name="status"
                       value="in_progress" id="status_in_progress"
                       {% if 'in_progress' in search_params.status %}checked{% endif %}>
                <label class="form-check-label" for="status_in_progress">進行中</label>
              </div>
              <div class="form-check">
                <input class="form-check-input" type="checkbox" name="status"
                       value="completed" id="status_completed"
                       {% if 'completed' in search_params.status %}checked{% endif %}>
                <label class="form-check-label" for="status_completed">完了</label>
              </div>
            </div>
          </div>

          <!-- 優先度 -->
          <div class="col-md-3">
            <label class="form-label">優先度</label>
            <div class="form-check-group">
              <div class="form-check">
                <input class="form-check-input" type="checkbox" name="priority"
                       value="high" id="priority_high"
                       {% if 'high' in search_params.priority %}checked{% endif %}>
                <label class="form-check-label" for="priority_high">高</label>
              </div>
              <div class="form-check">
                <input class="form-check-input" type="checkbox" name="priority"
                       value="medium" id="priority_medium"
                       {% if 'medium' in search_params.priority %}checked{% endif %}>
                <label class="form-check-label" for="priority_medium">中</label>
              </div>
              <div class="form-check">
                <input class="form-check-input" type="checkbox" name="priority"
                       value="low" id="priority_low"
                       {% if 'low' in search_params.priority %}checked{% endif %}>
                <label class="form-check-label" for="priority_low">低</label>
              </div>
            </div>
          </div>

          <!-- 担当者 -->
          <div class="col-md-4">
            <label class="form-label">担当者</label>
            <select class="form-select" name="assignee_id">
              <option value="">すべて</option>
              {% for user in users %}
              <option value="{{ user.id }}"
                      {% if search_params.assignee_id == user.id %}selected{% endif %}>
                {{ user.name }}
              </option>
              {% endfor %}
            </select>
          </div>

          <!-- プロジェクト -->
          <div class="col-md-4">
            <label class="form-label">プロジェクト</label>
            <select class="form-select" name="project_id">
              <option value="">すべて</option>
              {% for project in projects %}
              <option value="{{ project.id }}"
                      {% if search_params.project_id == project.id %}selected{% endif %}>
                {{ project.name }}
              </option>
              {% endfor %}
            </select>
          </div>

          <!-- 期限範囲 -->
          <div class="col-md-4">
            <label class="form-label">期限範囲</label>
            <div class="input-group">
              <input type="date" class="form-control" name="due_date_from"
                     value="{{ search_params.due_date_from or '' }}">
              <span class="input-group-text">〜</span>
              <input type="date" class="form-control" name="due_date_to"
                     value="{{ search_params.due_date_to or '' }}">
            </div>
          </div>

          <!-- 特殊フィルター -->
          <div class="col-md-6">
            <label class="form-label">特殊フィルター</label>
            <div class="form-check-group">
              <div class="form-check">
                <input class="form-check-input" type="checkbox" name="is_overdue"
                       value="1" id="is_overdue"
                       {% if search_params.is_overdue %}checked{% endif %}>
                <label class="form-check-label" for="is_overdue">期限切れのみ</label>
              </div>
              <div class="form-check">
                <input class="form-check-input" type="checkbox" name="has_comments"
                       value="1" id="has_comments"
                       {% if search_params.has_comments %}checked{% endif %}>
                <label class="form-check-label" for="has_comments">コメントありのみ</label>
              </div>
              <div class="form-check">
                <input class="form-check-input" type="checkbox" name="has_due_date"
                       value="1" id="has_due_date"
                       {% if search_params.has_due_date %}checked{% endif %}>
                <label class="form-check-label" for="has_due_date">期限設定ありのみ</label>
              </div>
            </div>
          </div>

          <!-- ソート -->
          <div class="col-md-6">
            <label class="form-label">並び順</label>
            <select class="form-select" name="sort">
              {% for sort_key, sort_info in sort_options.items() %}
              <option value="{{ sort_key }}"
                      {% if search_params.sort == sort_key %}selected{% endif %}>
                {{ sort_info.icon }} {{ sort_info.label }}
              </option>
              {% endfor %}
            </select>
          </div>

          <!-- ボタン -->
          <div class="col-12">
            <button type="submit" class="btn btn-primary me-2">
              🔍 検索・適用
            </button>
            <a href="{{ url_for('task.advanced_list') }}" class="btn btn-outline-secondary me-2">
              リセット
            </a>
            <button type="button" class="btn btn-outline-info" onclick="saveSearchAsBookmark()">
              🔖 この検索を保存
            </button>
          </div>
        </form>
      </div>
    </div>
  </div>

  <!-- 検索結果サマリー -->
  {% if search_params.keyword or search_params.status or search_params.priority %}
  <div class="alert alert-info mb-4">
    <div class="d-flex justify-content-between align-items-center">
      <div>
        <strong>検索結果: {{ pagination.total }}件のタスクが見つかりました</strong>
        {% if search_params.keyword %}
          <span class="badge bg-primary ms-2">「{{ search_params.keyword }}」</span>
        {% endif %}
        {% for status in search_params.status %}
          <span class="badge bg-secondary ms-1">{{ status }}</span>
        {% endfor %}
        {% for priority in search_params.priority %}
          <span class="badge bg-warning ms-1">{{ priority }}</span>
        {% endfor %}
      </div>
      <a href="{{ url_for('task.advanced_list') }}" class="btn btn-sm btn-outline-secondary">
        ✕ 検索をクリア
      </a>
    </div>
  </div>
  {% endif %}

  <!-- タスク一覧表示エリア -->
  <div class="row">
    <div class="col-12">
      <!-- ビュー切り替えボタン -->
      <div class="btn-group mb-3" role="group">
        <input type="radio" class="btn-check" name="viewMode" id="cardView" checked>
        <label class="btn btn-outline-primary" for="cardView">📋 カード表示</label>

        <input type="radio" class="btn-check" name="viewMode" id="tableView">
        <label class="btn btn-outline-primary" for="tableView">📊 テーブル表示</label>

        <input type="radio" class="btn-check" name="viewMode" id="kanbanView">
        <label class="btn btn-outline-primary" for="kanbanView">📌 カンバン表示</label>
      </div>

      <!-- カード表示 -->
      <div id="cardViewContent">
        {% if tasks %}
        <div class="row">
          {% for task in tasks %}
          <div class="col-lg-6 col-xl-4 mb-4">
            <div class="card h-100 task-card" data-task-id="{{ task.id }}">
              <div class="card-body">
                <div class="d-flex justify-content-between align-items-start mb-2">
                  <h6 class="card-title mb-0">
                    <a href="{{ url_for('task.detail', task_id=task.id) }}"
                       class="text-decoration-none">
                      {{ task.title[:50] }}{% if task.title|length > 50 %}...{% endif %}
                    </a>
                  </h6>
                  <div class="dropdown">
                    <button class="btn btn-sm btn-outline-secondary dropdown-toggle"
                            type="button" data-bs-toggle="dropdown">
                      ⚙️
                    </button>
                    <ul class="dropdown-menu">
                      <li><a class="dropdown-item" href="{{ url_for('task.edit', task_id=task.id) }}">✏️ 編集</a></li>
                      <li><a class="dropdown-item" href="{{ url_for('task.detail', task_id=task.id) }}">👁️ 詳細</a></li>
                    </ul>
                  </div>
                </div>

                <div class="mb-2">
                  <span class="badge bg-{{ task.status.badge_color }}">{{ task.status.label }}</span>
                  <span class="badge bg-{{ task.priority.badge_color }}">{{ task.priority.label }}</span>
                </div>

                <p class="card-text small text-muted">
                  📁 {{ task.project.name }}
                  {% if task.assignee %}
                    • 👤 {{ task.assignee.name }}
                  {% endif %}
                </p>

                {% if task.due_at %}
                <p class="card-text small">
                  📅 期限: {{ task.due_at.strftime('%Y/%m/%d') }}
                  {% set days_left = (task.due_at.date() - today().date()).days %}
                  {% if days_left < 0 %}
                    <span class="text-danger">({{ abs(days_left) }}日遅れ)</span>
                  {% elif days_left == 0 %}
                    <span class="text-warning">(今日)</span>
                  {% elif days_left <= 3 %}
                    <span class="text-warning">(あと{{ days_left }}日)</span>
                  {% endif %}
                </p>
                {% endif %}
              </div>

              <div class="card-footer bg-transparent">
                <small class="text-muted">
                  更新: {{ task.updated_at.strftime('%m/%d %H:%M') }}
                  {% if task.time_spent_minutes %}
                    • ⏱️ {{ format_time(task.time_spent_minutes) }}
                  {% endif %}
                </small>
              </div>
            </div>
          </div>
          {% endfor %}
        </div>
        {% endif %}
      </div>

      <!-- テーブル表示 -->
      <div id="tableViewContent" style="display: none;">
        {% if tasks %}
        <div class="table-responsive">
          <table class="table table-hover">
            <thead>
              <tr>
                <th>タイトル</th>
                <th>ステータス</th>
                <th>優先度</th>
                <th>担当者</th>
                <th>期限</th>
                <th>作業時間</th>
                <th>アクション</th>
              </tr>
            </thead>
            <tbody>
              {% for task in tasks %}
              <tr data-task-id="{{ task.id }}">
                <td>
                  <a href="{{ url_for('task.detail', task_id=task.id) }}"
                     class="text-decoration-none">
                    {{ task.title }}
                  </a>
                  <br><small class="text-muted">{{ task.project.name }}</small>
                </td>
                <td>
                  <span class="badge bg-{{ task.status.badge_color }}">
                    {{ task.status.label }}
                  </span>
                </td>
                <td>
                  <span class="badge bg-{{ task.priority.badge_color }}">
                    {{ task.priority.label }}
                  </span>
                </td>
                <td>
                  {% if task.assignee %}
                    {{ task.assignee.name }}
                  {% else %}
                    <span class="text-muted">未割当</span>
                  {% endif %}
                </td>
                <td>
                  {% if task.due_at %}
                    {{ task.due_at.strftime('%Y/%m/%d') }}
                  {% else %}
                    <span class="text-muted">未設定</span>
                  {% endif %}
                </td>
                <td>
                  {% if task.time_spent_minutes %}
                    {{ format_time(task.time_spent_minutes) }}
                  {% else %}
                    <span class="text-muted">0分</span>
                  {% endif %}
                </td>
                <td>
                  <div class="btn-group btn-group-sm">
                    <a href="{{ url_for('task.edit', task_id=task.id) }}"
                       class="btn btn-outline-secondary">✏️</a>
                    <a href="{{ url_for('task.detail', task_id=task.id) }}"
                       class="btn btn-outline-primary">👁️</a>
                  </div>
                </td>
              </tr>
              {% endfor %}
            </tbody>
          </table>
        </div>
        {% endif %}
      </div>

      <!-- タスクが見つからない場合 -->
      {% if not tasks %}
      <div class="text-center py-5">
        <div class="text-muted mb-3">
          <i class="fas fa-search fa-3x"></i>
        </div>
        <h5 class="text-muted">検索条件に一致するタスクが見つかりませんでした</h5>
        <p class="text-muted">検索条件を変更するか、新しいタスクを作成してみてください。</p>
        <div class="mt-3">
          <a href="{{ url_for('task.advanced_list') }}" class="btn btn-outline-primary me-2">
            🔄 検索をリセット
          </a>
          <a href="{{ url_for('task.create') }}" class="btn btn-primary">
            ➕ 新しいタスクを作成
          </a>
        </div>
      </div>
      {% endif %}
    </div>
  </div>

  <!-- ページネーション -->
  {% if pagination.pages > 1 %}
  <nav class="mt-4">
    <ul class="pagination justify-content-center">
      {% if pagination.has_prev %}
      <li class="page-item">
        <a class="page-link"
           href="{{ url_for('task.advanced_list', page=pagination.prev_num, **request.args) }}">
          前へ
        </a>
      </li>
      {% endif %}

      {% for page_num in pagination.iter_pages() %}
        {% if page_num %}
          {% if page_num != pagination.page %}
          <li class="page-item">
            <a class="page-link"
               href="{{ url_for('task.advanced_list', page=page_num, **request.args) }}">
              {{ page_num }}
            </a>
          </li>
          {% else %}
          <li class="page-item active">
            <span class="page-link">{{ page_num }}</span>
          </li>
          {% endif %}
        {% else %}
        <li class="page-item disabled">
          <span class="page-link">…</span>
        </li>
        {% endif %}
      {% endfor %}

      {% if pagination.has_next %}
      <li class="page-item">
        <a class="page-link"
           href="{{ url_for('task.advanced_list', page=pagination.next_num, **request.args) }}">
          次へ
        </a>
      </li>
      {% endif %}
    </ul>
  </nav>
  {% endif %}
</div>

<!-- JavaScript -->
<script>
document.addEventListener('DOMContentLoaded', function() {
    // ビュー切り替え
    const cardView = document.getElementById('cardView');
    const tableView = document.getElementById('tableView');
    const cardContent = document.getElementById('cardViewContent');
    const tableContent = document.getElementById('tableViewContent');

    cardView.addEventListener('change', function() {
        if (this.checked) {
            cardContent.style.display = 'block';
            tableContent.style.display = 'none';
        }
    });

    tableView.addEventListener('change', function() {
        if (this.checked) {
            cardContent.style.display = 'none';
            tableContent.style.display = 'block';
        }
    });

    // 検索候補機能
    const searchInput = document.getElementById('searchKeyword');
    const suggestionsDiv = document.getElementById('searchSuggestions');

    searchInput.addEventListener('input', function() {
        const keyword = this.value.trim();
        if (keyword.length >= 2) {
            fetch(`{{ url_for('task.search_suggestions') }}?q=${encodeURIComponent(keyword)}`)
                .then(response => response.json())
                .then(data => {
                    showSuggestions(data.suggestions);
                });
        } else {
            hideSuggestions();
        }
    });

    function showSuggestions(suggestions) {
        if (suggestions.length === 0) {
            hideSuggestions();
            return;
        }

        suggestionsDiv.innerHTML = '';
        suggestions.forEach(suggestion => {
            const item = document.createElement('button');
            item.className = 'list-group-item list-group-item-action';
            item.textContent = suggestion;
            item.addEventListener('click', function() {
                searchInput.value = suggestion;
                hideSuggestions();
            });
            suggestionsDiv.appendChild(item);
        });

        suggestionsDiv.style.display = 'block';
    }

    function hideSuggestions() {
        suggestionsDiv.style.display = 'none';
    }

    // 検索クリア
    window.clearSearch = function() {
        searchInput.value = '';
        hideSuggestions();
    };

    // 検索保存
    window.saveSearchAsBookmark = function() {
        const params = new URLSearchParams(window.location.search);
        const bookmark = {
            name: prompt('検索条件の名前を入力してください：'),
            url: window.location.href
        };

        if (bookmark.name) {
            // ローカルストレージに保存
            let bookmarks = JSON.parse(localStorage.getItem('searchBookmarks') || '[]');
            bookmarks.push(bookmark);
            localStorage.setItem('searchBookmarks', JSON.stringify(bookmarks));

            alert('検索条件を保存しました！');
        }
    };
});
</script>
{% endblock %}
```

---

## ポイント解説

### 1. 多層的なソート機能

**複合ソート**: 期限 + 優先度、ステータス + 期限など、複数の条件を組み合わせた賢いソート。

**ユーザビリティ**: アイコン付きのソート選択肢で、直感的に理解できる並び順を提供。

### 2. 高度な検索機能

**複合検索**: 複数の条件を同時に指定して、ピンポイントで目的のタスクを発見。

**リアルタイム候補**: 入力中に検索候補を表示し、効率的な検索をサポート。

### 3. ユーザビリティの向上

**ビュー切り替え**: カード表示、テーブル表示、カンバン表示で、用途に応じた最適な表示。

**検索保存**: よく使う検索条件をブックマークとして保存可能。

---

## 動作確認

### 1. ソート機能の確認

1. 各種ソート条件を選択して並び順が正しく変わることを確認
2. 複合ソート（期限 + 優先度など）が正しく動作することを確認

### 2. 検索機能の確認

1. キーワード検索で部分一致検索が動作することを確認
2. 複数条件の組み合わせ検索が正しく機能することを確認
3. 検索候補機能が適切に表示されることを確認

---

## 今日の成果

🎉 **情報整理のマスターシステムが完成！**

**完成した機能**:

- 10 種類以上のソートオプション
- 複合検索機能
- リアルタイム検索候補
- 複数の表示形式切り替え

**実用性**: ★★★★★ - 大量のデータを効率的に管理する必須機能

**明日への期待**: Day 28 では最終的なデザイン調整を行い、美しく使いやすいアプリケーションに仕上げます！

---

## まとめ

- 多層的なソート機能で情報整理が効率化された
- 高度な検索機能で必要な情報を瞬時に発見できるようになった
- 複数の表示形式で用途に応じた最適な表示が可能になった
- ユーザビリティを重視した設計でストレスフリーな操作を実現した

**情報管理の革命**: 大量のタスクの中から必要な情報を瞬時に見つけ出し、効率的に整理できる強力なシステムが完成しました！
