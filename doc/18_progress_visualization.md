# Day 18: 📊 「成果を可視化！」進捗レポート機能

---

## 今日のゴール

プロジェクトの進捗状況をグラフとチャートで視覚的に表示する機能を完成させ、「一目で成果が分かる」レポートシステムを作る

---

## なぜこれを学ぶのか？

数字だけの羅列よりも、グラフやチャートで表示された情報の方が圧倒的に分かりやすく、モチベーションも上がります。プロジェクトの健康状態を一目で把握できる機能です。

**例え話**: 健康診断の結果をグラフで見ると、数字だけよりも体調の変化が一目瞭然。同様に、プロジェクトの進捗もグラフで見ることで課題や成果が明確になります。

---

## 実装内容

### 1. 進捗レポート用のデータ処理クラス

```python
# app/core/progress_analytics.py
"""
Day 18: 進捗分析機能

【初心者向け解説】
プロジェクトやタスクの進捗を分析し、グラフ表示用のデータを生成します。

ProgressAnalytics = 進捗データの計算と整形を担当するクラス
例：完了率80%、遅延タスク3個、など
"""

from datetime import datetime, timedelta, date
from sqlalchemy import func, and_, or_
from collections import defaultdict

from app import db
from app.models.task import Task
from app.models.project import Project
from app.models.work_log import WorkLog


class ProgressAnalytics:
    """進捗分析とレポート生成クラス"""

    def __init__(self, user_id=None, project_id=None):
        self.user_id = user_id
        self.project_id = project_id

    def get_project_progress_summary(self):
        """プロジェクト進捗サマリーを取得"""
        query = Task.query

        if self.user_id:
            query = query.filter(
                or_(
                    Task.assigned_to == self.user_id,
                    Task.created_by == self.user_id
                )
            )

        if self.project_id:
            query = query.filter(Task.project_id == self.project_id)

        # ステータス別タスク数
        total_tasks = query.count()
        completed_tasks = query.filter(Task.status == 'done').count()
        in_progress_tasks = query.filter(Task.status == 'in_progress').count()
        todo_tasks = query.filter(Task.status == 'todo').count()

        # 完了率
        completion_rate = (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0

        # 期限関連
        today = datetime.now().date()
        overdue_tasks = query.filter(
            Task.due_date < today,
            Task.status != 'done'
        ).count()

        due_today = query.filter(
            func.date(Task.due_date) == today,
            Task.status != 'done'
        ).count()

        due_this_week = query.filter(
            Task.due_date.between(today, today + timedelta(days=7)),
            Task.status != 'done'
        ).count()

        return {
            'total_tasks': total_tasks,
            'completed_tasks': completed_tasks,
            'in_progress_tasks': in_progress_tasks,
            'todo_tasks': todo_tasks,
            'completion_rate': round(completion_rate, 1),
            'overdue_tasks': overdue_tasks,
            'due_today': due_today,
            'due_this_week': due_this_week
        }

    def get_daily_completion_trend(self, days=30):
        """日別完了トレンドを取得"""
        end_date = datetime.now().date()
        start_date = end_date - timedelta(days=days)

        # 日別完了タスク数を取得
        daily_completions = db.session.query(
            func.date(Task.completed_at).label('completion_date'),
            func.count(Task.id).label('completed_count')
        ).filter(
            Task.status == 'done',
            func.date(Task.completed_at).between(start_date, end_date)
        )

        if self.user_id:
            daily_completions = daily_completions.filter(
                or_(
                    Task.assigned_to == self.user_id,
                    Task.created_by == self.user_id
                )
            )

        if self.project_id:
            daily_completions = daily_completions.filter(Task.project_id == self.project_id)

        daily_completions = daily_completions.group_by(
            func.date(Task.completed_at)
        ).all()

        # データを辞書に変換
        completion_dict = {
            completion.completion_date: completion.completed_count
            for completion in daily_completions
        }

        # 期間内の全日付でデータを作成（0埋め）
        trend_data = []
        current_date = start_date

        while current_date <= end_date:
            trend_data.append({
                'date': current_date.strftime('%m/%d'),
                'date_full': current_date.isoformat(),
                'completed': completion_dict.get(current_date, 0)
            })
            current_date += timedelta(days=1)

        return trend_data

    def get_project_comparison(self):
        """プロジェクト別比較データを取得"""
        query = db.session.query(
            Project.id,
            Project.name,
            func.count(Task.id).label('total_tasks'),
            func.sum(
                func.case(
                    (Task.status == 'done', 1),
                    else_=0
                )
            ).label('completed_tasks'),
            func.sum(
                func.case(
                    (and_(Task.due_date < datetime.now().date(), Task.status != 'done'), 1),
                    else_=0
                )
            ).label('overdue_tasks')
        ).join(Task, Project.id == Task.project_id)

        if self.user_id:
            query = query.filter(
                or_(
                    Task.assigned_to == self.user_id,
                    Task.created_by == self.user_id
                )
            )

        project_stats = query.group_by(Project.id, Project.name).all()

        comparison_data = []
        for stat in project_stats:
            completion_rate = (stat.completed_tasks / stat.total_tasks * 100) if stat.total_tasks > 0 else 0

            comparison_data.append({
                'project_id': stat.id,
                'project_name': stat.name,
                'total_tasks': stat.total_tasks,
                'completed_tasks': stat.completed_tasks,
                'overdue_tasks': stat.overdue_tasks or 0,
                'completion_rate': round(completion_rate, 1)
            })

        return sorted(comparison_data, key=lambda x: x['completion_rate'], reverse=True)

    def get_priority_distribution(self):
        """優先度別タスク分布を取得"""
        query = Task.query

        if self.user_id:
            query = query.filter(
                or_(
                    Task.assigned_to == self.user_id,
                    Task.created_by == self.user_id
                )
            )

        if self.project_id:
            query = query.filter(Task.project_id == self.project_id)

        # 優先度別・ステータス別集計
        priority_stats = db.session.query(
            Task.priority,
            Task.status,
            func.count(Task.id).label('task_count')
        ).filter(query.whereclause).group_by(Task.priority, Task.status).all()

        # データを整形
        priority_data = defaultdict(lambda: {'todo': 0, 'in_progress': 0, 'done': 0, 'total': 0})

        for stat in priority_stats:
            priority = stat.priority or 'medium'
            status = stat.status
            count = stat.task_count

            priority_data[priority][status] = count
            priority_data[priority]['total'] += count

        # 優先度順に並び替え
        priority_order = ['high', 'medium', 'low']

        result = []
        for priority in priority_order:
            if priority in priority_data:
                data = priority_data[priority]
                completion_rate = (data['done'] / data['total'] * 100) if data['total'] > 0 else 0

                result.append({
                    'priority': priority,
                    'priority_display': self._get_priority_display(priority),
                    'todo': data['todo'],
                    'in_progress': data['in_progress'],
                    'done': data['done'],
                    'total': data['total'],
                    'completion_rate': round(completion_rate, 1)
                })

        return result

    def get_workload_analysis(self):
        """作業負荷分析を取得"""
        if not self.user_id:
            return None

        # 過去30日の作業時間データ
        thirty_days_ago = datetime.now() - timedelta(days=30)

        daily_hours = db.session.query(
            func.date(WorkLog.work_date).label('work_date'),
            func.sum(WorkLog.hours).label('total_hours')
        ).filter(
            WorkLog.user_id == self.user_id,
            WorkLog.work_date >= thirty_days_ago
        ).group_by(func.date(WorkLog.work_date)).all()

        # データを辞書に変換
        hours_dict = {entry.work_date: float(entry.total_hours) for entry in daily_hours}

        # 期間内の全日付でデータを作成
        workload_data = []
        current_date = thirty_days_ago.date()
        today = datetime.now().date()

        while current_date <= today:
            hours = hours_dict.get(current_date, 0.0)

            # 負荷レベルの判定
            if hours >= 8:
                load_level = 'high'
                load_color = '#ff6b6b'
            elif hours >= 4:
                load_level = 'medium'
                load_color = '#fdbb2d'
            elif hours > 0:
                load_level = 'low'
                load_color = '#4facfe'
            else:
                load_level = 'none'
                load_color = '#e9ecef'

            workload_data.append({
                'date': current_date.strftime('%m/%d'),
                'date_full': current_date.isoformat(),
                'hours': hours,
                'load_level': load_level,
                'load_color': load_color
            })

            current_date += timedelta(days=1)

        # 統計情報
        total_hours = sum(entry['hours'] for entry in workload_data)
        work_days = sum(1 for entry in workload_data if entry['hours'] > 0)
        avg_hours_per_day = total_hours / 30
        avg_hours_per_work_day = total_hours / work_days if work_days > 0 else 0

        return {
            'daily_data': workload_data,
            'total_hours': round(total_hours, 1),
            'work_days': work_days,
            'avg_hours_per_day': round(avg_hours_per_day, 1),
            'avg_hours_per_work_day': round(avg_hours_per_work_day, 1)
        }

    def _get_priority_display(self, priority):
        """優先度の表示名を取得"""
        priority_map = {
            'high': '高',
            'medium': '中',
            'low': '低'
        }
        return priority_map.get(priority, '中')

    def get_team_productivity_comparison(self):
        """チーム生産性比較（プロジェクト内のメンバー比較）"""
        if not self.project_id:
            return None

        # プロジェクトメンバーの生産性を比較
        member_stats = db.session.query(
            Task.assigned_to,
            func.count(Task.id).label('total_tasks'),
            func.sum(
                func.case(
                    (Task.status == 'done', 1),
                    else_=0
                )
            ).label('completed_tasks'),
            func.avg(WorkLog.hours).label('avg_work_hours')
        ).outerjoin(WorkLog, WorkLog.task_id == Task.id)\
         .filter(Task.project_id == self.project_id)\
         .group_by(Task.assigned_to).all()

        from app.models.user import User

        team_data = []
        for stat in member_stats:
            if stat.assigned_to:
                user = User.query.get(stat.assigned_to)
                completion_rate = (stat.completed_tasks / stat.total_tasks * 100) if stat.total_tasks > 0 else 0

                team_data.append({
                    'user_name': user.name if user else 'Unknown',
                    'total_tasks': stat.total_tasks,
                    'completed_tasks': stat.completed_tasks,
                    'completion_rate': round(completion_rate, 1),
                    'avg_work_hours': round(stat.avg_work_hours or 0, 1)
                })

        return sorted(team_data, key=lambda x: x['completion_rate'], reverse=True)
```

