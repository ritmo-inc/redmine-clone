# Day 12: 📊 頑張りを見える化！基本統計

## 🎯 今日の目標
**タスクの完了状況や進捗を数字とグラフで見える化して、頑張りを実感できるようにしよう！**

## 📖 今日学ぶこと

### 1. 基本統計の考え方
```
頑張りを見える化 = 数字 + グラフ

例えば：
- 完了したタスク数: 15個 ✅
- 進行中のタスク数: 3個 🔄
- 今週の完了率: 83% 📈
```

### 2. なぜ統計が大事なの？
- **📈 モチベーション向上**: 頑張りが数字で見えると嬉しい！
- **🎯 現状把握**: 今どれくらい進んでいるかがわかる
- **📅 計画立て**: 過去のペースから未来を予測できる
- **🏆 達成感**: グラフが上がると気持ちいい！

## 🛠️ 実装内容

### ステップ1: レポート用のBlueprint作成

まずは統計機能用のBlueprint（設計図）を作ります。

**app/routes/report.py**
```python
"""
レポート・統計機能のルート

【初心者向け解説】
このファイルでは、タスクやプロジェクトの統計情報を
計算して表示する機能を作ります。

統計 = データを数えたり、割合を計算したりすること
例：完了したタスクが10個中7個 → 70%完了
"""

from datetime import datetime, timedelta
from flask import Blueprint, render_template, request, jsonify
from flask_login import login_required, current_user
from sqlalchemy import func, and_, or_

from app.models.task import Task
from app.models.project import Project
from app import db

# Blueprint（機能のまとまり）を作成
report_bp = Blueprint('report', __name__, url_prefix='/report')

@report_bp.route('/')
@login_required
def index():
    """
    統計ダッシュボードのメインページ
    
    【ここで何をするの？】
    1. ユーザーのタスク統計を計算
    2. 期間別の進捗データを取得
    3. グラフ表示用のデータを準備
    """
    
    # === 基本統計の計算 ===
    
    # ユーザーがアクセスできるプロジェクトを取得
    user_projects = get_user_projects()
    project_ids = [p.id for p in user_projects]
    
    # タスクの基本統計
    stats = calculate_task_statistics(project_ids)
    
    # 今週の統計
    week_stats = calculate_week_statistics(project_ids)
    
    # 月別の進捗データ（グラフ用）
    monthly_data = calculate_monthly_progress(project_ids)
    
    # プロジェクト別統計
    project_stats = calculate_project_statistics(user_projects)
    
    return render_template('report/index.html',
                         stats=stats,
                         week_stats=week_stats,
                         monthly_data=monthly_data,
                         project_stats=project_stats)

@report_bp.route('/api/task-completion')
@login_required
def api_task_completion():
    """
    タスク完了状況のAPIエンドポイント
    
    【APIって何？】
    JavaScript（ブラウザの言語）が
    サーバーからデータをもらうための窓口
    
    戻り値例：
    {
        "labels": ["1月", "2月", "3月"],
        "completed": [5, 8, 12],
        "total": [10, 15, 15]
    }
    """
    
    # 期間の指定（デフォルト：過去6ヶ月）
    months = int(request.args.get('months', 6))
    
    user_projects = get_user_projects()
    project_ids = [p.id for p in user_projects]
    
    # 月別完了データを計算
    completion_data = calculate_completion_timeline(project_ids, months)
    
    return jsonify(completion_data)

@report_bp.route('/api/priority-distribution')
@login_required  
def api_priority_distribution():
    """
    優先度別タスク分布のAPIエンドポイント
    
    戻り値例：
    {
        "labels": ["低", "中", "高"],
        "data": [10, 15, 5],
        "colors": ["#28a745", "#ffc107", "#dc3545"]
    }
    """
    
    user_projects = get_user_projects()
    project_ids = [p.id for p in user_projects]
    
    priority_data = calculate_priority_distribution(project_ids)
    
    return jsonify(priority_data)

def get_user_projects():
    """
    現在のユーザーがアクセスできるプロジェクトを取得
    
    【アクセス制御とは？】
    ユーザーが見ていいデータと
    見てはいけないデータを分ける仕組み
    """
    if current_user.is_admin:
        # 管理者は全プロジェクトを見れる
        return Project.query.all()
    else:
        # 一般ユーザーは参加プロジェクトのみ
        return Project.query.filter(
            or_(
                Project.owner_id == current_user.id,
                Project.members.contains(current_user)
            )
        ).all()

def calculate_task_statistics(project_ids):
    """
    タスクの基本統計を計算
    
    【統計計算のコツ】
    1. 全体の数を数える
    2. 条件に合うものを数える
    3. 割合を計算する（◯個 ÷ 全体 × 100）
    """
    
    # 基本クエリ
    base_query = Task.query.filter(Task.project_id.in_(project_ids))
    
    # 全タスク数
    total_tasks = base_query.count()
    
    # ステータス別カウント
    todo_tasks = base_query.filter(Task.status == 'todo').count()
    in_progress_tasks = base_query.filter(Task.status == 'in_progress').count()
    done_tasks = base_query.filter(Task.status == 'done').count()
    
    # 優先度別カウント
    high_priority = base_query.filter(Task.priority == 3).count()
    medium_priority = base_query.filter(Task.priority == 2).count()
    low_priority = base_query.filter(Task.priority == 1).count()
    
    # 期限切れタスク
    overdue_tasks = base_query.filter(
        and_(
            Task.due_at < datetime.now(),
            Task.status != 'done'
        )
    ).count()
    
    # 完了率計算
    completion_rate = (done_tasks / total_tasks * 100) if total_tasks > 0 else 0
    
    return {
        'total_tasks': total_tasks,
        'todo_tasks': todo_tasks,
        'in_progress_tasks': in_progress_tasks,
        'done_tasks': done_tasks,
        'high_priority': high_priority,
        'medium_priority': medium_priority,
        'low_priority': low_priority,
        'overdue_tasks': overdue_tasks,
        'completion_rate': round(completion_rate, 1)
    }

def calculate_week_statistics(project_ids):
    """
    今週の統計を計算
    
    【期間指定の考え方】
    今週 = 今日から7日前まで
    今月 = 今月1日から今日まで
    """
    
    # 今週の範囲を計算
    today = datetime.now()
    week_start = today - timedelta(days=7)
    
    base_query = Task.query.filter(
        Task.project_id.in_(project_ids),
        Task.created_at >= week_start
    )
    
    # 今週作成されたタスク
    created_this_week = base_query.count()
    
    # 今週完了したタスク
    completed_this_week = Task.query.filter(
        Task.project_id.in_(project_ids),
        Task.status == 'done',
        Task.updated_at >= week_start
    ).count()
    
    return {
        'created_this_week': created_this_week,
        'completed_this_week': completed_this_week,
        'week_start': week_start.strftime('%m/%d'),
        'today': today.strftime('%m/%d')
    }

def calculate_monthly_progress(project_ids):
    """
    月別の進捗データを計算（グラフ用）
    
    【グラフデータの作り方】
    1. 期間を決める（例：過去6ヶ月）
    2. 各月のデータを計算
    3. 配列にまとめる
    """
    
    monthly_data = []
    
    # 過去6ヶ月分のデータを計算
    for i in range(6):
        # i ヶ月前の月を計算
        target_date = datetime.now() - timedelta(days=30*i)
        month_start = target_date.replace(day=1)
        
        if i == 0:
            # 今月は今日まで
            month_end = datetime.now()
        else:
            # 先月は月末まで
            next_month = month_start.replace(month=month_start.month+1) if month_start.month < 12 else month_start.replace(year=month_start.year+1, month=1)
            month_end = next_month - timedelta(days=1)
        
        # その月に完了したタスク数
        completed = Task.query.filter(
            Task.project_id.in_(project_ids),
            Task.status == 'done',
            Task.updated_at >= month_start,
            Task.updated_at <= month_end
        ).count()
        
        # その月に作成されたタスク数
        created = Task.query.filter(
            Task.project_id.in_(project_ids),
            Task.created_at >= month_start,
            Task.created_at <= month_end
        ).count()
        
        monthly_data.append({
            'month': month_start.strftime('%Y/%m'),
            'month_name': month_start.strftime('%m月'),
            'completed': completed,
            'created': created
        })
    
    # 新しい順に並んでいるので、古い順に逆転
    return list(reversed(monthly_data))

def calculate_project_statistics(projects):
    """
    プロジェクト別の統計を計算
    
    【プロジェクト分析の視点】
    - どのプロジェクトが一番進んでいるか？
    - タスクが多いプロジェクトはどれか？
    - 完了率の高いプロジェクトは？
    """
    
    project_stats = []
    
    for project in projects:
        # プロジェクトのタスク統計
        total_tasks = project.tasks.count()
        completed_tasks = project.tasks.filter(Task.status == 'done').count()
        
        # 完了率計算
        completion_rate = (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0
        
        # 最近の活動
        recent_activity = project.tasks.filter(
            Task.updated_at >= datetime.now() - timedelta(days=7)
        ).count()
        
        project_stats.append({
            'project': project,
            'total_tasks': total_tasks,
            'completed_tasks': completed_tasks,
            'completion_rate': round(completion_rate, 1),
            'recent_activity': recent_activity
        })
    
    # 完了率の高い順にソート
    project_stats.sort(key=lambda x: x['completion_rate'], reverse=True)
    
    return project_stats

def calculate_completion_timeline(project_ids, months):
    """
    完了タイムラインのデータを計算（API用）
    
    【タイムラインとは？】
    時間の流れに沿ってデータを並べたもの
    例：1月→2月→3月の完了数の変化
    """
    
    labels = []
    completed_data = []
    total_data = []
    
    for i in range(months):
        # i ヶ月前の月を計算
        target_date = datetime.now() - timedelta(days=30*i)
        month_start = target_date.replace(day=1)
        
        # 月末の計算
        if i == 0:
            month_end = datetime.now()
        else:
            if month_start.month == 12:
                next_month_start = month_start.replace(year=month_start.year+1, month=1)
            else:
                next_month_start = month_start.replace(month=month_start.month+1)
            month_end = next_month_start - timedelta(days=1)
        
        # その月の完了タスク数
        completed = Task.query.filter(
            Task.project_id.in_(project_ids),
            Task.status == 'done',
            Task.updated_at >= month_start,
            Task.updated_at <= month_end
        ).count()
        
        # その月までの累計タスク数
        total = Task.query.filter(
            Task.project_id.in_(project_ids),
            Task.created_at <= month_end
        ).count()
        
        labels.append(target_date.strftime('%m月'))
        completed_data.append(completed)
        total_data.append(total)
    
    # 古い順に並び替え
    labels.reverse()
    completed_data.reverse()
    total_data.reverse()
    
    return {
        'labels': labels,
        'completed': completed_data,
        'total': total_data
    }

def calculate_priority_distribution(project_ids):
    """
    優先度別分布を計算（API用）
    
    【円グラフのデータ構造】
    - labels: ["低", "中", "高"]
    - data: [10, 15, 5]  # 各優先度のタスク数
    - colors: ["#色1", "#色2", "#色3"]
    """
    
    base_query = Task.query.filter(Task.project_id.in_(project_ids))
    
    low_count = base_query.filter(Task.priority == 1).count()
    medium_count = base_query.filter(Task.priority == 2).count()
    high_count = base_query.filter(Task.priority == 3).count()
    
    return {
        'labels': ['🟢 低', '🟡 中', '🔴 高'],
        'data': [low_count, medium_count, high_count],
        'colors': ['#28a745', '#ffc107', '#dc3545']
    }
```

