# Day 15: ダッシュボード機能の実装

## 今日のゴール

プロジェクトとタスクの統計情報を一目で確認できるダッシュボード画面を実装し、効率的なプロジェクト管理を実現します。

## なぜこれを学ぶのか？

ダッシュボードは、タスク管理システムの「玄関口」となる重要な機能です。ユーザーが最初に目にする画面で、プロジェクトの進捗状況や重要な情報を素早く把握できることで、作業効率が大幅に向上します。これは、**自動車の計器盤**のように、システム全体の状況を一瞬で理解できる画面を作ることで、ユーザー体験を格段に向上させることができます。

## 実装内容

### 1. ダッシュボードサービスの拡張

まず、ダッシュボード用のデータを効率的に取得するサービスクラスを拡張します。

```python
# app/core/dashboard_service.py

"""ダッシュボード用のサービスクラス"""
from datetime import datetime, timedelta
from typing import Dict, List, Any
from collections import namedtuple
from sqlalchemy import func, desc
from app import db
from app.models.task import Task, TaskStatus
from app.models.project import Project
from app.models.timelog import TimeLog
from app.models.notification import Notification


# プロジェクト統計用の名前付きタプル
ProjectStat = namedtuple('ProjectStat', ['name', 'total_tasks', 'completed_tasks'])


class DashboardService:
    """ダッシュボード用のデータ取得・集計サービス"""

    @staticmethod
    def get_user_dashboard_data(user_id: int) -> Dict[str, Any]:
        """ユーザー向けダッシュボードデータを取得"""

        # 基本統計
        total_tasks = Task.query.filter_by(user_id=user_id).count()
        completed_tasks = Task.query.filter(
            Task.user_id == user_id,
            Task.status == TaskStatus.DONE
        ).count()
        pending_tasks = Task.query.filter(
            Task.user_id == user_id,
            Task.status.in_([TaskStatus.TODO, TaskStatus.IN_PROGRESS])
        ).count()

        # プロジェクト数
        total_projects = Project.query.join(Task).filter(
            Task.user_id == user_id
        ).distinct().count()

        # 最近のタスク（5件）
        recent_tasks = Task.query.filter_by(user_id=user_id).order_by(
            desc(Task.updated_at)
        ).limit(5).all()

        # 最近の通知（5件）
        recent_notifications = Notification.query.filter_by(
            recipient_id=user_id
        ).order_by(desc(Notification.created_at)).limit(5).all()

        # プロジェクト別統計
        project_stats = DashboardService._get_project_stats(user_id)

        return {
            'total_tasks': total_tasks,
            'completed_tasks': completed_tasks,
            'pending_tasks': pending_tasks,
            'total_projects': total_projects,
            'recent_tasks': recent_tasks,
            'recent_notifications': recent_notifications,
            'project_stats': project_stats
        }

    @staticmethod
    def _get_project_stats(user_id: int) -> List[ProjectStat]:
        """プロジェクト別の統計データを取得"""
        # プロジェクト別のタスク統計を取得
        project_data = db.session.query(
            Project.title,
            func.count(Task.id).label('total_tasks'),
            func.sum(
                func.case(
                    (Task.status == TaskStatus.DONE, 1),
                    else_=0
                )
            ).label('completed_tasks')
        ).join(Task).filter(
            Task.user_id == user_id
        ).group_by(Project.id, Project.title).all()

        return [
            ProjectStat(
                name=row.title,
                total_tasks=int(row.total_tasks),
                completed_tasks=int(row.completed_tasks or 0)
            )
            for row in project_data
        ]
```

### 2. ダッシュボードルートの実装

メインルートにダッシュボードサービスを統合します。