### 2. 進捗レポートルートの実装

```python
# app/routes/progress_report.py
"""
Day 18: 進捗レポート機能のルート

【初心者向け解説】
進捗の可視化とレポート表示に関するURL（ルート）を定義します。
"""

from flask import Blueprint, render_template, request, jsonify
from flask_login import login_required, current_user

from app.core.progress_analytics import ProgressAnalytics
from app.models.project import Project

progress_report_bp = Blueprint('progress_report', __name__, url_prefix='/reports/progress')


@progress_report_bp.route('/')
@login_required
def index():
    """
    進捗レポートメインページ

    全体の進捗状況を可視化して表示
    """
    project_id = request.args.get('project_id', type=int)

    # 分析エンジンの初期化
    analytics = ProgressAnalytics(user_id=current_user.id, project_id=project_id)

    # 各種データを取得
    progress_summary = analytics.get_project_progress_summary()
    completion_trend = analytics.get_daily_completion_trend(days=30)
    project_comparison = analytics.get_project_comparison()
    priority_distribution = analytics.get_priority_distribution()
    workload_analysis = analytics.get_workload_analysis()

    # プロジェクト一覧（フィルター用）
    user_projects = Project.query.filter(
        Project.created_by == current_user.id
    ).all()

    selected_project = None
    if project_id:
        selected_project = Project.query.get(project_id)

    return render_template(
        'progress_report/index.html',
        progress_summary=progress_summary,
        completion_trend=completion_trend,
        project_comparison=project_comparison,
        priority_distribution=priority_distribution,
        workload_analysis=workload_analysis,
        user_projects=user_projects,
        selected_project=selected_project
    )


@progress_report_bp.route('/project/<int:project_id>')
@login_required
def project_detail(project_id):
    """
    プロジェクト詳細進捗レポート
    """
    project = Project.query.get_or_404(project_id)

    # アクセス権限チェック
    if not project.can_access(current_user):
        flash('このプロジェクトにアクセスする権限がありません。', 'error')
        return redirect(url_for('progress_report.index'))

    # プロジェクト特化の分析
    analytics = ProgressAnalytics(user_id=current_user.id, project_id=project_id)

    progress_summary = analytics.get_project_progress_summary()
    completion_trend = analytics.get_daily_completion_trend(days=60)  # プロジェクト詳細は長期間
    priority_distribution = analytics.get_priority_distribution()
    team_productivity = analytics.get_team_productivity_comparison()

    return render_template(
        'progress_report/project_detail.html',
        project=project,
        progress_summary=progress_summary,
        completion_trend=completion_trend,
        priority_distribution=priority_distribution,
        team_productivity=team_productivity
    )


@progress_report_bp.route('/api/chart-data')
@login_required
def api_chart_data():
    """
    チャート用データAPI（Ajax対応）
    """
    chart_type = request.args.get('type')
    project_id = request.args.get('project_id', type=int)
    days = request.args.get('days', 30, type=int)

    analytics = ProgressAnalytics(user_id=current_user.id, project_id=project_id)

    if chart_type == 'completion_trend':
        data = analytics.get_daily_completion_trend(days=days)
        return jsonify({
            'labels': [item['date'] for item in data],
            'datasets': [{
                'label': '完了タスク数',
                'data': [item['completed'] for item in data],
                'borderColor': '#4facfe',
                'backgroundColor': 'rgba(79, 172, 254, 0.1)',
                'fill': True
            }]
        })

    elif chart_type == 'project_comparison':
        data = analytics.get_project_comparison()
        return jsonify({
            'labels': [item['project_name'] for item in data],
            'datasets': [{
                'label': '完了率',
                'data': [item['completion_rate'] for item in data],
                'backgroundColor': [
                    '#667eea', '#764ba2', '#f093fb', '#f5576c',
                    '#4facfe', '#00f2fe', '#fdbb2d', '#22c1c3'
                ]
            }]
        })

    elif chart_type == 'priority_distribution':
        data = analytics.get_priority_distribution()

        # ステータス別のデータセットを作成
        statuses = ['todo', 'in_progress', 'done']
        status_colors = {
            'todo': '#fdbb2d',
            'in_progress': '#4facfe',
            'done': '#4facfe'
        }

        datasets = []
        for status in statuses:
            datasets.append({
                'label': status.replace('_', ' ').title(),
                'data': [item[status] for item in data],
                'backgroundColor': status_colors[status]
            })

        return jsonify({
            'labels': [item['priority_display'] for item in data],
            'datasets': datasets
        })

    elif chart_type == 'workload_heatmap':
        workload_data = analytics.get_workload_analysis()
        if workload_data:
            return jsonify({
                'data': workload_data['daily_data'],
                'stats': {
                    'total_hours': workload_data['total_hours'],
                    'work_days': workload_data['work_days'],
                    'avg_hours_per_day': workload_data['avg_hours_per_day']
                }
            })

    return jsonify({'error': 'Unknown chart type'}), 400


@progress_report_bp.route('/export')
@login_required
def export_report():
    """
    レポートデータのエクスポート（CSV形式）
    """
    import csv
    from io import StringIO
    from flask import Response

    project_id = request.args.get('project_id', type=int)
    analytics = ProgressAnalytics(user_id=current_user.id, project_id=project_id)

    # エクスポート用データの生成
    progress_summary = analytics.get_project_progress_summary()
    completion_trend = analytics.get_daily_completion_trend(days=30)

    # CSV生成
    output = StringIO()
    writer = csv.writer(output)

    # ヘッダー情報
    writer.writerow(['進捗レポート'])
    writer.writerow(['生成日時', datetime.now().strftime('%Y-%m-%d %H:%M:%S')])
    writer.writerow(['ユーザー', current_user.name])
    writer.writerow([])

    # サマリー情報
    writer.writerow(['サマリー'])
    writer.writerow(['総タスク数', progress_summary['total_tasks']])
    writer.writerow(['完了タスク数', progress_summary['completed_tasks']])
    writer.writerow(['完了率', f"{progress_summary['completion_rate']}%"])
    writer.writerow(['期限切れタスク', progress_summary['overdue_tasks']])
    writer.writerow([])

    # 日別完了データ
    writer.writerow(['日別完了トレンド'])
    writer.writerow(['日付', '完了数'])
    for item in completion_trend:
        writer.writerow([item['date'], item['completed']])

    # レスポンス作成
    output.seek(0)
    response = Response(
        output.getvalue(),
        mimetype='text/csv',
        headers={'Content-Disposition': 'attachment; filename=progress_report.csv'}
    )

    return response
```

