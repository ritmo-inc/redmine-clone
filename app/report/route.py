from datetime import datetime, timedelta
from typing import Dict, List, Union
from collections import defaultdict

from flask import Blueprint
from flask import Response as FlaskResponse
from flask import abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from werkzeug.wrappers.response import Response as WerkzeugResponse

from app import db
from app.project.model import Project
from app.task.model import Task
from app.timelog.model import TimeLog
from app.user.model import User

ResponseType = Union[str, FlaskResponse, WerkzeugResponse]

report_bp = Blueprint("report", __name__)


@report_bp.route("/report")
@login_required
def report() -> ResponseType:
    """シンプル化されたレポートを表示する"""
    try:
        users = User.query.filter_by(is_active=True).all()
        return render_template("report/index.html", users=users)
    except Exception:
        flash("レポートの取得に失敗しました。", "danger")
        return redirect(url_for("main.home"))


@report_bp.route("/report/<int:user_id>")
@login_required
def user_report(user_id: int) -> ResponseType:
    """ユーザーのタスクレポートを表示する - シンプル化"""
    try:
        user = db.session.get(User, user_id)
        if not user:
            abort(404)
        tasks = Task.query.filter_by(user_id=user_id).all()
        total_time = sum(
            task.time_spent for task in tasks if hasattr(task, "time_spent")
        )
        return render_template(
            "report/user_report.html", user=user, tasks=tasks, total_time=total_time
        )
    except Exception:
        flash("ユーザーレポートの取得に失敗しました。", "danger")
        return redirect(url_for("report.report"))


@report_bp.route("/report/<int:user_id>/month")
@login_required
def user_month_report(user_id: int) -> ResponseType:
    """ユーザーの月別タイムログレポートを表示する"""
    try:
        user = db.session.get(User, user_id)
        if not user:
            flash("ユーザーが見つかりません。", "danger")
            return redirect(url_for("report.report"))

        month_str = request.args.get("month", datetime.now().strftime("%Y-%m"))
        month_obj = datetime.strptime(month_str, "%Y-%m")
        
        first_day = datetime(month_obj.year, month_obj.month, 1)
        if month_obj.month == 12:
            next_month = datetime(month_obj.year + 1, 1, 1)
        else:
            next_month = datetime(month_obj.year, month_obj.month + 1, 1)

        timelogs = (
            TimeLog.query.filter(
                TimeLog.user_id == user_id,
                TimeLog.started_at >= first_day,
                TimeLog.started_at < next_month,
            )
            .order_by(TimeLog.started_at)
            .all()
        )

        daily_logs = defaultdict(list)
        for log in timelogs:
            day = log.started_at.date()
            daily_logs[day].append(log)

        total_hours = sum(log.hours for log in timelogs)
        total_minutes = int((total_hours - int(total_hours)) * 60)
        
        users = User.query.all()

        return render_template(
            "report/show_month.html",
            user=user,
            users=users,
            daily_logs=daily_logs,
            month=month_str,
            month_obj=month_obj,
            total_hours=int(total_hours),
            total_minutes=total_minutes,
        )
    except Exception as e:
        flash(f"月別レポートの取得に失敗しました。{str(e)}", "danger")
        return redirect(url_for("report.report"))


@report_bp.route("/report/<int:user_id>/year")
@login_required
def user_year_report(user_id: int) -> ResponseType:
    """ユーザーの年別タイムログレポートを表示する"""
    try:
        user = db.session.get(User, user_id)
        if not user:
            flash("ユーザーが見つかりません。", "danger")
            return redirect(url_for("report.report"))

        year = request.args.get("year", datetime.now().year)
        try:
            year = int(year)
        except ValueError:
            year = datetime.now().year

        first_day = datetime(year, 1, 1)
        next_year = datetime(year + 1, 1, 1)

        timelogs = (
            TimeLog.query.filter(
                TimeLog.user_id == user_id,
                TimeLog.started_at >= first_day,
                TimeLog.started_at < next_year,
            )
            .order_by(TimeLog.started_at)
            .all()
        )

        monthly_logs = defaultdict(list)
        for log in timelogs:
            month = log.started_at.month
            monthly_logs[month].append(log)

        total_hours = sum(log.hours for log in timelogs)
        total_minutes = int((total_hours - int(total_hours)) * 60)
        
        users = User.query.all()

        return render_template(
            "report/show_year.html",
            user=user,
            users=users,
            monthly_logs=monthly_logs,
            year=year,
            total_hours=int(total_hours),
            total_minutes=total_minutes,
        )
    except Exception as e:
        flash(f"年別レポートの取得に失敗しました。{str(e)}", "danger")
        return redirect(url_for("report.report"))


