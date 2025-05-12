"""Task module for the application."""

from flask import Blueprint


def create_task_blueprint() -> Blueprint:
    """タスク関連のBlueprintを作成して返す"""
    task_bp = Blueprint("task", __name__, url_prefix="/tasks")

    # 各ルートを登録
    from app.task.route import task_bp as route_bp
    from app.task.timer_route import register_timer_routes

    for route in route_bp.deferred_functions:
        task_bp.deferred_functions.append(route)
    
    register_timer_routes(task_bp)

    return task_bp
