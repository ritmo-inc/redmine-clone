"""Time tracking API endpoints for chart data"""

from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple, Union

from flask import Blueprint, jsonify, request
from flask_login import current_user, login_required
from sqlalchemy import func

from app import db
from app.project.model import Project
from app.task.model import Task
from app.timelog.model import TimeLog
from app.user.model import User

api_bp = Blueprint("api", __name__, url_prefix="/api")


@api_bp.route("/time-logs", methods=["GET"])
@login_required
def get_time_logs():
    """日別/週別/月別の作業時間データを取得するAPI"""
    project_id = request.args.get("project_id", type=int)
    user_id = request.args.get("user_id", type=int)
    period = request.args.get("period", "daily")
    
    end_date = datetime.utcnow()
    start_date = end_date - timedelta(days=30)
    
    query = db.session.query(
        TimeLog.task_id,
        TimeLog.user_id,
        TimeLog.hours,
        TimeLog.started_at
    ).filter(TimeLog.started_at.between(start_date, end_date))
    
    if project_id:
        task_ids = db.session.query(Task.id).filter_by(project_id=project_id).subquery()
        query = query.filter(TimeLog.task_id.in_(task_ids))
    
    if user_id:
        query = query.filter(TimeLog.user_id == user_id)
    else:
        query = query.filter(TimeLog.user_id == current_user.id)
    
    time_data = {}
    labels = []
    values = []
    
    if period == "weekly":
        for log in query.all():
            week_start = log.started_at.replace(hour=0, minute=0, second=0, microsecond=0)
            week_start = week_start - timedelta(days=week_start.weekday())
            week_key = week_start.strftime("%Y-%m-%d")
            
            if week_key not in time_data:
                time_data[week_key] = 0
                labels.append(f"{week_start.year}年第{week_start.isocalendar()[1]}週")
            
            time_data[week_key] += log.hours
    
    elif period == "monthly":
        for log in query.all():
            month_key = log.started_at.strftime("%Y-%m")
            
            if month_key not in time_data:
                time_data[month_key] = 0
                labels.append(f"{log.started_at.year}年{log.started_at.month}月")
            
            time_data[month_key] += log.hours
    
    else:
        for log in query.all():
            day_key = log.started_at.strftime("%Y-%m-%d")
            
            if day_key not in time_data:
                time_data[day_key] = 0
                labels.append(log.started_at.strftime("%m/%d"))
            
            time_data[day_key] += log.hours
    
    sorted_keys = sorted(time_data.keys())
    values = [time_data[key] for key in sorted_keys]
    
    if period == "daily":
        sorted_labels = [datetime.strptime(key, "%Y-%m-%d").strftime("%m/%d") for key in sorted_keys]
    elif period == "weekly":
        sorted_labels = []
        for key in sorted_keys:
            week_start = datetime.strptime(key, "%Y-%m-%d")
            sorted_labels.append(f"{week_start.year}年第{week_start.isocalendar()[1]}週")
    else:
        sorted_labels = []
        for key in sorted_keys:
            month_date = datetime.strptime(key, "%Y-%m")
            sorted_labels.append(f"{month_date.year}年{month_date.month}月")
    
    return jsonify({
        "labels": sorted_labels,
        "values": values
    })


@api_bp.route("/user/<int:user_id>/time-distribution", methods=["GET"])
@login_required
def get_user_time_distribution(user_id: int):
    """ユーザーのプロジェクト別作業時間分布を取得するAPI"""
    user = db.session.get(User, user_id)
    if not user:
        return jsonify({"error": "User not found"}), 404
    
    if user_id != current_user.id and not current_user.is_admin:
        return jsonify({"error": "Unauthorized"}), 403
    
    end_date = datetime.utcnow()
    start_date = end_date - timedelta(days=30)
    
    logs = TimeLog.query.filter(
        TimeLog.user_id == user_id,
        TimeLog.started_at.between(start_date, end_date)
    ).all()
    
    project_data = {}
    
    for log in logs:
        task = Task.query.get(log.task_id)
        if not task:
            continue
        
        project = Project.query.get(task.project_id)
        if not project:
            continue
        
        if project.id not in project_data:
            project_data[project.id] = {
                "title": project.title,
                "hours": 0
            }
        
        project_data[project.id]["hours"] += log.hours
    
    sorted_projects = sorted(
        project_data.values(),
        key=lambda x: x["hours"],
        reverse=True
    )
    
    labels = []
    values = []
    
    if len(sorted_projects) > 5:
        top_projects = sorted_projects[:5]
        other_hours = sum(p["hours"] for p in sorted_projects[5:])
        
        for project in top_projects:
            labels.append(project["title"])
            values.append(project["hours"])
        
        labels.append("その他")
        values.append(other_hours)
    else:
        for project in sorted_projects:
            labels.append(project["title"])
            values.append(project["hours"])
    
    return jsonify({
        "labels": labels,
        "values": values
    })


@api_bp.route("/project/<int:project_id>/status-distribution", methods=["GET"])
@login_required
def get_project_status_distribution(project_id: int):
    """プロジェクトのタスクステータス分布を取得するAPI"""
    project = db.session.get(Project, project_id)
    if not project:
        return jsonify({"error": "Project not found"}), 404
    
    status_counts = db.session.query(
        Task.status_id,
        func.count(Task.id)
    ).filter(
        Task.project_id == project_id
    ).group_by(
        Task.status_id
    ).all()
    
    status_labels = {
        1: "未着手",
        2: "進行中",
        3: "完了"
    }
    
    labels = []
    values = []
    
    for status_id, count in status_counts:
        labels.append(status_labels.get(status_id, f"ステータス{status_id}"))
        values.append(count)
    
    return jsonify({
        "labels": labels,
        "values": values
    })


@api_bp.route("/project/<int:project_id>/progress", methods=["GET"])
@login_required
def get_project_progress(project_id: int):
    """プロジェクトの進捗状況を取得するAPI"""
    project = db.session.get(Project, project_id)
    if not project:
        return jsonify({"error": "Project not found"}), 404
    
    user_projects = Project.query.filter(
        Project.user_id == project.user_id
    ).all()
    
    labels = []
    values = []
    
    for p in user_projects:
        labels.append(p.title)
        
        total_tasks = Task.query.filter_by(project_id=p.id).count()
        
        if total_tasks == 0:
            values.append(0)
            continue
        
        completed_tasks = Task.query.filter_by(
            project_id=p.id,
            status_id=3  # 完了ステータス
        ).count()
        
        progress = (completed_tasks / total_tasks) * 100
        values.append(round(progress, 1))
    
    return jsonify({
        "labels": labels,
        "values": values
    })
