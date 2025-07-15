"""
タスク管理のルート定義
Workdockのタスク機能を再現
"""

from flask import Blueprint, flash, jsonify, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from sqlalchemy import or_

from app import db
from app.forms.task import TaskForm
from app.models.project import Project
from app.models.task import Task, TaskStatus
from app.models.user import User

bp = Blueprint("task", __name__, url_prefix="/tasks")


@bp.route("/")
@login_required
def index():
    """タスク一覧表示（Workdockのメイン画面再現）"""
    page = request.args.get("page", 1, type=int)

    # 検索条件の取得
    title = request.args.get("title", "").strip()
    project_id = request.args.get("project_id", type=int)
    user_id = request.args.get("user_id", type=int)
    status = request.args.get("status", "")
    priority = request.args.get("priority", "")

    # ベースクエリ
    query = Task.query

    # 検索条件の適用（Workdock風）
    if title:
        query = query.filter(
            or_(Task.title.contains(title), Task.description.contains(title))
        )

    if project_id:
        query = query.filter(Task.project_id == project_id)

    if user_id:
        query = query.filter(Task.assigned_user_id == user_id)

    if status:
        query = query.filter(Task.status == status)

    if priority:
        query = query.filter(Task.priority == priority)

    # 並び順（IDの降順：最新順）
    query = query.order_by(Task.id.desc())

    # ページネーション
    tasks = query.paginate(page=page, per_page=20, error_out=False)

    # 選択肢用データの取得
    projects = Project.query.order_by(Project.title).all()
    users = User.query.order_by(User.display_name).all()

    return render_template(
        "tasks/index.html", tasks=tasks, projects=projects, users=users
    )


@bp.route("/create", methods=["GET", "POST"])
@login_required
def create():
    """新規タスク作成"""
    form = TaskForm()

    if form.validate_on_submit():
        task = Task(
            title=form.title.data,
            description=form.description.data,
            project_id=form.project_id.data or None,
            assigned_user_id=form.assigned_user_id.data or None,
            priority=form.priority.data,
            due_at=form.due_at.data,
            status="new",
            creator_id=current_user.id,
        )

        db.session.add(task)
        db.session.commit()

        flash("タスクを作成しました。", "success")
        return redirect(url_for("task.index"))

    projects = Project.query.order_by(Project.title).all()
    users = User.query.order_by(User.display_name).all()

    return render_template(
        "tasks/form.html",
        form=form,
        projects=projects,
        users=users,
        title="新規タスク作成",
    )


@bp.route("/<int:id>")
@login_required
def show(id):
    """タスク詳細表示"""
    task = Task.query.get_or_404(id)
    return render_template("tasks/show.html", task=task)


@bp.route("/<int:id>/edit", methods=["GET", "POST"])
@login_required
def edit(id):
    """タスク編集"""
    task = Task.query.get_or_404(id)
    form = TaskForm(obj=task)

    if form.validate_on_submit():
        form.populate_obj(task)
        db.session.commit()

        flash("タスクを更新しました。", "success")
        return redirect(url_for("task.show", id=task.id))

    projects = Project.query.order_by(Project.title).all()
    users = User.query.order_by(User.display_name).all()

    return render_template(
        "tasks/form.html",
        form=form,
        task=task,
        projects=projects,
        users=users,
        title="タスク編集",
    )


@bp.route("/<int:id>/start_timer", methods=["POST"])
@login_required
def start_timer(id):
    """タイムトラッキング開始（Workdockの時間計測機能）"""
    task = Task.query.get_or_404(id)

    # 既存のメソッドを使用
    success = task.start_timer(current_user.id)
    db.session.commit()

    if request.is_json:
        return jsonify({"status": "started" if success else "error"})

    flash(f"タスク「{task.title}」の時間計測を開始しました。", "info")
    return redirect(url_for("task.index"))


@bp.route("/<int:id>/stop_timer", methods=["POST"])
@login_required
def stop_timer(id):
    """タイムトラッキング停止"""
    task = Task.query.get_or_404(id)

    time_spent = task.stop_timer()
    db.session.commit()

    if request.is_json:
        return jsonify({"status": "stopped", "time_spent": time_spent})

    flash(f"タスク「{task.title}」の時間計測を停止しました。（{time_spent}分）", "info")
    return redirect(url_for("task.index"))


@bp.route("/bulk_delete", methods=["POST"])
@login_required
def bulk_delete():
    """一括削除（Workdockの一括操作機能）"""
    task_ids = request.form.getlist("task_ids")

    if not task_ids:
        flash("削除するタスクを選択してください。", "warning")
        return redirect(url_for("task.index"))

    # 選択されたタスクを削除
    deleted_count = Task.query.filter(Task.id.in_(task_ids)).delete()
    db.session.commit()

    flash(f"{deleted_count}件のタスクを削除しました。", "success")
    return redirect(url_for("task.index"))


# APIエンドポイント（ajaxリクエスト用）
@bp.route("/", methods=["POST"])
@login_required
def create_api():
    """AJAX経由でのタスク作成"""
    if not request.is_json and not request.form:
        return jsonify({"error": "Invalid request"}), 400

    # フォームデータまたはJSONデータを処理
    if request.is_json:
        data = request.get_json()
    else:
        data = request.form.to_dict()

    task = Task(
        title=data.get("title"),
        description=data.get("description", ""),
        project_id=data.get("project_id") or None,
        assignee_id=data.get("assigned_user_id") or None,
        priority=int(data.get("priority", 0)),
        due_at=data.get("due_at"),
        status=TaskStatus.TODO,
        created_by=current_user.id,
    )

    db.session.add(task)
    db.session.commit()

    if request.is_json:
        return jsonify({"id": task.id, "title": task.title, "status": "created"})

    flash("タスクを作成しました。", "success")
    return redirect(url_for("task.index"))
