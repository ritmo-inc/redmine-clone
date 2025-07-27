# Day 17: 📊 作業レポート機能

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

**作業の進捗と生産性を分析するレポート機能を実装して、プロジェクトの健康状態を把握できるようにする**

---

## なぜこれを学ぶのか？

<div class="concept-box">

**📊 データドリブンなプロジェクト管理**

成功するプロジェクトには**数値による客観的な判断**が必要！

- タスクの完了状況と傾向分析
- チームメンバーの生産性測定
- ボトルネックとリスクの早期発見
- 改善点の具体的な特定

</div>

---

## 実装内容

### ステップ 1: レポート用データモデル

まず、レポート生成に必要なデータ構造を定義します。

```python
# app/models/report.py
from app import db
from datetime import datetime, timedelta
from sqlalchemy import func, case
from app.models.task import Task, TaskStatus
from app.models.user import User
from app.models.project import Project

class ReportGenerator:
    """レポート生成クラス"""

    @staticmethod
    def get_task_completion_trend(days=30, user_id=None, project_id=None):
        """タスク完了傾向を取得"""
        end_date = datetime.utcnow().date()
        start_date = end_date - timedelta(days=days)

        query = db.session.query(
            func.date(Task.completed_at).label('date'),
            func.count(Task.id).label('completed_count')
        ).filter(
            Task.completed_at >= start_date,
            Task.completed_at <= end_date,
            Task.status == TaskStatus.COMPLETED.value
        )

        if user_id:
            query = query.filter(Task.assignee_id == user_id)
        if project_id:
            query = query.filter(Task.project_id == project_id)

        results = query.group_by(func.date(Task.completed_at)).all()

        # 日付の空白を埋める
        date_range = []
        current_date = start_date
        while current_date <= end_date:
            date_range.append(current_date)
            current_date += timedelta(days=1)

        completion_data = {result.date: result.completed_count for result in results}

        return [
            {
                'date': date.strftime('%Y-%m-%d'),
                'completed': completion_data.get(date, 0)
            }
            for date in date_range
        ]

    @staticmethod
    def get_user_productivity_stats(user_id=None, days=30):
        """ユーザー生産性統計を取得"""
        end_date = datetime.utcnow()
        start_date = end_date - timedelta(days=days)

        query = Task.query.filter(
            Task.created_at >= start_date,
            Task.created_at <= end_date
        )

        if user_id:
            query = query.filter(Task.assignee_id == user_id)

        tasks = query.all()

        stats = {
            'total_tasks': len(tasks),
            'completed_tasks': len([t for t in tasks if t.status == TaskStatus.COMPLETED.value]),
            'in_progress_tasks': len([t for t in tasks if t.status == TaskStatus.IN_PROGRESS.value]),
            'overdue_tasks': len([t for t in tasks if t.is_overdue and t.is_active]),
            'avg_completion_time': 0,
            'on_time_completion_rate': 0
        }

        # 完了率計算
        if stats['total_tasks'] > 0:
            stats['completion_rate'] = round(
                (stats['completed_tasks'] / stats['total_tasks']) * 100, 1
            )
        else:
            stats['completion_rate'] = 0

        # 平均完了時間計算（完了済みタスクのみ）
        completed_tasks = [t for t in tasks if t.status == TaskStatus.COMPLETED.value and t.completed_at]
        if completed_tasks:
            total_days = sum(
                (task.completed_at - task.created_at).days
                for task in completed_tasks
            )
            stats['avg_completion_time'] = round(total_days / len(completed_tasks), 1)

            # 期限内完了率
            on_time_tasks = [
                task for task in completed_tasks
                if task.due_date and task.completed_at.date() <= task.due_date
            ]
            if completed_tasks:
                stats['on_time_completion_rate'] = round(
                    (len(on_time_tasks) / len(completed_tasks)) * 100, 1
                )

        return stats

    @staticmethod
    def get_project_health_summary(project_id=None):
        """プロジェクト健康状態サマリー"""
        query = Task.query
        if project_id:
            query = query.filter(Task.project_id == project_id)

        tasks = query.all()

        if not tasks:
            return {
                'total_tasks': 0,
                'health_score': 0,
                'risk_level': 'unknown',
                'recommendations': []
            }

        # 基本統計
        total = len(tasks)
        completed = len([t for t in tasks if t.status == TaskStatus.COMPLETED.value])
        overdue = len([t for t in tasks if t.is_overdue and t.is_active])
        stale = len([t for t in tasks if t.is_stale])

        # 健康スコア計算（0-100）
        completion_score = (completed / total) * 40 if total > 0 else 0
        overdue_penalty = min(overdue * 10, 30)
        stale_penalty = min(stale * 5, 20)

        health_score = max(0, completion_score - overdue_penalty - stale_penalty)

        # リスクレベル判定
        if health_score >= 80:
            risk_level = 'low'
        elif health_score >= 60:
            risk_level = 'medium'
        elif health_score >= 40:
            risk_level = 'high'
        else:
            risk_level = 'critical'

        # 推奨事項
        recommendations = []
        if overdue > 0:
            recommendations.append(f"{overdue}件の期限切れタスクを優先対応してください")
        if stale > 0:
            recommendations.append(f"{stale}件の長期未更新タスクを確認してください")
        if completion_score < 50:
            recommendations.append("タスクの完了率が低いです。作業の優先順位を見直してください")

        return {
            'total_tasks': total,
            'completed_tasks': completed,
            'overdue_tasks': overdue,
            'stale_tasks': stale,
            'health_score': round(health_score),
            'risk_level': risk_level,
            'recommendations': recommendations
        }

    @staticmethod
    def get_status_distribution(user_id=None, project_id=None):
        """ステータス分布を取得"""
        query = Task.query

        if user_id:
            query = query.filter(Task.assignee_id == user_id)
        if project_id:
            query = query.filter(Task.project_id == project_id)

        status_counts = {}
        for status in TaskStatus:
            count = query.filter(Task.status == status.value).count()
            status_counts[status.value] = count

        return status_counts
```

