"""レポート機能のルート定義"""

import csv
import io
from datetime import date, datetime, timedelta
from typing import Any, Dict, List, Optional, Union

from flask import (
    Blueprint,
    Response,
    current_app,
    jsonify,
    render_template,
    request,
)
from flask_login import login_required
from sqlalchemy import func
from sqlalchemy.orm import joinedload

from app.core.analytics_service import AnalyticsService
from app.models.timelog import TimeLog

# Blueprintを作成
report_bp = Blueprint("report", __name__, url_prefix="/report")


@report_bp.route("/")
@login_required
def index() -> str:
    """レポート機能のトップページ"""
    return render_template("report/index.html")


@report_bp.route("/daily")
@login_required
def daily_report() -> str:
    """日別レポート表示"""

    # 日付パラメータを取得（デフォルトは今日）
    date_str = request.args.get("date", datetime.now().strftime("%Y-%m-%d"))

    try:
        target_date = datetime.strptime(date_str, "%Y-%m-%d").date()
    except ValueError:
        target_date = datetime.now().date()

    # 該当日の作業ログを取得
    time_logs = (
        TimeLog.query.filter(func.date(TimeLog.started_at) == target_date)
        .options(
            joinedload(TimeLog.task).joinedload("project"), joinedload(TimeLog.user)
        )
        .order_by(TimeLog.started_at)
        .all()
    )

    # 統計情報を計算
    total_hours = sum(log.hours for log in time_logs)
    project_stats = _calculate_project_stats(time_logs)
    user_stats = _calculate_user_stats(time_logs)

    return render_template(
        "report/daily.html",
        date=target_date,
        time_logs=time_logs,
        total_hours=total_hours,
        project_stats=project_stats,
        user_stats=user_stats,
    )


@report_bp.route("/monthly")
@report_bp.route("/monthly/<int:year>/<int:month>")
@login_required
def monthly_report(
    year: Optional[int] = None, month: Optional[int] = None
) -> Union[str, tuple[str, int]]:
    """月次レポート表示"""

    # 年月パラメータを取得（デフォルトは今月）
    if year is None or month is None:
        now = datetime.now()
        year = now.year
        month = now.month

    try:
        # 月の開始日と終了日を計算
        start_date = date(year, month, 1)
        if month == 12:
            end_date = date(year + 1, 1, 1) - timedelta(days=1)
        else:
            end_date = date(year, month + 1, 1) - timedelta(days=1)
    except ValueError:
        return render_template("errors/400.html", error="無効な年月です"), 400

    # 該当月の作業ログを取得
    time_logs = (
        TimeLog.query.filter(func.date(TimeLog.started_at) >= start_date)
        .filter(func.date(TimeLog.started_at) <= end_date)
        .options(
            joinedload(TimeLog.task).joinedload("project"), joinedload(TimeLog.user)
        )
        .order_by(TimeLog.started_at)
        .all()
    )

    # 統計情報を計算
    total_hours = sum(log.hours for log in time_logs)
    project_stats = _calculate_project_stats(time_logs)
    user_stats = _calculate_user_stats(time_logs)
    daily_stats = _calculate_daily_stats(time_logs, start_date, end_date)

    return render_template(
        "report/monthly.html",
        year=year,
        month=month,
        start_date=start_date,
        end_date=end_date,
        time_logs=time_logs,
        total_hours=total_hours,
        project_stats=project_stats,
        user_stats=user_stats,
        daily_stats=daily_stats,
    )


@report_bp.route("/yearly")
@report_bp.route("/yearly/<int:year>")
@login_required
def yearly_report(year: Optional[int] = None) -> Union[str, tuple[str, int]]:
    """年次レポート表示"""

    # 年パラメータを取得（デフォルトは今年）
    if year is None:
        year = datetime.now().year

    try:
        # 年の開始日と終了日を計算
        start_date = date(year, 1, 1)
        end_date = date(year, 12, 31)
    except ValueError:
        return render_template("errors/400.html", error="無効な年です"), 400

    # 該当年の作業ログを取得
    time_logs = (
        TimeLog.query.filter(func.date(TimeLog.started_at) >= start_date)
        .filter(func.date(TimeLog.started_at) <= end_date)
        .options(
            joinedload(TimeLog.task).joinedload("project"), joinedload(TimeLog.user)
        )
        .order_by(TimeLog.started_at)
        .all()
    )

    # 統計情報を計算
    total_hours = sum(log.hours for log in time_logs)
    project_stats = _calculate_project_stats(time_logs)
    user_stats = _calculate_user_stats(time_logs)
    monthly_stats = _calculate_monthly_stats(time_logs, year)

    return render_template(
        "report/yearly.html",
        year=year,
        start_date=start_date,
        end_date=end_date,
        time_logs=time_logs,
        total_hours=total_hours,
        project_stats=project_stats,
        user_stats=user_stats,
        monthly_stats=monthly_stats,
    )