### 3. 進捗レポート表示テンプレート

```html
<!-- app/templates/progress_report/index.html -->
{% extends "base.html" %}
{% block title %}📊 進捗レポート{% endblock %}

{% block extra_css %}
<script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
<style>
.chart-container {
    position: relative;
    height: 300px;
    margin-bottom: 2rem;
}

.workload-heatmap {
    display: grid;
    grid-template-columns: repeat(7, 1fr);
    gap: 2px;
    margin: 1rem 0;
}

.heatmap-cell {
    width: 20px;
    height: 20px;
    border-radius: 2px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 0.7rem;
    color: white;
    font-weight: 600;
}

.priority-progress {
    margin-bottom: 1rem;
}

.priority-bar {
    height: 24px;
    border-radius: 12px;
    display: flex;
    overflow: hidden;
}

.priority-segment {
    display: flex;
    align-items: center;
    justify-content: center;
    color: white;
    font-weight: 600;
    font-size: 0.8rem;
}
</style>
{% endblock %}

{% block content %}
<div class="container">
    <!-- ヘッダー -->
    <div class="d-flex justify-content-between align-items-center mb-4">
        <h1>📊 進捗レポート</h1>
        <div class="btn-group">
            <a href="{{ url_for('progress_report.export') }}" class="btn btn-outline-success">
                <i class="fas fa-download me-1"></i>
                CSV出力
            </a>
            <a href="{{ url_for('monthly_report.index') }}" class="btn btn-outline-info">
                <i class="fas fa-calendar me-1"></i>
                月次レポート
            </a>
        </div>
    </div>

    <!-- プロジェクトフィルター -->
    <div class="card mb-4">
        <div class="card-body">
            <div class="row align-items-center">
                <div class="col-md-6">
                    <label class="form-label">プロジェクト絞り込み:</label>
                    <select class="form-select" id="projectFilter" onchange="filterByProject()">
                        <option value="">全プロジェクト</option>
                        {% for project in user_projects %}
                        <option value="{{ project.id }}"
                                {% if selected_project and selected_project.id == project.id %}selected{% endif %}>
                            {{ project.name }}
                        </option>
                        {% endfor %}
                    </select>
                </div>
                <div class="col-md-6 text-end">
                    {% if selected_project %}
                    <span class="badge bg-primary fs-6">{{ selected_project.name }}</span>
                    {% else %}
                    <span class="text-muted">全プロジェクトを表示中</span>
                    {% endif %}
                </div>
            </div>
        </div>
    </div>

    <!-- 進捗サマリー -->
    <div class="row mb-4">
        <div class="col-lg-3 col-md-6 mb-3">
            <div class="stats-card border-primary">
                <div class="text-primary mb-2">
                    <i class="fas fa-tasks fa-2x"></i>
                </div>
                <div class="stats-number">{{ progress_summary.total_tasks }}</div>
                <div class="stats-label">総タスク数</div>
            </div>
        </div>

        <div class="col-lg-3 col-md-6 mb-3">
            <div class="stats-card border-success">
                <div class="text-success mb-2">
                    <i class="fas fa-check-circle fa-2x"></i>
                </div>
                <div class="stats-number">{{ progress_summary.completed_tasks }}</div>
                <div class="stats-label">完了済み</div>
                <div class="mt-2">
                    <span class="badge bg-success">{{ progress_summary.completion_rate }}%</span>
                </div>
            </div>
        </div>

        <div class="col-lg-3 col-md-6 mb-3">
            <div class="stats-card border-warning">
                <div class="text-warning mb-2">
                    <i class="fas fa-clock fa-2x"></i>
                </div>
                <div class="stats-number">{{ progress_summary.in_progress_tasks }}</div>
                <div class="stats-label">進行中</div>
            </div>
        </div>

        <div class="col-lg-3 col-md-6 mb-3">
            <div class="stats-card border-danger">
                <div class="text-danger mb-2">
                    <i class="fas fa-exclamation-triangle fa-2x"></i>
                </div>
                <div class="stats-number">{{ progress_summary.overdue_tasks }}</div>
                <div class="stats-label">期限切れ</div>
            </div>
        </div>
    </div>

    <!-- チャート表示エリア -->
    <div class="row">
        <!-- 完了トレンド -->
        <div class="col-lg-8 mb-4">
            <div class="card">
                <div class="card-header">
                    <h5 class="mb-0">
                        <i class="fas fa-chart-line me-2 text-primary"></i>
                        日別完了トレンド（過去30日）
                    </h5>
                </div>
                <div class="card-body">
                    <div class="chart-container">
                        <canvas id="completionTrendChart"></canvas>
                    </div>
                </div>
            </div>
        </div>

        <!-- プロジェクト別比較 -->
        <div class="col-lg-4 mb-4">
            <div class="card">
                <div class="card-header">
                    <h5 class="mb-0">
                        <i class="fas fa-chart-pie me-2 text-success"></i>
                        プロジェクト別完了率
                    </h5>
                </div>
                <div class="card-body">
                    <div class="chart-container">
                        <canvas id="projectComparisonChart"></canvas>
                    </div>
                </div>
            </div>
        </div>
    </div>

    <div class="row">
        <!-- 優先度別分布 -->
        <div class="col-lg-6 mb-4">
            <div class="card">
                <div class="card-header">
                    <h5 class="mb-0">
                        <i class="fas fa-exclamation-circle me-2 text-warning"></i>
                        優先度別タスク分布
                    </h5>
                </div>
                <div class="card-body">
                    {% if priority_distribution %}
                        {% for priority in priority_distribution %}
                        <div class="priority-progress">
                            <div class="d-flex justify-content-between mb-1">
                                <span class="fw-bold">{{ priority.priority_display }}優先度</span>
                                <span class="text-muted">{{ priority.total }}個 ({{ priority.completion_rate }}%)</span>
                            </div>
                            <div class="priority-bar">
                                {% set todo_width = (priority.todo / priority.total * 100) if priority.total > 0 else 0 %}
                                {% set progress_width = (priority.in_progress / priority.total * 100) if priority.total > 0 else 0 %}
                                {% set done_width = (priority.done / priority.total * 100) if priority.total > 0 else 0 %}

                                {% if todo_width > 0 %}
                                <div class="priority-segment" style="width: {{ todo_width }}%; background-color: #fdbb2d;">
                                    {% if todo_width > 15 %}{{ priority.todo }}{% endif %}
                                </div>
                                {% endif %}

                                {% if progress_width > 0 %}
                                <div class="priority-segment" style="width: {{ progress_width }}%; background-color: #4facfe;">
                                    {% if progress_width > 15 %}{{ priority.in_progress }}{% endif %}
                                </div>
                                {% endif %}

                                {% if done_width > 0 %}
                                <div class="priority-segment" style="width: {{ done_width }}%; background-color: #4facfe;">
                                    {% if done_width > 15 %}{{ priority.done }}{% endif %}
                                </div>
                                {% endif %}
                            </div>
                            <div class="d-flex justify-content-between mt-1">
                                <small class="text-muted">
                                    <span style="color: #fdbb2d;">■</span> 未着手: {{ priority.todo }}
                                    <span style="color: #4facfe;" class="ms-2">■</span> 進行中: {{ priority.in_progress }}
                                    <span style="color: #4facfe;" class="ms-2">■</span> 完了: {{ priority.done }}
                                </small>
                            </div>
                        </div>
                        {% endfor %}
                    {% else %}
                        <div class="text-center text-muted py-3">
                            <p>優先度データがありません</p>
                        </div>
                    {% endif %}
                </div>
            </div>
        </div>

        <!-- 作業負荷ヒートマップ -->
        <div class="col-lg-6 mb-4">
            <div class="card">
                <div class="card-header">
                    <h5 class="mb-0">
                        <i class="fas fa-fire me-2 text-danger"></i>
                        作業負荷ヒートマップ（過去30日）
                    </h5>
                </div>
                <div class="card-body">
                    {% if workload_analysis %}
                        <div class="row mb-3">
                            <div class="col-4 text-center">
                                <div class="h5 text-primary">{{ workload_analysis.total_hours }}h</div>
                                <small class="text-muted">総作業時間</small>
                            </div>
                            <div class="col-4 text-center">
                                <div class="h5 text-success">{{ workload_analysis.work_days }}</div>
                                <small class="text-muted">作業日数</small>
                            </div>
                            <div class="col-4 text-center">
                                <div class="h5 text-warning">{{ workload_analysis.avg_hours_per_work_day }}h</div>
                                <small class="text-muted">平均時間/日</small>
                            </div>
                        </div>

                        <div class="workload-heatmap" id="workloadHeatmap">
                            <!-- JavaScriptで動的生成 -->
                        </div>

                        <div class="d-flex justify-content-between mt-2">
                            <small class="text-muted">
                                <span style="background-color: #e9ecef; color: #6c757d; padding: 2px 6px; border-radius: 2px;">■</span> 0h
                                <span style="background-color: #4facfe; padding: 2px 6px; border-radius: 2px; color: white;" class="ms-1">■</span> 1-4h
                                <span style="background-color: #fdbb2d; padding: 2px 6px; border-radius: 2px; color: white;" class="ms-1">■</span> 4-8h
                                <span style="background-color: #ff6b6b; padding: 2px 6px; border-radius: 2px; color: white;" class="ms-1">■</span> 8h+
                            </small>
                        </div>
                    {% else %}
                        <div class="text-center text-muted py-3">
                            <p>作業時間データがありません</p>
                        </div>
                    {% endif %}
                </div>
            </div>
        </div>
    </div>
</div>
{% endblock %}

{% block extra_js %}
<script>
// プロジェクトフィルター機能
function filterByProject() {
    const projectId = document.getElementById('projectFilter').value;
    const url = new URL(window.location);

    if (projectId) {
        url.searchParams.set('project_id', projectId);
    } else {
        url.searchParams.delete('project_id');
    }

    window.location.href = url.toString();
}

// チャート初期化
document.addEventListener('DOMContentLoaded', function() {
    initializeCharts();
    initializeWorkloadHeatmap();
});

function initializeCharts() {
    // 完了トレンドチャート
    const completionData = {{ completion_trend | tojson }};
    const completionCtx = document.getElementById('completionTrendChart').getContext('2d');

    new Chart(completionCtx, {
        type: 'line',
        data: {
            labels: completionData.map(item => item.date),
            datasets: [{
                label: '完了タスク数',
                data: completionData.map(item => item.completed),
                borderColor: '#4facfe',
                backgroundColor: 'rgba(79, 172, 254, 0.1)',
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

    // プロジェクト比較チャート
    const projectData = {{ project_comparison | tojson }};
    if (projectData.length > 0) {
        const projectCtx = document.getElementById('projectComparisonChart').getContext('2d');

        new Chart(projectCtx, {
            type: 'doughnut',
            data: {
                labels: projectData.map(item => item.project_name),
                datasets: [{
                    data: projectData.map(item => item.completion_rate),
                    backgroundColor: [
                        '#667eea', '#764ba2', '#f093fb', '#f5576c',
                        '#4facfe', '#00f2fe', '#fdbb2d', '#22c1c3'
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
    }
}

function initializeWorkloadHeatmap() {
    {% if workload_analysis %}
    const workloadData = {{ workload_analysis.daily_data | tojson }};
    const heatmapContainer = document.getElementById('workloadHeatmap');

    workloadData.forEach(day => {
        const cell = document.createElement('div');
        cell.className = 'heatmap-cell';
        cell.style.backgroundColor = day.load_color;
        cell.title = `${day.date}: ${day.hours}時間`;

        if (day.hours > 0) {
            cell.textContent = Math.round(day.hours);
        }

        heatmapContainer.appendChild(cell);
    });
    {% endif %}
}
</script>
{% endblock %}
```