---

<div class="concept-box">

**🎯 レポートシステムの設計思想**

**実用的な指標の選択**:

- 完了率: プロジェクトの進捗度
- 期限遵守率: チームの計画性
- 平均完了時間: 作業効率
- 健康スコア: 総合的なプロジェクト状態

数値で見える化することで、感覚ではなく**データに基づいた判断**が可能になります！

</div>

---

### ステップ 2: レポート生成ルート

```python
# app/routes/report.py
from flask import Blueprint, render_template, request, jsonify, flash
from flask_login import login_required, current_user
from datetime import datetime, timedelta
from app.models.report import ReportGenerator
from app.models.project import Project
from app.models.user import User

report_bp = Blueprint('report', __name__, url_prefix='/reports')

@report_bp.route('/')
@login_required
def index():
    """レポートダッシュボード"""
    # デフォルトは過去30日
    days = request.args.get('days', 30, type=int)
    project_id = request.args.get('project_id', type=int)
    user_id = request.args.get('user_id', type=int)

    # 管理者以外は自分のデータのみ
    if not current_user.has_permission('project_manage'):
        user_id = current_user.id

    # 基本統計
    productivity_stats = ReportGenerator.get_user_productivity_stats(user_id, days)
    project_health = ReportGenerator.get_project_health_summary(project_id)
    status_distribution = ReportGenerator.get_status_distribution(user_id, project_id)

    # 選択肢データ
    projects = Project.query.filter_by(is_active=True).all()
    users = User.query.filter_by(is_active=True).all() if current_user.has_permission('project_manage') else []

    return render_template('report/index.html',
                         productivity_stats=productivity_stats,
                         project_health=project_health,
                         status_distribution=status_distribution,
                         projects=projects,
                         users=users,
                         selected_days=days,
                         selected_project_id=project_id,
                         selected_user_id=user_id)

@report_bp.route('/api/completion-trend')
@login_required
def completion_trend_api():
    """完了傾向APIエンドポイント"""
    days = request.args.get('days', 30, type=int)
    project_id = request.args.get('project_id', type=int)
    user_id = request.args.get('user_id', type=int)

    # 権限チェック
    if not current_user.has_permission('project_manage'):
        user_id = current_user.id

    trend_data = ReportGenerator.get_task_completion_trend(days, user_id, project_id)
    return jsonify(trend_data)

@report_bp.route('/productivity')
@login_required
def productivity():
    """生産性レポート詳細"""
    days = request.args.get('days', 30, type=int)
    user_id = request.args.get('user_id', type=int)

    # 権限チェック
    if not current_user.has_permission('project_manage'):
        user_id = current_user.id

    # 複数期間での比較データ
    periods = [7, 30, 90]
    productivity_comparison = {}

    for period in periods:
        productivity_comparison[f'{period}days'] = ReportGenerator.get_user_productivity_stats(user_id, period)

    # 選択されたユーザー情報
    selected_user = User.query.get(user_id) if user_id else current_user

    return render_template('report/productivity.html',
                         productivity_comparison=productivity_comparison,
                         selected_user=selected_user,
                         selected_days=days)

@report_bp.route('/project-health')
@login_required
def project_health():
    """プロジェクト健康状態レポート"""
    project_id = request.args.get('project_id', type=int)

    if project_id:
        project = Project.query.get_or_404(project_id)
        health_data = ReportGenerator.get_project_health_summary(project_id)
        status_dist = ReportGenerator.get_status_distribution(project_id=project_id)
    else:
        project = None
        health_data = ReportGenerator.get_project_health_summary()
        status_dist = ReportGenerator.get_status_distribution()

    # 全プロジェクトのリスト
    projects = Project.query.filter_by(is_active=True).all()

    return render_template('report/project_health.html',
                         project=project,
                         health_data=health_data,
                         status_dist=status_dist,
                         projects=projects)

@report_bp.route('/export')
@login_required
def export():
    """レポートエクスポート（CSV形式）"""
    import csv
    from io import StringIO
    from flask import Response

    days = request.args.get('days', 30, type=int)
    user_id = request.args.get('user_id', type=int)
    project_id = request.args.get('project_id', type=int)

    # 権限チェック
    if not current_user.has_permission('project_manage'):
        user_id = current_user.id

    # データ取得
    trend_data = ReportGenerator.get_task_completion_trend(days, user_id, project_id)
    productivity_stats = ReportGenerator.get_user_productivity_stats(user_id, days)

    # CSV作成
    output = StringIO()
    writer = csv.writer(output)

    # ヘッダー行
    writer.writerow(['レポートタイプ', '項目', '値'])

    # 生産性統計
    writer.writerow(['生産性統計', '総タスク数', productivity_stats['total_tasks']])
    writer.writerow(['生産性統計', '完了タスク数', productivity_stats['completed_tasks']])
    writer.writerow(['生産性統計', '完了率(%)', productivity_stats['completion_rate']])
    writer.writerow(['生産性統計', '平均完了時間(日)', productivity_stats['avg_completion_time']])
    writer.writerow(['生産性統計', '期限内完了率(%)', productivity_stats['on_time_completion_rate']])

    # 完了傾向
    writer.writerow([])  # 空行
    writer.writerow(['完了傾向', '日付', '完了数'])
    for item in trend_data:
        writer.writerow(['完了傾向', item['date'], item['completed']])

    # レスポンス作成
    output.seek(0)
    return Response(
        output.getvalue(),
        mimetype='text/csv',
        headers={
            'Content-Disposition': f'attachment; filename=report_{datetime.now().strftime("%Y%m%d")}.csv'
        }
    )
```