@report_bp.route("/csv")
@login_required
def export_csv() -> Response:
    """CSVエクスポート"""

    # 日付範囲を取得
    start_date_str = request.args.get("start_date", "")
    end_date_str = request.args.get("end_date", "")

    try:
        if start_date_str:
            start_date = datetime.strptime(start_date_str, "%Y-%m-%d").date()
        else:
            start_date = datetime.now().date() - timedelta(days=30)

        if end_date_str:
            end_date = datetime.strptime(end_date_str, "%Y-%m-%d").date()
        else:
            end_date = datetime.now().date()
    except ValueError:
        return Response("無効な日付形式です", status=400)

    # 作業ログを取得
    time_logs = (
        TimeLog.query.filter(func.date(TimeLog.started_at) >= start_date)
        .filter(func.date(TimeLog.started_at) <= end_date)
        .options(
            joinedload(TimeLog.task).joinedload("project"), joinedload(TimeLog.user)
        )
        .order_by(TimeLog.started_at)
        .all()
    )

    # CSVデータを作成
    output = io.StringIO()
    writer = csv.writer(output)

    # ヘッダー行
    writer.writerow(
        [
            "日付",
            "開始時刻",
            "作業時間",
            "ユーザー",
            "プロジェクト",
            "タスク",
            "活動種別",
            "コメント",
        ]
    )

    # データ行
    for log in time_logs:
        writer.writerow(
            [
                log.started_at.strftime("%Y-%m-%d"),
                log.started_at.strftime("%H:%M"),
                f"{log.hours:.2f}",
                log.user.username,
                log.task.project.title if log.task and log.task.project else "",
                log.task.title if log.task else "",
                log.activity_label,
                log.comment or "",
            ]
        )

    # レスポンスを作成
    output.seek(0)
    filename = f"timelog_{start_date_str}_{end_date_str}.csv"

    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )


@report_bp.route("/project/<int:project_id>/export")
@login_required
def export_project_report(project_id: int) -> Response:
    """プロジェクトレポートをCSVでエクスポート"""
    from app.models.project import Project
    from app.models.task import Task

    project = Project.query.get_or_404(project_id)

    # プロジェクトのタスク一覧を取得
    tasks = (
        Task.query.filter_by(project_id=project_id)
        .options(joinedload(Task.assignee))
        .order_by(Task.created_at.desc())
        .all()
    )

    # CSVデータを生成
    output = io.StringIO()
    writer = csv.writer(output)

    # ヘッダー行
    writer.writerow(
        [
            "タスクID",
            "タイトル",
            "ステータス",
            "優先度",
            "担当者",
            "期限",
            "作成日",
            "更新日",
        ]
    )

    # データ行
    for task in tasks:
        status_label = task.status.label if task.status else "未設定"
        priority_label = task.priority.label if task.priority else "未設定"
        assignee_name = task.assignee.name if task.assignee else "未割当"
        due_date = task.due_at.strftime("%Y-%m-%d") if task.due_at else ""

        writer.writerow(
            [
                task.id,
                task.title,
                status_label,
                priority_label,
                assignee_name,
                due_date,
                task.created_at.strftime("%Y-%m-%d %H:%M"),
                task.updated_at.strftime("%Y-%m-%d %H:%M"),
            ]
        )

    output.seek(0)

    # レスポンスを作成
    response = Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={
            "Content-Disposition": f"attachment; filename=project_{project.title}_"
            f'{datetime.now().strftime("%Y%m%d")}.csv'
        },
    )

    return response


@report_bp.route("/timelog/export")
@login_required
def export_timelog_report() -> Response:
    """作業時間ログをCSVでエクスポート"""

    # 期間パラメータを取得
    start_date_str = request.args.get(
        "start_date", (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")
    )
    end_date_str = request.args.get("end_date", datetime.now().strftime("%Y-%m-%d"))
    user_id = request.args.get("user_id", type=int)

    try:
        start_date = datetime.strptime(start_date_str, "%Y-%m-%d").date()
        end_date = datetime.strptime(end_date_str, "%Y-%m-%d").date()
    except ValueError:
        start_date = (datetime.now() - timedelta(days=30)).date()
        end_date = datetime.now().date()

    # 作業ログクエリを構築
    query = TimeLog.query.filter(
        func.date(TimeLog.started_at) >= start_date,
        func.date(TimeLog.started_at) <= end_date,
    )

    if user_id:
        query = query.filter_by(user_id=user_id)

    timelogs = (
        query.options(
            joinedload(TimeLog.task).joinedload("project"),
            joinedload(TimeLog.user),
        )
        .order_by(TimeLog.started_at.desc())
        .all()
    )

    # CSVデータを生成
    output = io.StringIO()
    writer = csv.writer(output)

    # ヘッダー行
    writer.writerow(
        [
            "日付",
            "ユーザー",
            "プロジェクト",
            "タスク",
            "活動タイプ",
            "作業時間",
            "コメント",
        ]
    )

    # データ行
    for log in timelogs:
        project_name = (
            log.task.project.title if log.task and log.task.project else "不明"
        )
        task_title = log.task.title if log.task else "不明"

        writer.writerow(
            [
                log.started_at.strftime("%Y-%m-%d"),
                log.user.name,
                project_name,
                task_title,
                log.activity_type.value if log.activity_type else "開発",
                f"{log.hours:.1f}",
                log.comment or "",
            ]
        )

    output.seek(0)

    # レスポンスを作成
    response = Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={
            "Content-Disposition": (
                f"attachment; filename=timelog_{start_date}_{end_date}.csv"
            )
        },
    )

    return response


