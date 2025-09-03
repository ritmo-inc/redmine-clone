---
marp: true
theme: default
class:
  - lead
  - invert

style: |
  .dashboard-hero {
    background: linear-gradient(135deg, #10b981 0%, #059669 100%);
    color: white;
    padding: 30px;
    border-radius: 15px;
    margin: 20px 0;
    text-align: center;
    box-shadow: 0 8px 32px rgba(16, 185, 129, 0.3);
  }
  .feature-card {
    background: linear-gradient(135deg, #1e293b 0%, #334155 100%);
    border: 2px solid #10b981;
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
  .stats {
    background: linear-gradient(135deg, #8b5cf6 0%, #a855f7 100%);
    color: white;
    padding: 20px;
    border-radius: 10px;
    margin: 15px 0;
  }
---

# Day 6: 🏠 基本ダッシュボード

<div class="dashboard-hero">
  <h2>📈 情報の集約とビジュアライゼーション</h2>
  <p>ユーザーが一目で状況を把握できるダッシュボードを作ろう</p>
</div>

---

### 🎯 今日の学習目標

この1日の学習を完了すると、以下のスキルが身につきます：

| 学習目標 | 実務での活用場面 | 習得レベル |
|---------|---------------|----------|
| **集計クエリ活用** | データ分析・レポート機能 | ✅ GROUP BY、COUNTを使った統計取得 |
| **ダッシュボード設計** | 経営ダッシュボード・管理画面 | ✅ 情報を整理して一覧表示できる |
| **統計カード作成** | KPI表示・メトリクス表示 | ✅ 重要指標を視覚的に表現できる |
| **進捗バー実装** | プロジェクト進捗・完了率表示 | ✅ 動的な進捗表示が作れる |
| **条件分岐表示** | 状況に応じたUI切り替え | ✅ データ量に応じた画面制御 |
| **チャート連携基礎** | グラフ・可視化ライブラリ統合 | ✅ Chart.jsなど外部ライブラリと連携 |

### 💼 実務での価値

**なぜダッシュボードを学ぶのか？**
- **経営判断**に必要な情報の集約・可視化スキル
- **ユーザビリティ向上**（一画面で全体を把握）の設計手法
- **データドリブン**な意思決定を支援するUI設計
- **BIツール**や管理システムの基本パターンを習得

---

padding: 1rem;
}
section {
background: linear-gradient(135deg, #1e1e2e 0%, #313244 100%);
}
h1, h2, h3 {
color: #cba6f7;
}
.feature-card {
background: #313244;
border: 2px solid #45475a;
border-radius: 1rem;
padding: 1.5rem;
margin: 1rem 0;
}
.success {
color: #a6e3a1;
}
.warning {
color: #f9e2af;
}
.danger {
color: #f38ba8;
}
.info {
color: #89b4fa;
}
.dashboard-grid {
display: grid;
grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
gap: 1rem;
margin: 1rem 0;
}
.metric-card {
background: #45475a;
padding: 1rem;
border-radius: 0.5rem;
text-align: center;
}

---

## 今日のゴール 🎯

**全体概要を表示するダッシュボードを作成し、タスクの総数・完了数・進捗率を一目で確認できるシステムを作る**

<div class="highlight">
データに基づいた意思決定ができる、見やすく分かりやすいダッシュボードの実現
</div>

---

## なぜこれを学ぶのか？ 🤔

これまでに作成・編集・削除ができるようになりましたが、**全体の状況**を把握するには個別のタスクを見るだけでは不十分です。

<div class="columns">

**ダッシュボードの価値**

- 📊 一目で全体状況を把握
- 🎯 進捗の可視化
- 📈 モチベーション向上
- ⚡ 素早い意思決定

**今日実現すること**

- 📋 タスク統計の表示
- 📊 進捗率の可視化
- 🔥 優先度別の分析
- 📅 期限管理の概要

</div>

---

## 実装内容 🛠️

### 📊 Day 6 実装ステップ一覧

| カテゴリ | 内容 | 所要時間 |
|---------|------|----------|
| **ルート作成** | ダッシュボード用Blueprint | 30分 |
| **統計取得** | タスク統計情報の集計 | 40分 |
| **テンプレート** | ダッシュボード画面作成 | 45分 |
| **グラフ表示** | Chart.jsでの可視化 | 35分 |
| **ウィジェット** | 情報カードの作成 | 30分 |
| **合計** | - | **約180分** |

### 📈 ダッシュボードで表示する統計情報

| 統計項目 | 内容 | 表示形式 |
|---------|------|----------|
| **基本統計** | 総タスク数、完了数、進行中、未着手 | 数値カード |
| **完了率** | 完了タスク ÷ 総タスク × 100 | 円グラフ |
| **優先度別** | 高・中・低の内訳 | 棒グラフ |
| **期限管理** | 期限切れ、今日、今週 | アラート表示 |
| **最近のタスク** | 直近5件の作成タスク | リスト表示 |
| **今日のタスク** | 本日期限のタスク | 強調表示 |

### 1. ダッシュボードルートの作成

<div class="code-block">

```python
# app/routes/dashboard.py（新規作成）
from flask import Blueprint, render_template
from flask_login import login_required, current_user
from sqlalchemy import func
from datetime import datetime, timedelta

from app import db
from app.models.task import Task, TaskStatus, TaskPriority

dashboard_bp = Blueprint('dashboard', __name__)

@dashboard_bp.route('/dashboard')
@login_required
def index():
    """ダッシュボード表示"""

    # 基本統計の取得
    stats = get_basic_stats()

    # 優先度別統計
    priority_stats = get_priority_stats()

    # 期限関連統計
    deadline_stats = get_deadline_stats()

    # 最近のタスク
    recent_tasks = get_recent_tasks()

    # 今日のタスク
    today_tasks = get_today_tasks()

    return render_template('dashboard/index.html',
                         title='ダッシュボード',
                         stats=stats,
                         priority_stats=priority_stats,
                         deadline_stats=deadline_stats,
                         recent_tasks=recent_tasks,
                         today_tasks=today_tasks)

def get_basic_stats():
    """基本統計情報を取得"""
    user_id = current_user.id

    # 総タスク数
    total_tasks = Task.query.filter_by(created_by=user_id).count()

    # 完了タスク数
    completed_tasks = Task.query.filter_by(
        created_by=user_id,
        status=TaskStatus.COMPLETED
    ).count()

    # 進行中タスク数
    in_progress_tasks = Task.query.filter_by(
        created_by=user_id,
        status=TaskStatus.IN_PROGRESS
    ).count()

    # 未着手タスク数
    todo_tasks = Task.query.filter_by(
        created_by=user_id,
        status=TaskStatus.TODO
    ).count()

    # 完了率
    completion_rate = (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0

    return {
        'total_tasks': total_tasks,
        'completed_tasks': completed_tasks,
        'in_progress_tasks': in_progress_tasks,
        'todo_tasks': todo_tasks,
        'completion_rate': round(completion_rate, 1)
    }

def get_priority_stats():
    """優先度別統計を取得"""
    user_id = current_user.id

    priority_data = db.session.query(
        Task.priority,
        func.count(Task.id).label('count')
    ).filter_by(created_by=user_id).group_by(Task.priority).all()

    # デフォルト値設定
    priority_stats = {
        TaskPriority.HIGH.value: 0,
        TaskPriority.MEDIUM.value: 0,
        TaskPriority.LOW.value: 0
    }

    # 実データで更新
    for priority, count in priority_data:
        priority_stats[priority] = count

    return priority_stats

def get_deadline_stats():
    """期限関連統計を取得"""
    user_id = current_user.id
    today = datetime.now().date()

    # 期限切れタスク
    overdue_tasks = Task.query.filter(
        Task.created_by == user_id,
        Task.due_date < today,
        Task.status != TaskStatus.COMPLETED
    ).count()

    # 今日期限のタスク
    due_today = Task.query.filter(
        Task.created_by == user_id,
        Task.due_date == today,
        Task.status != TaskStatus.COMPLETED
    ).count()

    # 明日期限のタスク
    tomorrow = today + timedelta(days=1)
    due_tomorrow = Task.query.filter(
        Task.created_by == user_id,
        Task.due_date == tomorrow,
        Task.status != TaskStatus.COMPLETED
    ).count()

    # 今週期限のタスク
    week_end = today + timedelta(days=7)
    due_this_week = Task.query.filter(
        Task.created_by == user_id,
        Task.due_date.between(today, week_end),
        Task.status != TaskStatus.COMPLETED
    ).count()

    return {
        'overdue': overdue_tasks,
        'due_today': due_today,
        'due_tomorrow': due_tomorrow,
        'due_this_week': due_this_week
    }

def get_recent_tasks():
    """最近作成されたタスクを取得"""
    return Task.query.filter_by(created_by=current_user.id)\
                    .order_by(Task.created_at.desc())\
                    .limit(5).all()

def get_today_tasks():
    """今日やるべきタスクを取得"""
    today = datetime.now().date()

    return Task.query.filter(
        Task.created_by == current_user.id,
        db.or_(
            Task.due_date == today,
            Task.status == TaskStatus.IN_PROGRESS
        )
    ).order_by(Task.priority.desc()).all()
```

</div>

---

### 2. ダッシュボードテンプレートの作成

<div class="code-block">

```html
<!-- app/templates/dashboard/index.html -->
{% extends "base.html" %} {% block content %}
<div class="container-fluid">
  <!-- ヘッダー -->
  <div class="d-flex justify-content-between align-items-center mb-4">
    <div>
      <h1 class="mb-1">🏠 ダッシュボード</h1>
      <p class="text-muted mb-0">
        こんにちは、{{ current_user.name }}さん！今日の作業を始めましょう
      </p>
    </div>
    <div>
      <a href="{{ url_for('task.create') }}" class="btn btn-primary">
        <i class="fas fa-plus"></i> 新しいタスク
      </a>
    </div>
  </div>

  <!-- 統計カード -->
  <div class="row mb-4">
    <div class="col-xl-3 col-md-6 mb-4">
      <div class="card border-start border-primary border-4 h-100 shadow">
        <div class="card-body">
          <div class="row gx-4 h-100 align-items-center">
            <div class="col">
              <div class="text-xs fw-bold text-primary text-uppercase mb-1">
                総タスク数
              </div>
              <div class="h5 mb-0 fw-bold text-gray-800">
                {{ stats.total_tasks }}
              </div>
            </div>
            <div class="col-auto">
              <i class="fas fa-tasks fa-2x text-gray-300"></i>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div class="col-xl-3 col-md-6 mb-4">
      <div class="card border-start border-success border-4 h-100 shadow">
        <div class="card-body">
          <div class="row gx-4 h-100 align-items-center">
            <div class="col">
              <div class="text-xs fw-bold text-success text-uppercase mb-1">
                完了済み
              </div>
              <div class="h5 mb-0 fw-bold text-gray-800">
                {{ stats.completed_tasks }}
              </div>
            </div>
            <div class="col-auto">
              <i class="fas fa-check-circle fa-2x text-gray-300"></i>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div class="col-xl-3 col-md-6 mb-4">
      <div class="card border-start border-info border-4 h-100 shadow">
        <div class="card-body">
          <div class="row gx-4 h-100 align-items-center">
            <div class="col">
              <div class="text-xs fw-bold text-info text-uppercase mb-1">
                進行中
              </div>
              <div class="h5 mb-0 fw-bold text-gray-800">
                {{ stats.in_progress_tasks }}
              </div>
            </div>
            <div class="col-auto">
              <i class="fas fa-spinner fa-2x text-gray-300"></i>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div class="col-xl-3 col-md-6 mb-4">
      <div class="card border-start border-warning border-4 h-100 shadow">
        <div class="card-body">
          <div class="row gx-4 h-100 align-items-center">
            <div class="col">
              <div class="text-xs fw-bold text-warning text-uppercase mb-1">
                完了率
              </div>
              <div class="h5 mb-0 fw-bold text-gray-800">
                {{ stats.completion_rate }}%
              </div>
            </div>
            <div class="col-auto">
              <i class="fas fa-percentage fa-2x text-gray-300"></i>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>

  <!-- 進捗バー -->
  {% if stats.total_tasks > 0 %}
  <div class="row mb-4">
    <div class="col-12">
      <div class="card shadow">
        <div class="card-header py-3">
          <h6 class="m-0 fw-bold text-primary">📊 全体の進捗状況</h6>
        </div>
        <div class="card-body">
          <div class="mb-3">
            <div class="progress" style="height: 25px;">
              <div
                class="progress-bar bg-success"
                style="width: {{ stats.completion_rate }}%"
                role="progressbar"
              >
                {{ stats.completed_tasks }} / {{ stats.total_tasks }} 完了
              </div>
            </div>
          </div>
          <div class="row text-center">
            <div class="col-md-4">
              <div class="h6 text-muted">未着手</div>
              <div class="h5 text-secondary">{{ stats.todo_tasks }}</div>
            </div>
            <div class="col-md-4">
              <div class="h6 text-muted">進行中</div>
              <div class="h5 text-info">{{ stats.in_progress_tasks }}</div>
            </div>
            <div class="col-md-4">
              <div class="h6 text-muted">完了</div>
              <div class="h5 text-success">{{ stats.completed_tasks }}</div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
  {% endif %}

  <!-- メインコンテンツエリア -->
  <div class="row">
    <!-- 今日のタスク -->
    <div class="col-lg-6 mb-4">
      <div class="card shadow h-100">
        <div
          class="card-header py-3 d-flex align-items-center justify-content-between"
        >
          <h6 class="m-0 fw-bold text-primary">🎯 今日のタスク</h6>
          <a
            href="{{ url_for('task.index') }}"
            class="btn btn-sm btn-outline-primary"
          >
            すべて見る
          </a>
        </div>
        <div class="card-body">
          {% if today_tasks %} {% for task in today_tasks %}
          <div class="d-flex align-items-center mb-3 p-3 border rounded">
            <div class="me-3">
              {% if task.status == 'COMPLETED' %}
              <i class="fas fa-check-circle text-success fa-lg"></i>
              {% elif task.status == 'IN_PROGRESS' %}
              <i class="fas fa-play-circle text-info fa-lg"></i>
              {% else %}
              <i class="far fa-circle text-muted fa-lg"></i>
              {% endif %}
            </div>
            <div class="flex-grow-1">
              <div
                class="fw-bold
                                    {% if task.is_completed %}text-decoration-line-through text-muted{% endif %}"
              >
                {{ task.title }}
              </div>
              <small class="text-muted">
                {% if task.due_date %} 期限: {{ task.due_date.strftime('%m/%d')
                }} {% endif %}
                <span class="badge bg-{{ task.priority.badge_color }} ms-2">
                  {{ task.priority.label }}
                </span>
              </small>
            </div>
            <div>
              <a
                href="{{ url_for('task.detail', task_id=task.id) }}"
                class="btn btn-sm btn-outline-info"
                >詳細</a
              >
            </div>
          </div>
          {% endfor %} {% else %}
          <div class="text-center py-4">
            <i class="fas fa-coffee fa-2x text-muted mb-3"></i>
            <p class="text-muted">
              今日のタスクはありません。<br />ゆっくり休憩しましょう！
            </p>
          </div>
          {% endif %}
        </div>
      </div>
    </div>

    <!-- 期限管理 -->
    <div class="col-lg-6 mb-4">
      <div class="card shadow h-100">
        <div class="card-header py-3">
          <h6 class="m-0 fw-bold text-primary">⏰ 期限管理</h6>
        </div>
        <div class="card-body">
          <div class="row">
            <div class="col-6 mb-3">
              <div
                class="border rounded p-3 text-center
                                {% if deadline_stats.overdue > 0 %}border-danger bg-light{% endif %}"
              >
                <div
                  class="h5 mb-1
                                    {% if deadline_stats.overdue > 0 %}text-danger{% else %}text-muted{% endif %}"
                >
                  {{ deadline_stats.overdue }}
                </div>
                <small class="text-muted">期限切れ</small>
              </div>
            </div>
            <div class="col-6 mb-3">
              <div
                class="border rounded p-3 text-center
                                {% if deadline_stats.due_today > 0 %}border-warning bg-light{% endif %}"
              >
                <div
                  class="h5 mb-1
                                    {% if deadline_stats.due_today > 0 %}text-warning{% else %}text-muted{% endif %}"
                >
                  {{ deadline_stats.due_today }}
                </div>
                <small class="text-muted">今日期限</small>
              </div>
            </div>
            <div class="col-6 mb-3">
              <div class="border rounded p-3 text-center">
                <div class="h5 mb-1 text-info">
                  {{ deadline_stats.due_tomorrow }}
                </div>
                <small class="text-muted">明日期限</small>
              </div>
            </div>
            <div class="col-6 mb-3">
              <div class="border rounded p-3 text-center">
                <div class="h5 mb-1 text-primary">
                  {{ deadline_stats.due_this_week }}
                </div>
                <small class="text-muted">今週期限</small>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>

  <!-- 最近のタスク -->
  <div class="row">
    <div class="col-12">
      <div class="card shadow">
        <div
          class="card-header py-3 d-flex align-items-center justify-content-between"
        >
          <h6 class="m-0 fw-bold text-primary">📝 最近作成されたタスク</h6>
          <a href="{{ url_for('task.create') }}" class="btn btn-sm btn-primary">
            <i class="fas fa-plus"></i> 新規作成
          </a>
        </div>
        <div class="card-body">
          {% if recent_tasks %}
          <div class="row">
            {% for task in recent_tasks %}
            <div class="col-lg-2 col-md-4 col-sm-6 mb-3">
              <div class="card border-0 bg-light h-100">
                <div class="card-body p-3">
                  <div
                    class="d-flex justify-content-between align-items-start mb-2"
                  >
                    <span class="badge bg-{{ task.status.badge_color }}">
                      {{ task.status.label }}
                    </span>
                    <span class="badge bg-{{ task.priority.badge_color }}">
                      {{ task.priority.label }}
                    </span>
                  </div>
                  <h6 class="card-title small">{{ task.title }}</h6>
                  <p class="card-text">
                    <small class="text-muted">
                      {{ task.created_at.strftime('%m/%d %H:%M') }}
                    </small>
                  </p>
                  <a
                    href="{{ url_for('task.detail', task_id=task.id) }}"
                    class="btn btn-sm btn-outline-primary w-100"
                    >詳細</a
                  >
                </div>
              </div>
            </div>
            {% endfor %}
          </div>
          {% else %}
          <div class="text-center py-4">
            <i class="fas fa-clipboard-list fa-2x text-muted mb-3"></i>
            <p class="text-muted">
              まだタスクがありません。<br />最初のタスクを作成してみましょう！
            </p>
            <a href="{{ url_for('task.create') }}" class="btn btn-primary">
              <i class="fas fa-plus"></i> タスクを作成
            </a>
          </div>
          {% endif %}
        </div>
      </div>
    </div>
  </div>
</div>
{% endblock %}
```

</div>

---

### 3. ナビゲーションの更新

<div class="code-block">

```html
<!-- app/templates/base.html のナビゲーション部分を更新 -->
<nav class="navbar navbar-expand-lg navbar-dark bg-primary">
  <div class="container">
    <a class="navbar-brand" href="{{ url_for('dashboard.index') }}">
      🚀 TaskMaster Pro
    </a>
    <button
      class="navbar-toggler"
      type="button"
      data-bs-toggle="collapse"
      data-bs-target="#navbarNav"
    >
      <span class="navbar-toggler-icon"></span>
    </button>
    <div class="collapse navbar-collapse" id="navbarNav">
      <ul class="navbar-nav me-auto">
        <li class="nav-item">
          <a class="nav-link" href="{{ url_for('dashboard.index') }}">
            <i class="fas fa-home"></i> ダッシュボード
          </a>
        </li>
        <li class="nav-item">
          <a class="nav-link" href="{{ url_for('task.index') }}">
            <i class="fas fa-tasks"></i> タスク一覧
          </a>
        </li>
        <li class="nav-item">
          <a class="nav-link" href="{{ url_for('task.create') }}">
            <i class="fas fa-plus"></i> 新規作成
          </a>
        </li>
      </ul>
      <ul class="navbar-nav">
        {% if current_user.is_authenticated %}
        <li class="nav-item dropdown">
          <a
            class="nav-link dropdown-toggle"
            href="#"
            id="userDropdown"
            role="button"
            data-bs-toggle="dropdown"
          >
            <i class="fas fa-user"></i> {{ current_user.name }}
          </a>
          <ul class="dropdown-menu">
            <li>
              <a class="dropdown-item" href="{{ url_for('user.profile') }}"
                >プロフィール</a
              >
            </li>
            <li><hr class="dropdown-divider" /></li>
            <li>
              <a class="dropdown-item" href="{{ url_for('user.logout') }}"
                >ログアウト</a
              >
            </li>
          </ul>
        </li>
        {% endif %}
      </ul>
    </div>
  </div>
</nav>
```

</div>

---

## ダッシュボードメトリクス 📊

<div class="dashboard-grid">

<div class="metric-card">
<div class="success">✅ 完了率</div>
<div>全タスクに対する完了済みタスクの割合</div>
</div>

<div class="metric-card">
<div class="info">📋 総タスク数</div>
<div>作成されたすべてのタスクの数</div>
</div>

<div class="metric-card">
<div class="warning">⏰ 期限管理</div>
<div>期限切れ・今日期限・今週期限の分析</div>
</div>

<div class="metric-card">
<div class="info">🔥 優先度分析</div>
<div>高・中・低優先度タスクの分布</div>
</div>

</div>

---

## ポイント解説 💡

<div class="columns">

### 1. **統計データの活用**

SQLAlchemy の func.count()を使った効率的な集計クエリで、パフォーマンスを最適化

### 2. **直感的なビジュアル**

色分けとアイコンで情報を素早く理解できる UI 設計

</div>

<div class="columns">

### 3. **アクションとの連携**

各統計から関連するページへのリンクを設置し、シームレスな操作を実現

### 4. **レスポンシブ対応**

モバイルでも見やすいカードレイアウトとグリッドシステム

</div>

---

## 今日の成果 🎉

<div class="success">

以下の手順で動作確認をしてください：

1. **ダッシュボードアクセス**

   ```
   http://localhost:5000/dashboard
   ```

2. **機能テスト**

   - 統計情報が正しく表示されているか確認
   - 進捗バーが適切な割合を表示しているか確認
   - 各リンクが正常に動作するか確認

3. **データ確認**
   - いくつかタスクを作成・完了して統計が更新されるか確認

</div>

---

## まとめ ✨

<div class="highlight">

**今日実装した機能**

- 📊 基本統計情報の表示
- 📈 進捗率の可視化
- ⏰ 期限管理ダッシュボード
- 🎯 今日のタスク表示
- 📝 最近の活動概要

</div>

**明日はレスポンシブデザインを改善し、スマートフォンでも快適に使える UI を完成させます！**

---

### 🧠 理解度チェック（5分）

以下の質問に答えて、今日の学習内容を確認しましょう：

| 質問 | 回答欄 | 解答例 |
|------|--------|--------|
| データの集計に使うSQLAlchemyの関数は？ | _____________ | func.count() |
| ダッシュボードの統計情報を表示するUI要素は？ | _____________ | カード |
| タスクの完了率を視覚的に表示するUI要素は？ | _____________ | 進捗バー |
| 「今日やるべきタスク」を絞り込む条件は？ | _____________ | 期限が今日以前 |
| ダッシュボードで重要な設計原則は？ | _____________ | 一目で全体を把握 |

### ✅ セルフチェックリスト

今日の学習で以下ができるようになったかチェック：
- [ ] 統計情報を取得するクエリを書ける
- [ ] カード形式で統計を表示できる
- [ ] 進捗バーを実装できる
- [ ] 条件分岐で表示内容を制御できる
- [ ] ダッシュボードのレイアウト設計ができる
- [ ] 重要な情報を整理して配置できる
- [ ] 期限管理の仕組みが理解できた
- [ ] データの可視化の重要性が理解できた
- [ ] ユーザビリティを意識した設計ができた
- [ ] 明日のレスポンシブ対応が楽しみになった

**実務レベル到達度**: 今日の内容で、情報整理と可視化スキルが大幅に向上しました！

<div class="info">
お疲れさまでした！これで全体状況を一目で把握できるダッシュボードが完成しました 🚀
</div>