---

<div class="example-box">

**🏇 磯貝さんなら理解しやすい例え**

レポート機能は**競走馬の調教記録分析**と同じですな！

- 日々の調教タイム = タスク完了時間
- レース成績 = プロジェクト完了率
- 体調管理 = プロジェクト健康度
- 改善点発見 = ボトルネック分析

ルバーノの成長を数値で追跡するように、プロジェクトの健康状態を客観的に把握できます！

</div>

---

### ステップ 3: レポートダッシュボードテンプレート

```html
<!-- app/templates/report/index.html -->
{% extends "base.html" %}

{% block content %}
<div class="container mt-4">
    <!-- ヘッダー -->
    <div class="d-flex justify-content-between align-items-center mb-4">
        <h2>📊 作業レポート</h2>
        <div class="d-flex gap-2">
            <a href="{{ url_for('report.export', days=selected_days, user_id=selected_user_id, project_id=selected_project_id) }}"
               class="btn btn-outline-primary">
                <i class="fas fa-download"></i> CSVエクスポート
            </a>
        </div>
    </div>

    <!-- フィルター -->
    <div class="card mb-4">
        <div class="card-header">
            <h6 class="mb-0">🔧 フィルター設定</h6>
        </div>
        <div class="card-body">
            <form method="GET" class="row g-3">
                <div class="col-md-3">
                    <label for="days" class="form-label">期間</label>
                    <select name="days" id="days" class="form-select">
                        <option value="7" {% if selected_days == 7 %}selected{% endif %}>過去7日</option>
                        <option value="30" {% if selected_days == 30 %}selected{% endif %}>過去30日</option>
                        <option value="90" {% if selected_days == 90 %}selected{% endif %}>過去90日</option>
                    </select>
                </div>

                {% if current_user.has_permission('project_manage') %}
                <div class="col-md-3">
                    <label for="user_id" class="form-label">ユーザー</label>
                    <select name="user_id" id="user_id" class="form-select">
                        <option value="">全ユーザー</option>
                        {% for user in users %}
                        <option value="{{ user.id }}" {% if selected_user_id == user.id %}selected{% endif %}>
                            {{ user.name }}
                        </option>
                        {% endfor %}
                    </select>
                </div>
                {% endif %}

                <div class="col-md-3">
                    <label for="project_id" class="form-label">プロジェクト</label>
                    <select name="project_id" id="project_id" class="form-select">
                        <option value="">全プロジェクト</option>
                        {% for project in projects %}
                        <option value="{{ project.id }}" {% if selected_project_id == project.id %}selected{% endif %}>
                            {{ project.name }}
                        </option>
                        {% endfor %}
                    </select>
                </div>

                <div class="col-md-3 d-flex align-items-end">
                    <button type="submit" class="btn btn-primary w-100">
                        <i class="fas fa-chart-line"></i> レポート更新
                    </button>
                </div>
            </form>
        </div>
    </div>

    <div class="row">
        <!-- 生産性統計 -->
        <div class="col-md-8">
            <div class="card mb-4">
                <div class="card-header">
                    <h5 class="mb-0">📈 生産性統計 ({{ selected_days }}日間)</h5>
                </div>
                <div class="card-body">
                    <div class="row">
                        <div class="col-md-3 text-center mb-3">
                            <div class="h2 mb-0">{{ productivity_stats.total_tasks }}</div>
                            <div class="text-muted">総タスク数</div>
                        </div>
                        <div class="col-md-3 text-center mb-3">
                            <div class="h2 mb-0 text-success">{{ productivity_stats.completed_tasks }}</div>
                            <div class="text-muted">完了済み</div>
                        </div>
                        <div class="col-md-3 text-center mb-3">
                            <div class="h2 mb-0 text-primary">{{ productivity_stats.completion_rate }}%</div>
                            <div class="text-muted">完了率</div>
                        </div>
                        <div class="col-md-3 text-center mb-3">
                            <div class="h2 mb-0 text-info">{{ productivity_stats.avg_completion_time }}</div>
                            <div class="text-muted">平均完了日数</div>
                        </div>
                    </div>

                    <!-- 完了率プログレスバー -->
                    <div class="mt-3">
                        <div class="d-flex justify-content-between mb-1">
                            <span>完了率</span>
                            <span>{{ productivity_stats.completion_rate }}%</span>
                        </div>
                        <div class="progress">
                            <div class="progress-bar bg-success"
                                 style="width: {{ productivity_stats.completion_rate }}%">
                            </div>
                        </div>
                    </div>

                    {% if productivity_stats.on_time_completion_rate > 0 %}
                    <div class="mt-3">
                        <div class="d-flex justify-content-between mb-1">
                            <span>期限内完了率</span>
                            <span>{{ productivity_stats.on_time_completion_rate }}%</span>
                        </div>
                        <div class="progress">
                            <div class="progress-bar bg-info"
                                 style="width: {{ productivity_stats.on_time_completion_rate }}%">
                            </div>
                        </div>
                    </div>
                    {% endif %}
                </div>
            </div>
        </div>

        <!-- プロジェクト健康度 -->
        <div class="col-md-4">
            <div class="card mb-4">
                <div class="card-header">
                    <h5 class="mb-0">🏥 プロジェクト健康度</h5>
                </div>
                <div class="card-body text-center">
                    <!-- 健康スコア -->
                    <div class="mb-3">
                        {% set health_color = 'success' if project_health.health_score >= 80 else 'warning' if project_health.health_score >= 60 else 'danger' %}
                        <div class="display-4 text-{{ health_color }}">{{ project_health.health_score }}</div>
                        <div class="text-muted">健康スコア</div>
                    </div>

                    <!-- リスクレベル -->
                    {% set risk_colors = {'low': 'success', 'medium': 'warning', 'high': 'orange', 'critical': 'danger'} %}
                    <div class="mb-3">
                        <span class="badge bg-{{ risk_colors.get(project_health.risk_level, 'secondary') }} fs-6">
                            {% if project_health.risk_level == 'low' %}低リスク
                            {% elif project_health.risk_level == 'medium' %}中リスク
                            {% elif project_health.risk_level == 'high' %}高リスク
                            {% elif project_health.risk_level == 'critical' %}緊急対応必要
                            {% else %}不明
                            {% endif %}
                        </span>
                    </div>

                    <!-- 改善提案 -->
                    {% if project_health.recommendations %}
                    <div class="text-start">
                        <strong>改善提案:</strong>
                        <ul class="mt-2 mb-0">
                            {% for rec in project_health.recommendations %}
                            <li class="small">{{ rec }}</li>
                            {% endfor %}
                        </ul>
                    </div>
                    {% endif %}
                </div>
            </div>
        </div>
    </div>

    <div class="row">
        <!-- ステータス分布 -->
        <div class="col-md-6">
            <div class="card mb-4">
                <div class="card-header">
                    <h5 class="mb-0">📊 ステータス分布</h5>
                </div>
                <div class="card-body">
                    <canvas id="statusChart" width="400" height="300"></canvas>
                </div>
            </div>
        </div>

        <!-- 完了傾向グラフ -->
        <div class="col-md-6">
            <div class="card mb-4">
                <div class="card-header">
                    <h5 class="mb-0">📈 完了傾向 ({{ selected_days }}日間)</h5>
                </div>
                <div class="card-body">
                    <canvas id="completionTrendChart" width="400" height="300"></canvas>
                </div>
            </div>
        </div>
    </div>
</div>

<!-- Chart.js スクリプト -->
<script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
<script>
// ステータス分布チャート
const statusData = {{ status_distribution | tojson }};
const statusLabels = Object.keys(statusData);
const statusValues = Object.values(statusData);

new Chart(document.getElementById('statusChart'), {
    type: 'doughnut',
    data: {
        labels: statusLabels,
        datasets: [{
            data: statusValues,
            backgroundColor: [
                '#6c757d', // 未着手: secondary
                '#0d6efd', // 進行中: primary
                '#198754', // 完了: success
                '#ffc107', // 保留: warning
                '#dc3545', // ブロック: danger
                '#0dcaf0', // レビュー待ち: info
                '#f8f9fa', // テスト中: light
                '#dc3545'  // 差し戻し: danger
            ]
        }]
    },
    options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
            legend: {
                position: 'bottom'
            }
        }
    }
});

// 完了傾向チャート（データをAPIから取得）
fetch(`/reports/api/completion-trend?days={{ selected_days }}&user_id={{ selected_user_id or '' }}&project_id={{ selected_project_id or '' }}`)
    .then(response => response.json())
    .then(data => {
        const dates = data.map(item => item.date);
        const completions = data.map(item => item.completed);

        new Chart(document.getElementById('completionTrendChart'), {
            type: 'line',
            data: {
                labels: dates,
                datasets: [{
                    label: '完了タスク数',
                    data: completions,
                    borderColor: '#198754',
                    backgroundColor: 'rgba(25, 135, 84, 0.1)',
                    fill: true,
                    tension: 0.4
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        display: false
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        ticks: {
                            stepSize: 1
                        }
                    }
                }
            }
        });
    })
    .catch(error => {
        console.error('完了傾向データの取得に失敗:', error);
    });
</script>
{% endblock %}
```