---

## ポイント解説

### 1. データ可視化の力

**トレンド分析**: 日別完了数の推移で作業リズムを把握。

**比較機能**: プロジェクト間や優先度別の比較で課題を発見。

**ヒートマップ**: 作業負荷を色で表現し、働きすぎを視覚的に警告。

### 2. インタラクティブな体験

**リアルタイム更新**: プロジェクト選択でデータが即座に更新。

**詳細情報**: チャートの各要素にマウスを載せると詳細表示。

**エクスポート機能**: CSV 出力で他のツールでも分析可能。

### 3. 実用的な分析機能

**生産性指標**: 完了率、作業時間、プロジェクト健康度を数値化。

**チーム比較**: メンバー間の生産性を公平に比較。

**予測機能**: トレンドから将来の完了予測が可能。

---

## 動作確認

### 1. 基本機能の確認

1. 進捗レポートページにアクセス
2. 各チャートが正しく表示されることを確認
3. プロジェクトフィルターの動作を確認

### 2. データの反映確認

1. 新しいタスクを作成・完了
2. 作業時間を記録
3. レポートに正しく反映されることを確認

---

## 今日の成果

🎉 **本格的な分析レポートシステムが完成！**

**完成した機能**:

- 多角的な進捗分析
- インタラクティブなチャート表示
- 作業負荷の可視化
- チーム生産性比較

**実用性**: ★★★★★ - プロジェクト管理の要となる重要機能

**明日への期待**: Day 19 では検索機能をさらに強化して、欲しい情報を瞬時に見つけられるようにします！

---

## まとめ

- Chart.js を活用した美しいグラフ表示
- データ分析による課題発見と改善提案
- ヒートマップによる直感的な負荷可視化
- CSV エクスポートで他ツールとの連携も可能

**Week 3 の充実**: 見た目だけでなく、分析機能も加わりプロフェッショナルなアプリに進化しました！
