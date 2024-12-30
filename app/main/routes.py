from flask import Blueprint, render_template, abort
from flask_login import login_required, current_user
from app.tasks.models import Task

main = Blueprint('main', __name__)

@main.route("/")
@main.route("/home")
@login_required
def home():
    tasks = Task.query.filter_by(author=current_user).all()
    return render_template('home.html', tasks=tasks)