---

### ステップ 4: 生産性詳細レポートテンプレート

```html
<!-- app/templates/report/productivity.html -->
{% extends "base.html" %} {% block content %}
<div class="container mt-4">
  <div class="d-flex justify-content-between align-items-center mb-4">
    <h2>📈 生産性詳細レポート</h2>
    <div>
      {% if selected_user %}
      <span class="badge bg-info fs-6">{{ selected_user.name }}</span>
      {% endif %}
      <a
        href="{{ url_for('report.index') }}"
        class="btn btn-outline-secondary ms-2"
      >
        <i class="fas fa-arrow-left"></i> ダッシュボードに戻る
      </a>
    </div>
  </div>

  <!-- 期間比較 -->
  <div class="row">
    {% for period, stats in productivity_comparison.items() %}
    <div class="col-md-4">
      <div class="card mb-4">
        <div class="card-header">
          <h6 class="mb-0">
            {% if period == '7days' %}過去7日間 {% elif period == '30days'
            %}過去30日間 {% elif period == '90days' %}過去90日間 {% endif %}
          </h6>
        </div>
        <div class="card-body">
          <div class="row text-center">
            <div class="col-6 mb-3">
              <div class="h4 mb-0">{{ stats.total_tasks }}</div>
              <div class="small text-muted">総タスク数</div>
            </div>
            <div class="col-6 mb-3">
              <div class="h4 mb-0 text-success">
                {{ stats.completed_tasks }}
              </div>
              <div class="small text-muted">完了済み</div>
            </div>
            <div class="col-6">
              <div class="h4 mb-0 text-primary">
                {{ stats.completion_rate }}%
              </div>
              <div class="small text-muted">完了率</div>
            </div>
            <div class="col-6">
              <div class="h4 mb-0 text-info">
                {{ stats.avg_completion_time }}
              </div>
              <div class="small text-muted">平均完了日数</div>
            </div>
          </div>

          <!-- 完了率プログレスバー -->
          <div class="progress mt-3">
            <div
              class="progress-bar bg-success"
              style="width: {{ stats.completion_rate }}%"
            ></div>
          </div>

          <!-- 期限内完了率 -->
          {% if stats.on_time_completion_rate > 0 %}
          <div class="mt-3">
            <div class="d-flex justify-content-between mb-1">
              <span class="small">期限内完了率</span>
              <span class="small">{{ stats.on_time_completion_rate }}%</span>
            </div>
            <div class="progress">
              <div
                class="progress-bar bg-info"
                style="width: {{ stats.on_time_completion_rate }}%"
              ></div>
            </div>
          </div>
          {% endif %}
        </div>
      </div>
    </div>
    {% endfor %}
  </div>

  <!-- パフォーマンス分析 -->
  <div class="card mb-4">
    <div class="card-header">
      <h5 class="mb-0">🎯 パフォーマンス分析</h5>
    </div>
    <div class="card-body">
      <div class="row">
        <div class="col-md-6">
          <h6>改善されている点</h6>
          <ul class="text-success">
            {% set latest = productivity_comparison['7days'] %} {% set month =
            productivity_comparison['30days'] %} {% if latest.completion_rate >
            month.completion_rate %}
            <li>
              完了率が向上しています ({{ month.completion_rate }}% → {{
              latest.completion_rate }}%)
            </li>
            {% endif %} {% if latest.avg_completion_time <
            month.avg_completion_time and month.avg_completion_time > 0 %}
            <li>
              タスク完了速度が向上しています ({{ month.avg_completion_time }}日
              → {{ latest.avg_completion_time }}日)
            </li>
            {% endif %} {% if latest.on_time_completion_rate >
            month.on_time_completion_rate %}
            <li>期限内完了率が向上しています</li>
            {% endif %}
          </ul>
        </div>

        <div class="col-md-6">
          <h6>注意が必要な点</h6>
          <ul class="text-warning">
            {% if latest.completion_rate < month.completion_rate %}
            <li>
              完了率が低下しています ({{ month.completion_rate }}% → {{
              latest.completion_rate }}%)
            </li>
            {% endif %} {% if latest.avg_completion_time >
            month.avg_completion_time and latest.avg_completion_time > 0 %}
            <li>タスク完了に時間がかかるようになっています</li>
            {% endif %} {% if latest.overdue_tasks > 0 %}
            <li>{{ latest.overdue_tasks }}件の期限切れタスクがあります</li>
            {% endif %}
          </ul>
        </div>
      </div>
    </div>
  </div>

  <!-- 推奨アクション -->
  <div class="card">
    <div class="card-header">
      <h5 class="mb-0">💡 推奨アクション</h5>
    </div>
    <div class="card-body">
      {% set latest = productivity_comparison['7days'] %} {% if
      latest.completion_rate < 70 %}
      <div class="alert alert-warning">
        <strong>完了率向上が必要:</strong>
        タスクの優先順位を見直し、重要なタスクに集中することをお勧めします。
      </div>
      {% endif %} {% if latest.avg_completion_time > 5 %}
      <div class="alert alert-info">
        <strong>効率改善の機会:</strong>
        タスクを細分化し、1日〜2日で完了できるサイズに調整することを検討してください。
      </div>
      {% endif %} {% if latest.overdue_tasks > 0 %}
      <div class="alert alert-danger">
        <strong>緊急対応必要:</strong>
        期限切れタスクの対応を最優先で行ってください。
      </div>
      {% endif %} {% if latest.completion_rate >= 80 and
      latest.on_time_completion_rate >= 80 %}
      <div class="alert alert-success">
        <strong>素晴らしいパフォーマンス!</strong>
        現在のペースを維持し、チームメンバーとベストプラクティスを共有することをお勧めします。
      </div>
      {% endif %}
    </div>
  </div>
</div>
{% endblock %}
```

