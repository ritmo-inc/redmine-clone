# Day 26: 🏃‍♂️ 「自分専用！」マイページ機能

---

## 今日のゴール

自分のタスクだけを表示する個人ダッシュボード（マイページ）を完成させ、「自分専用の管理画面ができる」という特別感を味わえる機能を作る

---

## なぜこれを学ぶのか？

大きなプロジェクトでは多くのタスクが飛び交います。その中から「自分に関係するもの」だけをフィルタリングして表示することで、集中すべき作業が明確になり、生産性が向上します。

**例え話**: 会社の全部署のメールではなく、「自分宛て」のメールだけを表示するメールフィルターのように、自分に関連する情報だけを見ることで、効率的に作業できます。

---

## 実装内容

### 1. マイページダッシュボードの作成

```html
<!-- app/templates/my/dashboard.html -->
{% extends "base.html" %} {% block title %}🏃‍♂️ マイページ - {{ current_user.name
}}{% endblock %} {% block content %}
<div class="container py-4">
  <!-- ヘッダー -->
  <div class="row mb-4">
    <div class="col-12">
      <div class="d-flex justify-content-between align-items-center">
        <div>
          <h1>🏃‍♂️ マイページ</h1>
          <p class="text-muted mb-0">
            {{ current_user.name }}さん、お疲れさまです！
          </p>
        </div>
        <div>
          <div class="btn-group">
            <a href="{{ url_for('task.create') }}" class="btn btn-primary">
              ➕ 新しいタスク
            </a>
            <a
              href="{{ url_for('my.settings') }}"
              class="btn btn-outline-secondary"
            >
              ⚙️ 設定
            </a>
          </div>
        </div>
      </div>
    </div>
  </div>

  <!-- 統計カード -->
  <div class="row mb-4">
    <div class="col-md-3 mb-3">
      <div class="card bg-primary text-white h-100">
        <div class="card-body d-flex align-items-center">
          <div class="flex-grow-1">
            <h3 class="mb-0">{{ stats.total_tasks }}</h3>
            <small>総タスク数</small>
          </div>
          <div class="ms-3">
            <i class="fas fa-tasks fa-2x"></i>
          </div>
        </div>
      </div>
    </div>

    <div class="col-md-3 mb-3">
      <div class="card bg-warning text-dark h-100">
        <div class="card-body d-flex align-items-center">
          <div class="flex-grow-1">
            <h3 class="mb-0">{{ stats.active_tasks }}</h3>
            <small>進行中タスク</small>
          </div>
          <div class="ms-3">
            <i class="fas fa-play-circle fa-2x"></i>
          </div>
        </div>
      </div>
    </div>

    <div class="col-md-3 mb-3">
      <div class="card bg-success text-white h-100">
        <div class="card-body d-flex align-items-center">
          <div class="flex-grow-1">
            <h3 class="mb-0">{{ stats.completed_tasks }}</h3>
            <small>完了タスク</small>
          </div>
          <div class="ms-3">
            <i class="fas fa-check-circle fa-2x"></i>
          </div>
        </div>
      </div>
    </div>

    <div class="col-md-3 mb-3">
      <div class="card bg-info text-white h-100">
        <div class="card-body d-flex align-items-center">
          <div class="flex-grow-1">
            <h3 class="mb-0">{{ stats.total_hours }}</h3>
            <small>総作業時間</small>
          </div>
          <div class="ms-3">
            <i class="fas fa-clock fa-2x"></i>
          </div>
        </div>
      </div>
    </div>
  </div>

  <div class="row">
    <!-- 左カラム -->
    <div class="col-lg-8">
      <!-- 今日のタスク -->
      <div class="card mb-4">
        <div class="card-header">
          <div class="d-flex justify-content-between align-items-center">
            <h5 class="mb-0">📅 今日のタスク</h5>
            <span class="badge bg-primary">{{ today_tasks|length }}件</span>
          </div>
        </div>
        <div class="card-body">
          {% if today_tasks %} {% for task in today_tasks %}
          <div
            class="d-flex align-items-center justify-content-between border-bottom py-3 {% if loop.last %}border-0{% endif %}"
          >
            <div class="flex-grow-1">
              <div class="d-flex align-items-center mb-1">
                <span class="badge bg-{{ task.priority.badge_color }} me-2">
                  {{ task.priority.label }}
                </span>
                <h6 class="mb-0">
                  <a
                    href="{{ url_for('task.detail', task_id=task.id) }}"
                    class="text-decoration-none"
                  >
                    {{ task.title }}
                  </a>
                </h6>
              </div>
              <small class="text-muted">
                📁 {{ task.project.name }} {% if task.due_at %} • ⏰ {{
                task.due_at.strftime('%H:%M') }}まで {% endif %}
              </small>
            </div>

            <div class="d-flex align-items-center">
              <span class="badge bg-{{ task.status.badge_color }} me-2">
                {{ task.status.label }}
              </span>

              {% if task.status != TaskStatus.COMPLETED %}
              <form
                method="POST"
                action="{{ url_for('task.change_status', task_id=task.id) }}"
                class="d-inline"
              >
                <input
                  type="hidden"
                  name="new_status"
                  value="{{ TaskStatus.COMPLETED.value }}"
                />
                <button
                  type="submit"
                  class="btn btn-sm btn-outline-success"
                  title="完了にする"
                >
                  ✅
                </button>
              </form>
              {% endif %}
            </div>
          </div>
          {% endfor %} {% else %}
          <div class="text-center py-4">
            <div class="text-muted mb-3">
              <i class="fas fa-calendar-check fa-3x"></i>
            </div>
            <h6 class="text-muted">今日のタスクはありません</h6>
            <p class="text-muted">
              お疲れさまです！余裕がある時は明日以降のタスクを確認してみましょう。
            </p>
          </div>
          {% endif %}
        </div>
      </div>

      <!-- 進行中のタスク -->
      <div class="card mb-4">
        <div class="card-header">
          <div class="d-flex justify-content-between align-items-center">
            <h5 class="mb-0">🔄 進行中のタスク</h5>
            <span class="badge bg-warning text-dark"
              >{{ active_tasks|length }}件</span
            >
          </div>
        </div>
        <div class="card-body">
          {% if active_tasks %} {% for task in active_tasks %}
          <div class="card border-start border-warning border-4 mb-3">
            <div class="card-body">
              <div class="d-flex justify-content-between align-items-start">
                <div class="flex-grow-1">
                  <h6 class="card-title">
                    <a
                      href="{{ url_for('task.detail', task_id=task.id) }}"
                      class="text-decoration-none"
                    >
                      {{ task.title }}
                    </a>
                  </h6>
                  <p class="card-text">
                    <small class="text-muted">
                      📁 {{ task.project.name }} {% if task.due_at %} • 期限: {{
                      task.due_at.strftime('%Y年%m月%d日') }} {% set days_left =
                      (task.due_at.date() - today().date()).days %} {% if
                      days_left < 0 %}
                      <span class="text-danger"
                        >（{{ abs(days_left) }}日遅れ）</span
                      >
                      {% elif days_left == 0 %}
                      <span class="text-warning">（今日が期限）</span>
                      {% elif days_left <= 3 %}
                      <span class="text-warning"
                        >（あと{{ days_left }}日）</span
                      >
                      {% else %}
                      <span class="text-muted">（あと{{ days_left }}日）</span>
                      {% endif %} {% endif %}
                    </small>
                  </p>

                  <!-- 進捗バー -->
                  {% if task.estimated_hours and task.time_spent_minutes %} {%
                  set progress = (task.time_spent_minutes / 60 /
                  task.estimated_hours * 100) %}
                  <div class="progress mb-2" style="height: 6px;">
                    <div
                      class="progress-bar"
                      style="width: {{ progress|min(100) }}%"
                    ></div>
                  </div>
                  <small class="text-muted">
                    作業時間: {{ format_time(task.time_spent_minutes) }} / {{
                    task.estimated_hours }}時間
                  </small>
                  {% endif %}
                </div>

                <div class="text-end">
                  <span class="badge bg-{{ task.priority.badge_color }}">
                    {{ task.priority.label }}
                  </span>
                  <div class="mt-2">
                    <form
                      method="POST"
                      action="{{ url_for('task.change_status', task_id=task.id) }}"
                      class="d-inline"
                    >
                      <input
                        type="hidden"
                        name="new_status"
                        value="{{ TaskStatus.COMPLETED.value }}"
                      />
                      <button type="submit" class="btn btn-sm btn-success">
                        ✅ 完了
                      </button>
                    </form>
                  </div>
                </div>
              </div>
            </div>
          </div>
          {% endfor %}

          <div class="text-center">
            <a
              href="{{ url_for('my.tasks', status='in_progress') }}"
              class="btn btn-outline-primary"
            >
              すべての進行中タスクを見る
            </a>
          </div>
          {% else %}
          <div class="text-center py-4">
            <div class="text-muted mb-3">
              <i class="fas fa-pause-circle fa-3x"></i>
            </div>
            <h6 class="text-muted">進行中のタスクはありません</h6>
            <p class="text-muted">
              新しいタスクを開始するか、未着手のタスクを確認してみましょう。
            </p>
          </div>
          {% endif %}
        </div>
      </div>
    </div>

    <!-- 右カラム -->
    <div class="col-lg-4">
      <!-- 期限が近いタスク -->
      <div class="card mb-4">
        <div class="card-header">
          <h6 class="mb-0">⚠️ 期限が近いタスク</h6>
        </div>
        <div class="card-body">
          {% if upcoming_tasks %} {% for task in upcoming_tasks %}
          <div class="d-flex align-items-center justify-content-between mb-3">
            <div class="flex-grow-1">
              <h6 class="mb-1 small">
                <a
                  href="{{ url_for('task.detail', task_id=task.id) }}"
                  class="text-decoration-none"
                >
                  {{ task.title[:25] }}...
                </a>
              </h6>
              <small class="text-danger">
                {{ task.due_at.strftime('%m/%d') }} {% set days_left =
                (task.due_at.date() - today().date()).days %} {% if days_left <
                0 %} ({{ abs(days_left) }}日遅れ) {% elif days_left == 0 %}
                (今日) {% else %} (あと{{ days_left }}日) {% endif %}
              </small>
            </div>
            <span class="badge bg-{{ task.status.badge_color }} small">
              {{ task.status.label }}
            </span>
          </div>
          {% endfor %} {% else %}
          <p class="text-muted small text-center">
            期限が近いタスクはありません
          </p>
          {% endif %}
        </div>
      </div>

      <!-- 最近完了したタスク -->
      <div class="card mb-4">
        <div class="card-header">
          <h6 class="mb-0">🎉 最近完了したタスク</h6>
        </div>
        <div class="card-body">
          {% if recent_completed %} {% for task in recent_completed %}
          <div class="d-flex align-items-center mb-3">
            <div class="me-2">
              <i class="fas fa-check-circle text-success"></i>
            </div>
            <div class="flex-grow-1">
              <h6 class="mb-1 small">{{ task.title[:25] }}...</h6>
              <small class="text-muted">
                {{ task.completed_at.strftime('%m/%d') }}完了
              </small>
            </div>
          </div>
          {% endfor %} {% else %}
          <p class="text-muted small text-center">
            最近完了したタスクはありません
          </p>
          {% endif %}
        </div>
      </div>

      <!-- クイックアクション -->
      <div class="card">
        <div class="card-header">
          <h6 class="mb-0">⚡ クイックアクション</h6>
        </div>
        <div class="card-body">
          <div class="d-grid gap-2">
            <a
              href="{{ url_for('task.create') }}"
              class="btn btn-primary btn-sm"
            >
              ➕ 新しいタスクを作成
            </a>
            <a
              href="{{ url_for('my.tasks') }}"
              class="btn btn-outline-primary btn-sm"
            >
              📋 すべてのタスクを見る
            </a>
            <a
              href="{{ url_for('my.projects') }}"
              class="btn btn-outline-info btn-sm"
            >
              📁 参加中のプロジェクト
            </a>
            <a
              href="{{ url_for('my.time_tracking') }}"
              class="btn btn-outline-success btn-sm"
            >
              ⏱️ 作業時間を記録
            </a>
          </div>
        </div>
      </div>
    </div>
  </div>
</div>
{% endblock %}
```