```python
# app/main/route.py

"""メインルート - ダッシュボード等のルート"""
from typing import Union
from flask import Blueprint, render_template
from flask_login import login_required, current_user
from app.core.dashboard_service import DashboardService

main_bp = Blueprint('main', __name__)


@main_bp.route('/')
@main_bp.route('/home')
@login_required
def home() -> str:
    """ホーム/ダッシュボードページ"""
    dashboard_service = DashboardService()
    dashboard_data = dashboard_service.get_user_dashboard_data(current_user.id)

    return render_template('main/dashboard.html', **dashboard_data)
```

### 3. タスクモデルの拡張

ダッシュボードでの表示に必要なプロパティを追加します。

```python
# app/models/task.py（追加部分）

@property
def status_display(self) -> str:
    """ステータスの表示用ラベルを取得（ダッシュボード用）"""
    return self.status_label

@property
def is_overdue(self) -> bool:
    """期限切れかどうかを判定"""
    if not self.due_date:
        return False
    return self.due_date < datetime.now().date() and self.status != TaskStatus.DONE
```

### 4. ダッシュボードテンプレートの実装

統計カード、最近のタスク、通知、進捗サマリーを表示する実用的なダッシュボード画面を作成します。

```html
<!-- app/templates/main/dashboard.html -->

{% extends "base.html" %} {% block title %}ダッシュボード{% endblock %} {% block
content %}
<div class="container-fluid py-4">
  <h1 class="h3 mb-4"><i class="fas fa-tachometer-alt"></i> ダッシュボード</h1>

  <!-- 統計サマリーカード -->
  <div class="row mb-4">
    <div class="col-md-3">
      <div class="card bg-primary text-white">
        <div class="card-body">
          <div class="d-flex justify-content-between">
            <div>
              <h4 class="mb-0">{{ total_tasks }}</h4>
              <p class="mb-0">総タスク数</p>
            </div>
            <div class="align-self-center">
              <i class="fas fa-tasks fa-2x"></i>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div class="col-md-3">
      <div class="card bg-warning text-white">
        <div class="card-body">
          <div class="d-flex justify-content-between">
            <div>
              <h4 class="mb-0">{{ pending_tasks }}</h4>
              <p class="mb-0">進行中タスク</p>
            </div>
            <div class="align-self-center">
              <i class="fas fa-clock fa-2x"></i>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div class="col-md-3">
      <div class="card bg-success text-white">
        <div class="card-body">
          <div class="d-flex justify-content-between">
            <div>
              <h4 class="mb-0">{{ completed_tasks }}</h4>
              <p class="mb-0">完了タスク</p>
            </div>
            <div class="align-self-center">
              <i class="fas fa-check fa-2x"></i>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div class="col-md-3">
      <div class="card bg-info text-white">
        <div class="card-body">
          <div class="d-flex justify-content-between">
            <div>
              <h4 class="mb-0">{{ total_projects }}</h4>
              <p class="mb-0">プロジェクト数</p>
            </div>
            <div class="align-self-center">
              <i class="fas fa-project-diagram fa-2x"></i>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>

  <div class="row">
    <!-- 最近のタスク -->
    <div class="col-lg-8">
      <div class="card mb-4">
        <div
          class="card-header d-flex justify-content-between align-items-center"
        >
          <h5 class="card-title mb-0">
            <i class="fas fa-tasks"></i> 最近のタスク
          </h5>
          <a
            href="{{ url_for('task.list_tasks') }}"
            class="btn btn-sm btn-outline-primary"
          >
            すべて見る
          </a>
        </div>
        <div class="card-body">
          {% if recent_tasks %}
          <div class="table-responsive">
            <table class="table table-hover">
              <thead>
                <tr>
                  <th>タイトル</th>
                  <th>プロジェクト</th>
                  <th>ステータス</th>
                  <th>期限</th>
                  <th>操作</th>
                </tr>
              </thead>
              <tbody>
                {% for task in recent_tasks %}
                <tr>
                  <td>
                    <a
                      href="{{ url_for('task.detail', task_id=task.id) }}"
                      class="text-decoration-none"
                    >
                      {{ task.title[:50] }}{% if task.title|length > 50 %}...{%
                      endif %}
                    </a>
                  </td>
                  <td>
                    {% if task.project %}
                    <span class="badge bg-secondary"
                      >{{ task.project.title }}</span
                    >
                    {% else %}
                    <span class="text-muted">未設定</span>
                    {% endif %}
                  </td>
                  <td>
                    <span
                      class="badge
                                                {% if task.status == 'completed' %}bg-success
                                                {% elif task.status == 'in_progress' %}bg-warning
                                                {% else %}bg-secondary{% endif %}"
                    >
                      {{ task.status_display }}
                    </span>
                  </td>
                  <td>
                    {% if task.due_date %}
                    <small
                      class="{% if task.is_overdue %}text-danger{% else %}text-muted{% endif %}"
                    >
                      {{ task.due_date.strftime('%Y/%m/%d') }}
                    </small>
                    {% else %}
                    <span class="text-muted">未設定</span>
                    {% endif %}
                  </td>
                  <td>
                    <a
                      href="{{ url_for('task.detail', task_id=task.id) }}"
                      class="btn btn-sm btn-outline-primary"
                    >
                      <i class="fas fa-eye"></i>
                    </a>
                  </td>
                </tr>
                {% endfor %}
              </tbody>
            </table>
          </div>
          {% else %}
          <div class="text-center py-4">
            <i class="fas fa-tasks fa-3x text-muted mb-3"></i>
            <p class="text-muted">まだタスクがありません</p>
            <a href="{{ url_for('task.create') }}" class="btn btn-primary">
              <i class="fas fa-plus"></i> 最初のタスクを作成
            </a>
          </div>
          {% endif %}
        </div>
      </div>
    </div>

    <!-- サイドバー -->
    <div class="col-lg-4">
      <!-- 最新の通知 -->
      <div class="card mb-4">
        <div
          class="card-header d-flex justify-content-between align-items-center"
        >
          <h5 class="card-title mb-0">
            <i class="fas fa-bell"></i> 最新の通知
          </h5>
          <a
            href="{{ url_for('notification.index') }}"
            class="btn btn-sm btn-outline-primary"
          >
            すべて見る
          </a>
        </div>
        <div class="card-body">
          {% if recent_notifications %} {% for notification in
          recent_notifications %}
          <div
            class="d-flex align-items-start mb-3 {% if not notification.is_read %}bg-light rounded p-2{% endif %}"
          >
            <div class="me-2">
              <i
                class="fas
                                    {% if notification.type == 'task_assigned' %}fa-user-plus text-primary
                                    {% elif notification.type == 'task_completed' %}fa-check-circle text-success
                                    {% elif notification.type == 'task_deadline' %}fa-clock text-warning
                                    {% else %}fa-info-circle text-info{% endif %}"
              >
              </i>
            </div>
            <div class="flex-grow-1">
              <p class="mb-1 small">{{ notification.message }}</p>
              <small class="text-muted"
                >{{ notification.created_at.strftime('%m/%d %H:%M') }}</small
              >
            </div>
          </div>
          {% endfor %} {% else %}
          <div class="text-center py-3">
            <i class="fas fa-bell-slash fa-2x text-muted mb-2"></i>
            <p class="text-muted mb-0">新しい通知はありません</p>
          </div>
          {% endif %}
        </div>
      </div>

      <!-- クイックアクション -->
      <div class="card mb-4">
        <div class="card-header">
          <h5 class="card-title mb-0">
            <i class="fas fa-bolt"></i> クイックアクション
          </h5>
        </div>
        <div class="card-body">
          <div class="d-grid gap-2">
            <a href="{{ url_for('task.create') }}" class="btn btn-primary">
              <i class="fas fa-plus"></i> 新しいタスク
            </a>
            <a
              href="{{ url_for('project.create') }}"
              class="btn btn-outline-primary"
            >
              <i class="fas fa-folder-plus"></i> 新しいプロジェクト
            </a>
            <a
              href="{{ url_for('task.list_tasks') }}"
              class="btn btn-outline-secondary"
            >
              <i class="fas fa-list"></i> タスク一覧
            </a>
            <a
              href="{{ url_for('project.list_projects') }}"
              class="btn btn-outline-secondary"
            >
              <i class="fas fa-folder"></i> プロジェクト一覧
            </a>
          </div>
        </div>
      </div>

      <!-- 進捗サマリー -->
      <div class="card">
        <div class="card-header">
          <h5 class="card-title mb-0">
            <i class="fas fa-chart-pie"></i> 進捗サマリー
          </h5>
        </div>
        <div class="card-body">
          {% if total_tasks > 0 %}
          <div class="mb-3">
            <div class="d-flex justify-content-between mb-1">
              <small>完了率</small>
              <small
                >{{ "%.1f"|format((completed_tasks / total_tasks * 100))
                }}%</small
              >
            </div>
            <div class="progress">
              <div
                class="progress-bar bg-success"
                role="progressbar"
                style="width: {{ (completed_tasks / total_tasks * 100) }}%"
              ></div>
            </div>
          </div>

          <!-- プロジェクト別サマリー -->
          {% if project_stats %}
          <h6 class="text-muted mb-2">プロジェクト別</h6>
          {% for project in project_stats %}
          <div class="mb-2">
            <div class="d-flex justify-content-between">
              <small class="text-truncate">{{ project.name }}</small>
              <small
                >{{ project.completed_tasks }}/{{ project.total_tasks }}</small
              >
            </div>
            <div class="progress" style="height: 4px;">
              <div
                class="progress-bar bg-info"
                role="progressbar"
                style="width: {% if project.total_tasks > 0 %}{{ (project.completed_tasks / project.total_tasks * 100) }}{% else %}0{% endif %}%"
              ></div>
            </div>
          </div>
          {% endfor %} {% endif %} {% else %}
          <div class="text-center py-3">
            <i class="fas fa-chart-pie fa-2x text-muted mb-2"></i>
            <p class="text-muted mb-0">データがありません</p>
          </div>
          {% endif %}
        </div>
      </div>
    </div>
  </div>
</div>
{% endblock %}
```