---

### ステップ 5: ナビゲーションにレポート追加

```html
<!-- app/templates/base.html のナビゲーション部分を更新 -->
<li class="nav-item dropdown">
  <a
    class="nav-link dropdown-toggle"
    href="#"
    role="button"
    data-bs-toggle="dropdown"
    aria-expanded="false"
  >
    📊 レポート
  </a>
  <ul class="dropdown-menu">
    <li>
      <a class="dropdown-item" href="{{ url_for('report.index') }}">
        <i class="fas fa-chart-line me-2"></i>ダッシュボード
      </a>
    </li>
    <li>
      <a class="dropdown-item" href="{{ url_for('report.productivity') }}">
        <i class="fas fa-chart-bar me-2"></i>生産性レポート
      </a>
    </li>
    <li>
      <a class="dropdown-item" href="{{ url_for('report.project_health') }}">
        <i class="fas fa-heartbeat me-2"></i>プロジェクト健康度
      </a>
    </li>
    <li><hr class="dropdown-divider" /></li>
    <li>
      <a class="dropdown-item" href="{{ url_for('report.export') }}">
        <i class="fas fa-download me-2"></i>CSVエクスポート
      </a>
    </li>
  </ul>
</li>
```

---

## ポイント解説

<div class="concept-box">

**📊 レポートシステムの活用価値**

