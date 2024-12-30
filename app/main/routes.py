from flask import Blueprint, render_template
from flask_login import current_user, login_required
from app.tasks.forms import TaskForm
from app.tasks.models import Task

main = Blueprint('main', __name__)

@main.route("/")
@main.route("/home")
@login_required
def home():
    form = TaskForm()
    tasks = Task.query.filter_by(author=current_user).all()
    return render_template('home.html', tasks=tasks, form=form)