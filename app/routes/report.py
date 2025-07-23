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
from sqlalchemy import and_, or_

from app.models.task import Task
from app.models.project import Project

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
    
    return render_template('report/dashboard.html',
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
            if month_start.month == 12:
                next_month = month_start.replace(year=month_start.year+1, month=1)
            else:
                next_month = month_start.replace(month=month_start.month+1)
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