1. **データドリブン意思決定**: 感覚ではなく数値による客観的判断
2. **早期問題発見**: ボトルネックやリスクの事前察知
3. **継続的改善**: 定期的な振り返りによる改善サイクル
4. **チーム透明性**: 進捗状況の可視化と共有

</div>

---

<div class="checkpoint">

**✅ 動作確認のチェックポイント**

1. レポートダッシュボードが正常に表示されるか
2. フィルター機能が正しく動作するか
3. グラフが適切にデータを表示するか
4. CSV エクスポートが正常に動作するか

</div>

---

## 今日の成果

```bash
# サーバー起動
task run
```

**確認すること:**

1. http://localhost:5000/reports でレポートダッシュボードが表示される
2. 期間やユーザーでフィルターが正常に動作する
3. グラフやチャートが適切にデータを表示する
4. CSV エクスポート機能が動作する

---

## まとめ

- **可視化**: プロジェクトの進捗と健康状態の数値化
- **分析**: 生産性とボトルネックの客観的評価
- **改善**: データに基づいた具体的な改善提案
- **エクスポート**: 外部ツールとの連携や保存機能

**明日**: 基本権限管理でセキュリティとアクセス制御を強化！

---

**✅ 作業レポート機能完成！データドリブンなプロジェクト管理が可能になりました！**