### 2. マイページルートの実装

```python
# app/routes/my.py
"""
Day 26: マイページ機能

【初心者向け解説】
ログインユーザー専用のダッシュボードと個人向け機能を提供します。
"""

from datetime import datetime, timedelta
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from sqlalchemy import and_, or_

from app import db
from app.models.task import Task, TaskStatus, TaskPriority
from app.models.project import Project
from app.models.user import User

my_bp = Blueprint('my', __name__, url_prefix='/my')


@my_bp.route('/')
@my_bp.route('/dashboard')
@login_required
def dashboard():
    """
    マイページダッシュボード
    """
    today = datetime.now().date()

    # 基本統計の取得
    user_tasks = Task.query.filter_by(assignee_id=current_user.id)

    stats = {
        'total_tasks': user_tasks.count(),
        'active_tasks': user_tasks.filter(
            Task.status.in_([TaskStatus.PENDING, TaskStatus.IN_PROGRESS])
        ).count(),
        'completed_tasks': user_tasks.filter_by(status=TaskStatus.COMPLETED).count(),
        'total_hours': calculate_total_work_hours(current_user.id)
    }

    # 今日のタスク（期限が今日のもの）
    today_tasks = user_tasks.filter(
        and_(
            Task.due_at >= today,
            Task.due_at < today + timedelta(days=1),
            Task.status != TaskStatus.COMPLETED
        )
    ).order_by(Task.priority.desc(), Task.due_at).limit(10).all()

    # 進行中のタスク
    active_tasks = user_tasks.filter_by(status=TaskStatus.IN_PROGRESS)\
        .order_by(Task.priority.desc(), Task.due_at.asc())\
        .limit(5).all()

    # 期限が近いタスク（7日以内）
    upcoming_tasks = user_tasks.filter(
        and_(
            Task.due_at.between(today, today + timedelta(days=7)),
            Task.status != TaskStatus.COMPLETED
        )
    ).order_by(Task.due_at).limit(5).all()

    # 最近完了したタスク（過去7日以内）
    recent_completed = user_tasks.filter(
        and_(
            Task.status == TaskStatus.COMPLETED,
            Task.completed_at >= datetime.now() - timedelta(days=7)
        )
    ).order_by(Task.completed_at.desc()).limit(5).all()

    return render_template(
        'my/dashboard.html',
        stats=stats,
        today_tasks=today_tasks,
        active_tasks=active_tasks,
        upcoming_tasks=upcoming_tasks,
        recent_completed=recent_completed
    )


@my_bp.route('/tasks')
@login_required
def tasks():
    """
    自分のタスク一覧ページ
    """
    page = request.args.get('page', 1, type=int)
    status = request.args.get('status', '')
    priority = request.args.get('priority', '')
    project_id = request.args.get('project_id', type=int)

    # ベースクエリ
    query = Task.query.filter_by(assignee_id=current_user.id)

    # フィルター適用
    if status:
        if status == 'active':
            query = query.filter(Task.status.in_([TaskStatus.PENDING, TaskStatus.IN_PROGRESS]))
        elif status == 'completed':
            query = query.filter_by(status=TaskStatus.COMPLETED)
        else:
            try:
                status_enum = TaskStatus(status)
                query = query.filter_by(status=status_enum)
            except ValueError:
                pass

    if priority:
        try:
            priority_enum = TaskPriority(priority)
            query = query.filter_by(priority=priority_enum)
        except ValueError:
            pass

    if project_id:
        query = query.filter_by(project_id=project_id)

    # ソート
    sort_by = request.args.get('sort', 'due_date')
    if sort_by == 'priority':
        query = query.order_by(Task.priority.desc(), Task.due_at.asc())
    elif sort_by == 'created':
        query = query.order_by(Task.created_at.desc())
    elif sort_by == 'updated':
        query = query.order_by(Task.updated_at.desc())
    else:  # due_date
        query = query.order_by(Task.due_at.asc(), Task.priority.desc())

    # ページネーション
    pagination = query.paginate(
        page=page,
        per_page=20,
        error_out=False
    )
    tasks = pagination.items

    # 参加プロジェクト一覧（フィルター用）
    user_projects = Project.query.filter(
        or_(
            Project.created_by == current_user.id,
            Project.members.any(id=current_user.id)
        )
    ).all()

    return render_template(
        'my/tasks.html',
        tasks=tasks,
        pagination=pagination,
        user_projects=user_projects,
        filters={
            'status': status,
            'priority': priority,
            'project_id': project_id,
            'sort': sort_by
        }
    )


@my_bp.route('/projects')
@login_required
def projects():
    """
    参加中のプロジェクト一覧
    """
    # 作成したプロジェクト
    owned_projects = Project.query.filter_by(created_by=current_user.id)\
        .order_by(Project.updated_at.desc()).all()

    # メンバーとして参加しているプロジェクト
    member_projects = Project.query.filter(
        Project.members.any(id=current_user.id)
    ).order_by(Project.updated_at.desc()).all()

    # 各プロジェクトの統計情報を追加
    all_projects = owned_projects + member_projects
    for project in all_projects:
        project.my_tasks_count = Task.query.filter_by(
            project_id=project.id,
            assignee_id=current_user.id
        ).count()

        project.my_completed_tasks = Task.query.filter_by(
            project_id=project.id,
            assignee_id=current_user.id,
            status=TaskStatus.COMPLETED
        ).count()

    return render_template(
        'my/projects.html',
        owned_projects=owned_projects,
        member_projects=member_projects
    )


@my_bp.route('/settings')
@login_required
def settings():
    """
    個人設定ページ
    """
    return render_template('my/settings.html')


def calculate_total_work_hours(user_id):
    """ユーザーの総作業時間を計算"""
    tasks = Task.query.filter_by(assignee_id=user_id).all()
    total_minutes = sum(task.time_spent_minutes or 0 for task in tasks)
    return f"{total_minutes // 60}h{total_minutes % 60}m" if total_minutes > 0 else "0h"


# テンプレート関数として登録
@my_bp.app_template_global()
def today():
    """今日の日付を取得"""
    return datetime.now()
```

