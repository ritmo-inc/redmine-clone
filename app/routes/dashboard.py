# -*- coding: utf-8 -*-
from flask import Blueprint, render_template
from flask_login import current_user, login_required

from app.core.dashboard_service import DashboardService

dashboard_bp = Blueprint("dashboard", __name__, url_prefix="/dashboard")


@dashboard_bp.route("/")
@login_required
def index():
    user_id = current_user.id
    dashboard_data = DashboardService.get_user_dashboard_data(user_id)
    return render_template("dashboard/index.html", **dashboard_data)