### ステップ2: 統計ダッシュボードのテンプレート

次に、統計を表示するページを作ります。

**app/templates/report/index.html**
```html
{% extends "base.html" %}
{% block title %}📊 統計ダッシュボード{% endblock %}

{% block extra_head %}
<!-- Chart.js：グラフを描画するライブラリ -->
<script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
<style>
.stats-card {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    border-radius: 15px;
    padding: 1.5rem;
    margin-bottom: 1rem;
    box-shadow: 0 4px 15px rgba(0,0,0,0.1);
}

.stats-number {
    font-size: 2.5rem;
    font-weight: bold;
    line-height: 1;
}

.stats-label {
    font-size: 0.9rem;
    opacity: 0.9;
    margin-top: 0.5rem;
}

.chart-container {
    background: white;
    border-radius: 10px;
    padding: 1.5rem;
    box-shadow: 0 2px 10px rgba(0,0,0,0.1);
}

.progress-bar-custom {
    height: 8px;
    border-radius: 10px;
    overflow: hidden;
}

.project-stats-item {
    background: white;
    border-radius: 8px;
    padding: 1rem;
    margin-bottom: 1rem;
    border-left: 4px solid #007bff;
    box-shadow: 0 1px 3px rgba(0,0,0,0.1);
}
</style>
{% endblock %}

{% block content %}
<div class="container-fluid">
    <!-- ページヘッダー -->
    <div class="row mb-4">
        <div class="col-12">
            <h2>📊 統計ダッシュボード</h2>
            <p class="text-muted">あなたの頑張りを数字で見える化！</p>
        </div>
    </div>

    <!-- 基本統計カード -->
    <div class="row mb-4">
        <div class="col-md-3">
            <div class="stats-card" style="background: linear-gradient(135deg, #28a745 0%, #20c997 100%);">
                <div class="stats-number">{{ stats.done_tasks }}</div>
                <div class="stats-label">✅ 完了したタスク</div>
            </div>
        </div>
        <div class="col-md-3">
            <div class="stats-card" style="background: linear-gradient(135deg, #007bff 0%, #6610f2 100%);">
                <div class="stats-number">{{ stats.in_progress_tasks }}</div>
                <div class="stats-label">🔄 進行中のタスク</div>
            </div>
        </div>
        <div class="col-md-3">
            <div class="stats-card" style="background: linear-gradient(135deg, #6c757d 0%, #495057 100%);">
                <div class="stats-number">{{ stats.todo_tasks }}</div>
                <div class="stats-label">📋 未着手のタスク</div>
            </div>
        </div>
        <div class="col-md-3">
            <div class="stats-card" style="background: linear-gradient(135deg, #fd7e14 0%, #e83e8c 100%);">
                <div class="stats-number">{{ stats.completion_rate }}%</div>
                <div class="stats-label">🎯 完了率</div>
            </div>
        </div>
    </div>

    <!-- 今週の統計 -->
    <div class="row mb-4">
        <div class="col-md-6">
            <div class="chart-container">
                <h5 class="mb-3">📅 今週の活動 ({{ week_stats.week_start }} - {{ week_stats.today }})</h5>
                <div class="row">
                    <div class="col-6 text-center">
                        <div class="display-6 text-primary">{{ week_stats.created_this_week }}</div>
                        <small class="text-muted">新規作成</small>
                    </div>
                    <div class="col-6 text-center">
                        <div class="display-6 text-success">{{ week_stats.completed_this_week }}</div>
                        <small class="text-muted">完了</small>
                    </div>
                </div>
            </div>
        </div>
        <div class="col-md-6">
            <div class="chart-container">
                <h5 class="mb-3">⚠️ 注意が必要なタスク</h5>
                <div class="row">
                    <div class="col-6 text-center">
                        <div class="display-6 text-danger">{{ stats.overdue_tasks }}</div>
                        <small class="text-muted">期限切れ</small>
                    </div>
                    <div class="col-6 text-center">
                        <div class="display-6 text-warning">{{ stats.high_priority }}</div>
                        <small class="text-muted">高優先度</small>
                    </div>
                </div>
            </div>
        </div>
    </div>

    <!-- グラフエリア -->
    <div class="row mb-4">
        <div class="col-md-8">
            <div class="chart-container">
                <h5 class="mb-3">📈 月別完了タスク数の推移</h5>
                <canvas id="completionChart" height="100"></canvas>
            </div>
        </div>
        <div class="col-md-4">
            <div class="chart-container">
                <h5 class="mb-3">🎨 優先度別分布</h5>
                <canvas id="priorityChart"></canvas>
            </div>
        </div>
    </div>

    <!-- プロジェクト別統計 -->
    <div class="row">
        <div class="col-12">
            <div class="chart-container">
                <h5 class="mb-3">📁 プロジェクト別統計</h5>
                {% for project_stat in project_stats %}
                <div class="project-stats-item">
                    <div class="d-flex justify-content-between align-items-center mb-2">
                        <h6 class="mb-0">{{ project_stat.project.title }}</h6>
                        <span class="badge bg-primary">{{ project_stat.completion_rate }}% 完了</span>
                    </div>
                    <div class="progress progress-bar-custom mb-2">
                        <div class="progress-bar" style="width: {{ project_stat.completion_rate }}%"></div>
                    </div>
                    <div class="row">
                        <div class="col-md-3">
                            <small class="text-muted">📋 総タスク数</small>
                            <div class="fw-bold">{{ project_stat.total_tasks }}</div>
                        </div>
                        <div class="col-md-3">
                            <small class="text-muted">✅ 完了</small>
                            <div class="fw-bold text-success">{{ project_stat.completed_tasks }}</div>
                        </div>
                        <div class="col-md-3">
                            <small class="text-muted">🔄 進行中</small>
                            <div class="fw-bold text-primary">{{ project_stat.total_tasks - project_stat.completed_tasks }}</div>
                        </div>
                        <div class="col-md-3">
                            <small class="text-muted">📅 今週の活動</small>
                            <div class="fw-bold">{{ project_stat.recent_activity }}</div>
                        </div>
                    </div>
                </div>
                {% endfor %}
            </div>
        </div>
    </div>
</div>

<script>
// グラフの初期化と描画
document.addEventListener('DOMContentLoaded', function() {
    // 月別完了グラフ
    initCompletionChart();
    
    // 優先度分布グラフ
    initPriorityChart();
});

async function initCompletionChart() {
    const response = await fetch('/report/api/task-completion');
    const data = await response.json();
    
    const ctx = document.getElementById('completionChart').getContext('2d');
    
    new Chart(ctx, {
        type: 'bar',
        data: {
            labels: data.labels,
            datasets: [{
                label: '完了タスク数',
                data: data.completed,
                backgroundColor: 'rgba(40, 167, 69, 0.8)',
                borderColor: 'rgba(40, 167, 69, 1)',
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: {
                        stepSize: 1
                    }
                }
            },
            plugins: {
                legend: {
                    display: false
                }
            }
        }
    });
}

async function initPriorityChart() {
    const response = await fetch('/report/api/priority-distribution');
    const data = await response.json();
    
    const ctx = document.getElementById('priorityChart').getContext('2d');
    
    new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: data.labels,
            datasets: [{
                data: data.data,
                backgroundColor: data.colors,
                borderWidth: 2,
                borderColor: '#fff'
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                legend: {
                    position: 'bottom'
                }
            }
        }
    });
}
</script>
{% endblock %}
```