@report_bp.route("/report/<int:user_id>/day")
@login_required
def user_day_report(user_id: int) -> ResponseType:
    """ユーザーの日別タイムログレポートを表示する - シンプル化"""
    try:
        user = db.session.get(User, user_id)
        if not user:
            flash("ユーザーが見つかりません。", "danger")
            return redirect(url_for("report.report"))

        date_str = request.args.get("date", datetime.now().strftime("%Y-%m-%d"))
        date_obj = datetime.strptime(date_str, "%Y-%m-%d")
        next_day = date_obj + timedelta(days=1)

        timelogs = (
            TimeLog.query.filter(
                TimeLog.user_id == user_id,
                TimeLog.started_at >= date_obj,
                TimeLog.started_at < next_day,
            )
            .order_by(TimeLog.started_at)
            .all()
        )

        total_hours = sum(log.hours for log in timelogs)
        total_minutes = int((total_hours - int(total_hours)) * 60)
        users = User.query.all()

        return render_template(
            "report/show_day.html",
            user=user,
            users=users,
            timelogs=timelogs,
            date=date_str,
            date_obj=date_obj,
            total_hours=int(total_hours),
            total_minutes=total_minutes,
        )
    except Exception as e:
        flash(f"日別レポートの取得に失敗しました。{str(e)}", "danger")
        return redirect(url_for("report.report"))


@report_bp.route("/report/timelog/create")
@login_required
def create_timelog() -> ResponseType:
    """タイムログ登録フォームを表示する"""
    user_id = request.args.get("user_id", current_user.id)
    date = request.args.get("date", datetime.now().strftime("%Y-%m-%d"))
    projects = Project.query.all()

    return render_template(
        "report/timelog_form.html",
        user_id=user_id,
        date=date,
        projects=projects,
        log=None,
    )


@report_bp.route("/report/timelog/edit/<int:log_id>")
@login_required
def edit_timelog(log_id: int) -> ResponseType:
    """タイムログ編集フォームを表示する"""
    log = TimeLog.query.get_or_404(log_id)
    user_id = request.args.get("user_id", log.user_id)
    date = request.args.get("date", log.started_at.strftime("%Y-%m-%d"))
    projects = Project.query.all()

    log.start_time = log.started_at.strftime("%H:%M")
    hours = int(log.hours)
    minutes = int((log.hours - hours) * 60)
    end_time = log.started_at + timedelta(hours=hours, minutes=minutes)
    log.end_time = end_time.strftime("%H:%M")

    return render_template(
        "report/timelog_form.html",
        user_id=user_id,
        date=date,
        projects=projects,
        log=log,
    )


@report_bp.route("/report/timelog/save", methods=["POST"])
@login_required
def save_timelog() -> ResponseType:
    """タイムログを登録する"""
    try:
        date_str = request.form.get("date", "")
        start_time = request.form.get("start_time", "")
        end_time = request.form.get("end_time", "")
        user_id = request.form.get("user_id", type=int)
        project_id = request.form.get("project_id", type=int)
        task_id = request.form.get("task_id", type=int)
        description = request.form.get("description", "")

        start_at = datetime.strptime(f"{date_str} {start_time}", "%Y-%m-%d %H:%M")
        end_at = datetime.strptime(f"{date_str} {end_time}", "%Y-%m-%d %H:%M")

        time_diff = end_at - start_at
        hours = time_diff.total_seconds() / 3600

        log = TimeLog(
            user_id=user_id,
            task_id=task_id if task_id else None,
            project_id=project_id,
            hours=hours,
            started_at=start_at,
            comment=description,
        )

        db.session.add(log)
        db.session.commit()

        flash("タイムログを登録しました。", "success")
        return redirect(
            url_for("report.user_day_report", user_id=user_id, date=date_str)
        )
    except Exception as e:
        flash(f"タイムログの登録に失敗しました。{str(e)}", "danger")
        return redirect(url_for("report.create_timelog"))


@report_bp.route("/report/timelog/update/<int:log_id>", methods=["POST"])
@login_required
def update_timelog(log_id: int) -> ResponseType:
    """タイムログを更新する"""
    try:
        log = TimeLog.query.get_or_404(log_id)

        date_str = request.form.get("date", "")
        start_time = request.form.get("start_time", "")
        end_time = request.form.get("end_time", "")
        user_id = request.form.get("user_id", type=int)
        project_id = request.form.get("project_id", type=int)
        task_id = request.form.get("task_id", type=int)
        description = request.form.get("description", "")

        start_at = datetime.strptime(f"{date_str} {start_time}", "%Y-%m-%d %H:%M")
        end_at = datetime.strptime(f"{date_str} {end_time}", "%Y-%m-%d %H:%M")

        time_diff = end_at - start_at
        hours = time_diff.total_seconds() / 3600

        log.user_id = user_id
        log.task_id = task_id if task_id else log.task_id
        log.project_id = project_id
        log.hours = hours
        log.started_at = start_at
        log.comment = description

        db.session.commit()

        flash("タイムログを更新しました。", "success")
        return redirect(
            url_for("report.user_day_report", user_id=user_id, date=date_str)
        )
    except Exception as e:
        flash(f"タイムログの更新に失敗しました。{str(e)}", "danger")
        return redirect(url_for("report.edit_timelog", log_id=log_id))


@report_bp.route("/report/timelog/delete/<int:log_id>", methods=["POST"])
@login_required
def delete_timelog(log_id: int) -> ResponseType:
    """タイムログを削除する"""
    try:
        log = TimeLog.query.get_or_404(log_id)
        user_id = log.user_id
        date = log.started_at.strftime("%Y-%m-%d")

        db.session.delete(log)
        db.session.commit()

        flash("タイムログを削除しました。", "success")
        return redirect(url_for("report.user_day_report", user_id=user_id, date=date))
    except Exception as e:
        flash(f"タイムログの削除に失敗しました。{str(e)}", "danger")
        return redirect(url_for("report.report"))
