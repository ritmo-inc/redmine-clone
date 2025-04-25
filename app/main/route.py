from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Tuple, Union, cast

from flask import Blueprint, Response, jsonify, render_template, request
from werkzeug.wrappers.response import Response as WerkzeugResponse

ResponseType = Union[str, Response, WerkzeugResponse]
from flask_login import current_user, login_required
from sqlalchemy import func

from app import db
from app.project.model import Project
from app.task.model import Task, TaskStatus
from app.timelog.model import TimeLog

main = Blueprint("main", __name__)


def get_date_range(period: str) -> Tuple[datetime, datetime]:
    """期間に基づいて日付範囲を取得"""
    end_date = datetime.now()
    periods = {"7days": 7, "30days": 30, "3months": 90}
    days = periods.get(period, 30)  # デフォルト30日
    start_date = end_date - timedelta(days=days)
    return start_date, end_date


def get_task_statistics(
    project_id: int,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
) -> Tuple[int, int, float]:
    """プロジェクトのタスク統計を取得する"""
    # タスク統計
    task_query = Task.query.filter_by(project_id=project_id)
    if start_date and end_date:
        task_query = task_query.filter(Task.created_at.between(start_date, end_date))

    total_tasks = task_query.count()
    completed_tasks = task_query.filter(Task.status == TaskStatus.DONE).count()
    completion_rate = (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0

    return total_tasks, completed_tasks, completion_rate


def get_time_statistics(
    project_id: int,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
) -> float:
    """プロジェクトの時間統計を取得する"""
    # 時間統計の最適化（集計をDBで実行）
    time_query = (
        db.session.query(func.sum(TimeLog.hours))
        .join(Task)
        .filter(Task.project_id == project_id)
    )
    if start_date and end_date:
        time_query = time_query.filter(TimeLog.started_at.between(start_date, end_date))

    # Type annotation to resolve the mypy error
    total_time: float = time_query.scalar() or 0
    return total_time


def get_performance_index(project_id: int) -> float:
    """プロジェクトのパフォーマンス指標を取得する"""
    # 現時点ではestimated_hoursとactual_hoursフィールドがないため固定値を返す
    return 1.0


def get_project_reports(
    project_id: Optional[int] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
) -> List[Dict[str, Any]]:
    """プロジェクトレポートを取得"""
    try:
        query = Project.query
        if project_id:
            query = query.filter_by(id=project_id)
            if not query.first():
                return []

        # N+1問題を回避するためのJOIN
        # `joinedload`の引数をcast対応
        # この関数内で直接joinedloadを使用していないため、インポートを削除

        projects = query.all()
        project_reports = []

        for project in projects:
            try:
                from flask import session
                from app.user.model import User
                
                user_id = session.get('user_id')
                if not user_id:
                    continue
                    
                user = User.query.get(user_id)
                if not user:
                    continue
                
                # 管理者は全てのプロジェクトにアクセス可能
                if not user.is_admin and not project.is_accessible_by(user):
                    continue

                # タスク統計を取得
                total_tasks, completed_tasks, completion_rate = get_task_statistics(
                    project.id, start_date, end_date
                )

                # 時間統計を取得
                total_time = get_time_statistics(project.id, start_date, end_date)

                # パフォーマンス指標を取得
                performance_index = get_performance_index(project.id)

                project_reports.append(
                    {
                        "project": project,
                        "total_tasks": total_tasks,
                        "completed_tasks": completed_tasks,
                        "completion_rate": round(completion_rate, 1),
                        "total_time": round(total_time * 60),  # 時間を分に変換
                        "performance_index": round(performance_index, 2),
                    }
                )
            except Exception:
                continue

        return project_reports
    except Exception:
        return []


@main.route("/home")
def home() -> ResponseType:
    """ホームページを表示"""
    from flask import redirect, url_for, session, current_app, flash
    from app.user.model import User
    
    if 'user_id' not in session:
        current_app.logger.info("No user_id in session, redirecting to login")
        return redirect(url_for("user.login"))
    
    try:
        user_id = session.get('user_id')
        current_app.logger.info(f"Attempting to load user with ID: {user_id}")
        
        user = User.query.get(user_id)
        if not user:
            current_app.logger.warning(f"User with ID {user_id} not found in database")
            session.clear()
            return redirect(url_for("user.login"))
            
        current_app.logger.info(f"User {user.name} (ID: {user.id}) loaded successfully")
        
        # アクセス可能なプロジェクトを取得
        if user.is_admin:
            current_app.logger.info(f"User {user.id} is admin, showing all projects")
            projects_query = Project.query
        else:
            # ユーザーがアクセス可能なプロジェクトのみフィルタリング
            # プロジェクトメンバーテーブルからユーザーのプロジェクトIDを取得
            from app.project.model import project_members
            
            current_app.logger.info(f"Filtering projects for user {user.id}")
            member_project_ids = (
                db.session.query(project_members.c.project_id)
                .filter(project_members.c.user_id == user.id)
                .subquery()
            )

            # 作成したプロジェクトまたはメンバーのプロジェクトを取得
            projects_query = Project.query.filter(
                (Project.created_by == user.id)
                | (Project.id.in_(db.session.query(member_project_ids.c.project_id)))
            )
    except Exception as e:
        current_app.logger.error(f"Error in home route: {str(e)}")
        import traceback
        current_app.logger.error(f"Traceback: {traceback.format_exc()}")
        session.clear()
        flash("エラーが発生しました。再度ログインしてください。", "danger")
        return redirect(url_for("user.login"))

    # 最新のプロジェクトを取得（最大5件）
    projects = projects_query.order_by(Project.created_at.desc()).limit(5).all()

    # 未完了のタスクを取得
    tasks = (
        Task.query.filter(Task.status != TaskStatus.DONE)
        .order_by(Task.created_at.asc())  # due_atの代わりにcreated_atでソート
        .limit(5)
        .all()
    )

    # プロジェクトの進捗状況（projects変数と同じプロジェクトのみ）
    project_reports = []
    for project in projects:
        total_tasks = Task.query.filter_by(project_id=project.id).count()
        completed_tasks = Task.query.filter_by(
            project_id=project.id, status=TaskStatus.DONE
        ).count()
        completion_rate = (
            (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0
        )

        project_reports.append(
            {
                "project": project,
                "total_tasks": total_tasks,
                "completed_tasks": completed_tasks,
                "completion_rate": round(completion_rate, 1),
            }
        )

    # 最近の活動を取得
    recent_tasks = Task.query.order_by(Task.updated_at.desc()).limit(10).all()

    return render_template(
        "main/home.html",
        projects=projects,
        tasks=tasks,
        project_reports=project_reports,
        recent_tasks=recent_tasks,
    )


@main.route("/report")
def report() -> ResponseType:
    from flask import redirect, url_for, session
    from app.user.model import User
    
    if 'user_id' not in session:
        return redirect(url_for("user.login"))
        
    user = User.query.get(session['user_id'])
    if not user:
        session.clear()
        return redirect(url_for("user.login"))
    period = request.args.get("period", "30days")
    project_id = request.args.get("project_id", type=int)
    start_date, end_date = get_date_range(period)

    if request.args.get("start_date") and request.args.get("end_date"):
        start_date_str = request.args.get("start_date")
        end_date_str = request.args.get("end_date")
        if start_date_str and end_date_str:  # Noneでないことを確認
            start_date = datetime.strptime(start_date_str, "%Y-%m-%d")
            end_date = datetime.strptime(end_date_str, "%Y-%m-%d")

    project_reports = get_project_reports(project_id, start_date, end_date)
    projects = Project.query.all()  # フィルター用

    return render_template(
        "report/index.html",
        project_reports=project_reports,
        projects=projects,
        current_period=period,
        current_project_id=project_id,
        start_date=start_date.strftime("%Y-%m-%d"),
        end_date=end_date.strftime("%Y-%m-%d"),
    )


@main.route("/api/report/data")
def report_data() -> ResponseType:
    from flask import redirect, url_for, session
    from app.user.model import User
    
    if 'user_id' not in session:
        return redirect(url_for("user.login"))
        
    user = User.query.get(session['user_id'])
    if not user:
        session.clear()
        return redirect(url_for("user.login"))
    """レポートデータをJSON形式で提供するAPI"""
    period = request.args.get("period", "30days")
    project_id = request.args.get("project_id", type=int)
    start_date, end_date = get_date_range(period)

    if request.args.get("start_date") and request.args.get("end_date"):
        start_date_str = request.args.get("start_date")
        end_date_str = request.args.get("end_date")
        if start_date_str and end_date_str:  # Noneでないことを確認
            start_date = datetime.strptime(start_date_str, "%Y-%m-%d")
            end_date = datetime.strptime(end_date_str, "%Y-%m-%d")

    project_reports = get_project_reports(project_id, start_date, end_date)

    # チャート用データの整形
    chart_data = {
        "labels": [report["project"].title for report in project_reports],
        "completion_rates": [report["completion_rate"] for report in project_reports],
        "performance_indices": [
            report["performance_index"] for report in project_reports
        ],
    }

    return jsonify(chart_data)