## 🎉 完成！何ができるようになったの？

### 📊 見える化された情報
- **完了したタスク数**: 頑張りが数字で見える！
- **進行中・未着手**: 今の状況が一目でわかる
- **完了率**: パーセンテージで進捗を実感
- **今週の活動**: 最近の頑張りを確認

### 📈 グラフで楽しく
- **月別推移**: 時間の流れと成長がわかる
- **優先度分布**: バランスの取れた作業ができているか確認
- **プロジェクト別比較**: どのプロジェクトが進んでいるか一覧

### 🎯 モチベーション向上
- **数字の力**: 完了したタスクが積み重なる達成感
- **視覚的な満足**: グラフが上がる嬉しさ
- **客観的な評価**: 自分の頑張りを客観視

## 🤔 どうやって動いているの？

### 1. データベースから統計を計算
```python
# 例：完了したタスクを数える
done_tasks = Task.query.filter(Task.status == 'done').count()

# 例：完了率を計算
completion_rate = (done_tasks / total_tasks * 100)
```

### 2. 期間を指定してデータを絞り込み
```python
# 例：今週のデータのみ
week_start = today - timedelta(days=7)
this_week_tasks = Task.query.filter(Task.created_at >= week_start)
```

### 3. グラフライブラリ（Chart.js）で視覚化
```javascript
// 例：棒グラフの作成
new Chart(ctx, {
    type: 'bar',
    data: {
        labels: ['1月', '2月', '3月'],
        datasets: [{
            data: [5, 8, 12]
        }]
    }
});
```

