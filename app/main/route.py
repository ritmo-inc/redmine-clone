from datetime import datetime, timedelta
from typing import Any, Dict, List

from flask import Blueprint, current_app, jsonify, render_template, request
from flask_login import current_user, login_required
from sqlalchemy import case, func
from sqlalchemy.orm import joinedload

from app import db
from app.project.model import Milestone, Project
from app.task.model import Task, TaskStatus
from app.timelog.model import TimeLog

main = Blueprint("main", __name__)


def get_date_range(period: str) -> tuple[datetime, datetime]:
    """期間に基づいて日付範囲を取得"""
    end_date = datetime.now()
    periods = {"7days": 7, "30days": 30, "3months": 90}
    days = periods.get(period, 30)  # デフォルト30日
    start_date = end_date - timedelta(days=days)
    return start_date, end_date


def get_project_reports(
    project_id: int = None, start_date: datetime = None, end_date: datetime = None
) -> List[Dict[str, Any]]:
    """プロジェクトレポートを取得"""
    try:
        current_app.logger.debug("Starting get_project_reports")
        query = Project.query
        if project_id:
            query = query.filter_by(id=project_id)
            if not query.first():
                current_app.logger.debug(f"No project found with id {project_id}")
                return []

        # N+1問題を回避するためのJOIN
        query = query.options(joinedload(Project.tasks), joinedload(Project.milestones))

        projects = query.all()
        current_app.logger.debug(f"Found {len(projects)} projects")
        project_reports = []

        for project in projects:
            try:
                current_app.logger.debug(f"Processing project {project.id}: {project.title}")

                # 管理者は全てのプロジェクトにアクセス可能
                if not current_user.is_admin and not project.is_accessible_by(current_user):
                    continue

                # タスク統計
                task_query = Task.query.filter_by(project_id=project.id)
                if start_date and end_date:
                    task_query = task_query.filter(
                        Task.created_at.between(start_date, end_date)
                    )

                total_tasks = task_query.count()
                completed_tasks = task_query.filter_by(
                    status_id=TaskStatus.COMPLETED.value
                ).count()
                completion_rate = (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0

                current_app.logger.debug(f"Project {project.id} stats: total_tasks={total_tasks}, completed_tasks={completed_tasks}")

                # 時間統計の最適化（集計をDBで実行）
                total_time = (
                    db.session.query(func.sum(TimeLog.hours))
                    .join(Task)
                    .filter(Task.project_id == project.id)
                )
                if start_date and end_date:
                    total_time = total_time.filter(
                        TimeLog.started_at.between(start_date, end_date)
                    )
                total_time = total_time.scalar() or 0

                # マイルストーン進捗の最適化
                milestone_stats = db.session.query(
                    func.count(Milestone.id).label("total"),
                    func.sum(case((Milestone.completed == True, 1), else_=0)).label(
                        "completed"
                    ),
                ).filter_by(project_id=project.id)

                if start_date and end_date:
                    milestone_stats = milestone_stats.filter(
                        Milestone.due_date.between(start_date, end_date)
                    )

                milestone_result = milestone_stats.first()
                total_milestones = milestone_result.total or 0
                completed_milestones = milestone_result.completed or 0
                milestone_completion = (
                    (completed_milestones / total_milestones * 100)
                    if total_milestones > 0
                    else 0
                )

                current_app.logger.debug(f"Project {project.id} milestones: total={total_milestones}, completed={completed_milestones}")

                # パフォーマンス指標の最適化
                performance_stats = (
                    db.session.query(
                        func.coalesce(func.sum(Task.estimated_hours), 0).label("planned"),
                        func.coalesce(func.sum(Task.actual_hours), 0).label("actual"),
                    )
                    .filter(Task.project_id == project.id)
                    .first()
                )

                performance_index = 1.0
                if performance_stats.actual > 0 and performance_stats.planned > 0:
                    performance_index = performance_stats.planned / performance_stats.actual

                current_app.logger.debug(f"Project {project.id} performance: planned={performance_stats.planned}, actual={performance_stats.actual}")

                project_reports.append(
                    {
                        "project": project,
                        "total_tasks": total_tasks,
                        "completed_tasks": completed_tasks,
                        "completion_rate": round(completion_rate, 1),
                        "total_time": round(total_time * 60),  # 時間を分に変換
                        "total_milestones": total_milestones,
                        "completed_milestones": completed_milestones,
                        "milestone_completion": round(milestone_completion, 1),
                        "performance_index": round(performance_index, 2)
                    }
                )
                current_app.logger.debug(f"Successfully added project {project.id} to reports")
            except Exception as e:
                current_app.logger.error(f"Error processing project {project.id}: {str(e)}")
                continue

        current_app.logger.debug(f"Completed get_project_reports, returning {len(project_reports)} reports")
        return project_reports
    except Exception as e:
        # エラーをログに記録
        current_app.logger.error(f"Error in get_project_reports: {str(e)}")
        return []


@main.route("/")
@main.route("/home")
@login_required
def home():
    # 最新のプロジェクトを取得
    projects = Project.query.order_by(Project.created_at.desc()).limit(5).all()

    # 未完了のタスクを取得
    tasks = (
        Task.query.filter(Task.status_id != TaskStatus.COMPLETED.value)
        .order_by(Task.due_at.asc())
        .limit(5)
        .all()
    )

    # プロジェクトの進捗状況を取得
    project_reports = get_project_reports()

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
@login_required
def report():
    period = request.args.get("period", "30days")
    project_id = request.args.get("project_id", type=int)
    start_date, end_date = get_date_range(period)

    if request.args.get("start_date") and request.args.get("end_date"):
        start_date = datetime.strptime(request.args.get("start_date"), "%Y-%m-%d")
        end_date = datetime.strptime(request.args.get("end_date"), "%Y-%m-%d")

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
@login_required
def report_data():
    """レポートデータをJSON形式で提供するAPI"""
    period = request.args.get("period", "30days")
    project_id = request.args.get("project_id", type=int)
    start_date, end_date = get_date_range(period)

    if request.args.get("start_date") and request.args.get("end_date"):
        start_date = datetime.strptime(request.args.get("start_date"), "%Y-%m-%d")
        end_date = datetime.strptime(request.args.get("end_date"), "%Y-%m-%d")

    project_reports = get_project_reports(project_id, start_date, end_date)

    # チャート用データの整形
    chart_data = {
        "labels": [report["project"].title for report in project_reports],
        "completion_rates": [report["completion_rate"] for report in project_reports],
        "milestone_completion": [
            report["milestone_completion"] for report in project_reports
        ],
        "performance_indices": [
            report["performance_index"] for report in project_reports
        ],
    }

    return jsonify(chart_data)
