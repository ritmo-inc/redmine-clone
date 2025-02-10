from flask import Blueprint, render_template
from flask_login import current_user, login_required

from app.task.form import TaskForm
from app.task.model import Task

main = Blueprint("main", __name__)


@main.route("/")
@main.route("/home")
@login_required
def home():
    return render_template("main/home.html")