## ポイント解説

### 1. 名前付きタプルの活用

今回使用した`ProjectStat`は、`namedtuple`という Python の便利な機能です。これは「軽量なクラス」のようなもので、データをまとめて扱うのに最適です。まるでレストランのメニューのように、決まった項目（name, total_tasks, completed_tasks）を持つ構造体として機能します。

### 2. サービス層のパターン

ダッシュボードサービスは、複雑なデータ取得ロジックをコントローラーから分離するパターンです。これにより、コードの保守性が向上し、テストも書きやすくなります。まるで専門職の職人のように、特定の仕事（データ集計）に特化したクラスを作ることで、責任の分離を実現しています。

### 3. プログレスバーの実装

CSS とテンプレート機能を組み合わせて、直感的な進捗表示を実現しました。数値だけでなく視覚的な情報も提供することで、ユーザーは一目で状況を把握できます。

## 今日の成果

`poetry run flask run --debug` でサーバーを起動し、ブラウザで `http://127.0.0.1:5000` にアクセスしてください。

確認できる機能：

- 統計カード（総タスク数、進行中、完了、プロジェクト数）
- 最近のタスク一覧表示
- 最新の通知表示
- クイックアクションボタン
- 進捗サマリー（完了率・プロジェクト別進捗）

統計情報が色分けされたカードで表示され、最近のタスクがテーブル形式で確認でき、通知やクイックアクションが手軽に利用できることを確認してください。

## まとめ

- ダッシュボードサービスによる効率的なデータ集約
- 名前付きタプルを使った型安全なデータ構造
- 統計情報の視覚的な表現（カード・プログレスバー）
- 最近のアクティビティとクイックアクション機能

## 更新履歴

- Day 15: 初版作成
