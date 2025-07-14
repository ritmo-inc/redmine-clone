"""メインルート - ダッシュボード等のルート"""

from typing import Union

from flask import Blueprint, render_template
from flask_login import current_user, login_required

from app.core.dashboard_service import DashboardService

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
@main_bp.route("/home")
@login_required
def home() -> str:
    """ホーム/ダッシュボードページ"""
    dashboard_service = DashboardService()
    dashboard_data = dashboard_service.get_user_dashboard_data(current_user.id)

    return render_template("main/dashboard.html", **dashboard_data)
