# -*- coding: utf-8 -*-
from flask import Blueprint, render_template, flash, redirect, url_for, current_app
from flask_login import current_user, login_required

from app.core.dashboard_service import DashboardService

dashboard_bp = Blueprint("dashboard", __name__, url_prefix="/dashboard")


@dashboard_bp.route("/")
@login_required
def index():
    try:
        user_id = current_user.id
        dashboard_data = DashboardService.get_user_dashboard_data(user_id)
        return render_template("dashboard/index.html", **dashboard_data)
    except Exception as e:
        current_app.logger.error(f"Dashboard error: {str(e)}")
        flash("ダッシュボードの読み込み中にエラーが発生しました。", "error")
        return redirect(url_for("main.index"))