### 3. 自分のタスク一覧ページ

```html
<!-- app/templates/my/tasks.html -->
{% extends "base.html" %}
{% block title %}📋 自分のタスク一覧{% endblock %}

{% block content %}
<div class="container py-4">
  <!-- ヘッダー -->
  <div class="d-flex justify-content-between align-items-center mb-4">
    <h1>📋 自分のタスク一覧</h1>
    <a href="{{ url_for('my.dashboard') }}" class="btn btn-outline-secondary">
      🏠 マイページに戻る
    </a>
  </div>

  <!-- フィルター -->
  <div class="card mb-4">
    <div class="card-body">
      <form method="GET" class="row g-3">
        <div class="col-md-3">
          <label class="form-label">ステータス</label>
          <select class="form-select" name="status">
            <option value="">すべて</option>
            <option value="active" {% if filters.status == 'active' %}selected{% endif %}>
              進行中（未着手・進行中）
            </option>
            <option value="pending" {% if filters.status == 'pending' %}selected{% endif %}>
              未着手
            </option>
            <option value="in_progress" {% if filters.status == 'in_progress' %}selected{% endif %}>
              進行中
            </option>
            <option value="completed" {% if filters.status == 'completed' %}selected{% endif %}>
              完了
            </option>
          </select>
        </div>

        <div class="col-md-3">
          <label class="form-label">優先度</label>
          <select class="form-select" name="priority">
            <option value="">すべて</option>
            <option value="high" {% if filters.priority == 'high' %}selected{% endif %}>
              高
            </option>
            <option value="medium" {% if filters.priority == 'medium' %}selected{% endif %}>
              中
            </option>
            <option value="low" {% if filters.priority == 'low' %}selected{% endif %}>
              低
            </option>
          </select>
        </div>

        <div class="col-md-3">
          <label class="form-label">プロジェクト</label>
          <select class="form-select" name="project_id">
            <option value="">すべて</option>
            {% for project in user_projects %}
            <option value="{{ project.id }}"
                    {% if filters.project_id == project.id %}selected{% endif %}>
              {{ project.name }}
            </option>
            {% endfor %}
          </select>
        </div>

        <div class="col-md-3">
          <label class="form-label">ソート順</label>
          <select class="form-select" name="sort">
            <option value="due_date" {% if filters.sort == 'due_date' %}selected{% endif %}>
              期限順
            </option>
            <option value="priority" {% if filters.sort == 'priority' %}selected{% endif %}>
              優先度順
            </option>
            <option value="updated" {% if filters.sort == 'updated' %}selected{% endif %}>
              更新日順
            </option>
            <option value="created" {% if filters.sort == 'created' %}selected{% endif %}>
              作成日順
            </option>
          </select>
        </div>

        <div class="col-12">
          <button type="submit" class="btn btn-primary me-2">
            🔍 フィルターを適用
          </button>
          <a href="{{ url_for('my.tasks') }}" class="btn btn-outline-secondary">
            リセット
          </a>
        </div>
      </form>
    </div>
  </div>

  <!-- タスク一覧 -->
  {% if tasks %}
  <div class="row">
    {% for task in tasks %}
    <div class="col-lg-6 mb-4">
      <div class="card h-100 {% if task.status == TaskStatus.COMPLETED %}border-success{% elif task.due_at and task.due_at.date() <= today().date() and task.status != TaskStatus.COMPLETED %}border-danger{% endif %}">
        <div class="card-body">
          <div class="d-flex justify-content-between align-items-start mb-2">
            <h6 class="card-title mb-0">
              <a href="{{ url_for('task.detail', task_id=task.id) }}"
                 class="text-decoration-none">
                {{ task.title }}
              </a>
            </h6>
            <div>
              <span class="badge bg-{{ task.priority.badge_color }}">
                {{ task.priority.label }}
              </span>
            </div>
          </div>

          <p class="card-text">
            <small class="text-muted">
              📁 {{ task.project.name }}
            </small>
          </p>

          {% if task.description %}
          <p class="card-text small text-muted">
            {{ task.description[:100] }}...
          </p>
          {% endif %}

          <div class="d-flex justify-content-between align-items-center">
            <div>
              <span class="badge bg-{{ task.status.badge_color }}">
                {{ task.status.label }}
              </span>
              {% if task.due_at %}
                {% set days_left = (task.due_at.date() - today().date()).days %}
                {% if days_left < 0 %}
                  <span class="badge bg-danger">期限切れ</span>
                {% elif days_left == 0 %}
                  <span class="badge bg-warning">今日まで</span>
                {% elif days_left <= 3 %}
                  <span class="badge bg-warning">期限間近</span>
                {% endif %}
              {% endif %}
            </div>

            <div>
              {% if task.due_at %}
                <small class="text-muted">
                  📅 {{ task.due_at.strftime('%m/%d') }}
                </small>
              {% endif %}
            </div>
          </div>
        </div>

        <div class="card-footer bg-transparent">
          <div class="d-flex justify-content-between align-items-center">
            <small class="text-muted">
              更新: {{ task.updated_at.strftime('%m/%d %H:%M') }}
            </small>

            {% if task.status != TaskStatus.COMPLETED %}
            <form method="POST"
                  action="{{ url_for('task.change_status', task_id=task.id) }}"
                  class="d-inline">
              <input type="hidden" name="new_status" value="{{ TaskStatus.COMPLETED.value }}">
              <button type="submit" class="btn btn-sm btn-success">
                ✅ 完了
              </button>
            </form>
            {% endif %}
          </div>
        </div>
      </div>
    </div>
    {% endfor %}
  </div>

  <!-- ページネーション -->
  {% if pagination.pages > 1 %}
  <nav class="mt-4">
    <ul class="pagination justify-content-center">
      {% if pagination.has_prev %}
      <li class="page-item">
        <a class="page-link"
           href="{{ url_for('my.tasks', page=pagination.prev_num, **request.args) }}">
          前へ
        </a>
      </li>
      {% endif %}

      {% for page_num in pagination.iter_pages() %}
        {% if page_num %}
          {% if page_num != pagination.page %}
          <li class="page-item">
            <a class="page-link"
               href="{{ url_for('my.tasks', page=page_num, **request.args) }}">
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
           href="{{ url_for('my.tasks', page=pagination.next_num, **request.args) }}">
          次へ
        </a>
      </li>
      {% endif %}
    </ul>
  </nav>
  {% endif %}

  {% else %}
  <div class="text-center py-5">
    <div class="text-muted mb-3">
      <i class="fas fa-tasks fa-3x"></i>
    </div>
    <h5 class="text-muted">条件に一致するタスクがありません</h5>
    <p class="text-muted">フィルターを変更するか、新しいタスクを作成してみましょう。</p>
    <a href="{{ url_for('task.create') }}" class="btn btn-primary">
      ➕ 新しいタスクを作成
    </a>
  </div>
  {% endif %}
</div>
{% endblock %}
```

