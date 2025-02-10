from flask import Blueprint, render_template
from flask_login import current_user, login_required
from app.tasks.forms import TaskForm
from app.tasks.model import Task

main = Blueprint("main", __name__)


@main.route("/")
@main.route("/home")
@login_required
def home():
    return render_template("home.html")