@report_bp.route("/analytics")
@login_required
def analytics():
    """分析・可視化ページ"""
    from app.models.project import Project

    projects = Project.query.all()
    return render_template("report/analytics.html", projects=projects)


@report_bp.route("/analytics/data")
@login_required
def analytics_data() -> Any:
    """分析データのAPI"""
    chart_type = request.args.get("type", "status_distribution")
    project_id = request.args.get("project_id", type=int)
    user_id = request.args.get("user_id", type=int)
    days = request.args.get("days", 30, type=int)

    try:
        if chart_type == "status_distribution":
            data = AnalyticsService.get_task_status_distribution(
                project_id, user_id, days
            )
        elif chart_type == "priority_distribution":
            data = AnalyticsService.get_priority_distribution(project_id, user_id)
        elif chart_type == "completion_trend":
            data = AnalyticsService.get_project_completion_trend(project_id, days)
        elif chart_type == "workload_distribution":
            data = AnalyticsService.get_workload_distribution(project_id, days)
        elif chart_type == "velocity":
            weeks = request.args.get("weeks", 8, type=int)
            data = AnalyticsService.get_velocity_metrics(project_id, weeks)
        elif chart_type == "burndown":
            data = AnalyticsService.get_burndown_data(project_id, days)
        elif chart_type == "task_age":
            data = AnalyticsService.get_task_age_analysis(project_id)
        else:
            return jsonify({"error": "Invalid chart type"}), 400

        return jsonify({"success": True, "data": data})

    except Exception as e:
        current_app.logger.error(f"Analytics data error: {str(e)}")
        return jsonify({"error": "データの取得に失敗しました"}), 500


def _calculate_project_stats(time_logs: List[TimeLog]) -> Dict[str, Any]:
    """プロジェクト別統計を計算"""
    stats: Dict[str, Dict[str, Any]] = {}

    for log in time_logs:
        project_name = (
            log.task.project.title
            if log.task and log.task.project
            else "プロジェクト未設定"
        )

        if project_name not in stats:
            stats[project_name] = {"total_hours": 0.0, "task_count": 0, "logs": []}

        stats[project_name]["total_hours"] += log.hours
        stats[project_name]["logs"].append(log)

    # タスク数を計算
    for project_name, project_data in stats.items():
        task_ids = set()
        for log in project_data["logs"]:
            if log.task:
                task_ids.add(log.task.id)
        project_data["task_count"] = len(task_ids)

    return stats


def _calculate_user_stats(time_logs: List[TimeLog]) -> Dict[str, Any]:
    """ユーザー別統計を計算"""
    stats: Dict[str, Dict[str, Any]] = {}

    for log in time_logs:
        user_name = log.user.username

        if user_name not in stats:
            stats[user_name] = {"total_hours": 0.0, "task_count": 0, "logs": []}

        stats[user_name]["total_hours"] += log.hours
        stats[user_name]["logs"].append(log)

    # タスク数を計算
    for user_name, user_data in stats.items():
        task_ids = set()
        for log in user_data["logs"]:
            if log.task:
                task_ids.add(log.task.id)
        user_data["task_count"] = len(task_ids)

    return stats


def _calculate_daily_stats(
    time_logs: List[TimeLog], start_date: date, end_date: date
) -> List[Dict[str, Any]]:
    """日別統計を計算"""
    daily_stats = []
    current_date = start_date

    while current_date <= end_date:
        day_logs = [log for log in time_logs if log.started_at.date() == current_date]
        total_hours = sum(log.hours for log in day_logs)

        daily_stats.append(
            {
                "date": current_date,
                "total_hours": total_hours,
                "log_count": len(day_logs),
            }
        )

        current_date += timedelta(days=1)

    return daily_stats


def _calculate_monthly_stats(
    time_logs: List[TimeLog], year: int
) -> List[Dict[str, Any]]:
    """月別統計を計算"""
    monthly_stats = []

    for month in range(1, 13):
        month_logs = [log for log in time_logs if log.started_at.month == month]
        total_hours = sum(log.hours for log in month_logs)

        monthly_stats.append(
            {"month": month, "total_hours": total_hours, "log_count": len(month_logs)}
        )

    return monthly_stats