---

## ポイント解説

### 1. 個人専用ダッシュボードの価値

**情報の集約**: 自分に関連するすべての情報が一箇所に集約され、効率的に把握可能。

**優先度の明確化**: 今日のタスク、期限が近いタスクが上位に表示され、何から手をつけるべきかが明確。

### 2. ユーザビリティの向上

**直感的なナビゲーション**: マイページから関連する全ての機能にアクセス可能。

**視覚的な情報整理**: 色分けやアイコンで情報を視覚的に整理し、一目で状況を把握。

### 3. 生産性の向上

**フィルタリング機能**: 状況に応じて必要な情報だけを表示し、集中力を維持。

**クイックアクション**: よく使う操作をワンクリックで実行可能。

---

## 動作確認

### 1. ダッシュボードの表示確認

1. `/my/` にアクセスして個人ダッシュボードが表示されることを確認
2. 統計情報が正しく計算されていることを確認
3. 今日のタスク、進行中のタスクが適切に表示されることを確認

### 2. フィルター機能の確認

1. タスク一覧でステータス、優先度、プロジェクトでフィルタリング
2. ソート機能が正しく動作することを確認

---

## 今日の成果

🎉 **個人専用の管理画面が完成！**

**完成した機能**:

- 個人ダッシュボード
- 自分のタスク一覧（フィルター・ソート付き）
- 統計情報とクイックアクション
- 期限管理と優先度表示

**実用性**: ★★★★★ - 日常的なタスク管理に必須の個人向け機能

**明日への期待**: Day 27 では並び替え機能を強化して、情報整理がさらに効率的になります！

---

## まとめ

- 個人専用のダッシュボードで作業効率が向上した
- フィルター・ソート機能で必要な情報を素早く発見できるようになった
- 視覚的な情報整理でタスクの優先度が明確になった
- ユーザー中心の設計でアプリケーションの価値が向上した

**パーソナライゼーション**: 自分専用の管理画面により、より快適で効率的な作業環境を実現しました！