## 🔧 カスタマイズのアイデア

### 初級者向け
1. **色の変更**: グラフの色を好みに変更
2. **期間の調整**: 表示する月数を変更
3. **新しい統計項目**: 自分が知りたい数字を追加

### 中級者向け
1. **フィルター機能**: 期間や担当者で絞り込み
2. **比較機能**: 先月との比較表示
3. **目標設定**: 目標値との比較グラフ

### 上級者向け
1. **予測機能**: 過去のペースから未来を予測
2. **詳細分析**: 時間帯別、曜日別分析
3. **チーム統計**: チーム全体の統計表示

## 📚 今日学んだ技術

### フロントエンド
- **Chart.js**: グラフ作成ライブラリ
- **JavaScript Fetch API**: サーバーからデータ取得
- **CSS Grid/Flexbox**: レスポンシブレイアウト

### バックエンド
- **SQLAlchemy集計関数**: COUNT、SUM、AVG
- **日付計算**: timedelta、strftime
- **JSON API**: フロントエンドとのデータ交換

### データベース
- **集計クエリ**: GROUP BY、HAVING
- **期間フィルター**: 日付範囲でのデータ絞り込み
- **関連テーブル**: JOINを使った複合検索

## 🎯 次のステップ

明日のDay 13では、さらに詳細な分析機能を追加予定：

1. **📈 詳細レポート**: より深い分析
2. **📊 カスタムグラフ**: 自分専用の分析
3. **📤 エクスポート**: データの書き出し機能

## 💡 初心者向けヒント

### 統計を活用するコツ
1. **毎日チェック**: 習慣にすると成長が実感できる
2. **目標設定**: 「今月は20個完了させる」など
3. **振り返り**: 数字から改善点を見つける

### よくある質問
**Q: グラフが表示されません**
A: ブラウザのJavaScriptが有効になっているか確認してください

**Q: 統計が更新されません** 
A: タスクのステータスを変更すると即座に反映されます

**Q: 過去のデータがありません**
A: データが蓄積されるまで時間がかかります。使い続けることで充実します

**明日の予告**: Day 13 では「🔍 もっと詳しく！高度な検索とフィルター」機能を実装します。より細かい条件でタスクを絞り込んで、欲しい情報をピンポイントで見つけられるようにしましょう！
