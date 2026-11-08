from datetime import datetime

from flask import (
    Blueprint,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)
from flask_login import current_user, login_required

from app import db
from app.forms.task import TaskForm
from app.forms.time_tracking import QuickTimeForm, TimeTrackingForm
from app.models.project import Project
from app.models.task import Task, TaskPriority, TaskStatus
from app.models.user import User

# Blueprintの作成
task_bp = Blueprint("task", __name__, url_prefix="/tasks")


def _accessible_projects():
    if current_user.is_admin:
        return db.session.execute(db.select(Project)).scalars().all()
    return current_user.member_projects.all()


def _render_task_list(is_my_tasks):
    projects = _accessible_projects()
    filters = {
        "keyword": request.args.get("keyword", "").strip(),
        "project_id": request.args.get("project_id", type=int),
        "assignee_id": request.args.get("assignee_id", type=int),
        "status": request.args.get("status", ""),
        "priority": request.args.get("priority", type=int),
    }
    if is_my_tasks:
        filters["assignee_id"] = current_user.id

    query = db.select(Task).filter(Task.project_id.in_([p.id for p in projects]))
    if filters["keyword"]:
        pattern = f"%{filters['keyword']}%"
        query = query.filter(
            db.or_(Task.title.ilike(pattern), Task.description.ilike(pattern))
        )
    if filters["project_id"]:
        query = query.filter(Task.project_id == filters["project_id"])
    if filters["assignee_id"]:
        query = query.filter(Task.assignee_id == filters["assignee_id"])
    if filters["status"] in [status.value for status in TaskStatus]:
        query = query.filter(Task.status == TaskStatus(filters["status"]))
    if filters["priority"]:
        query = query.filter(Task.priority == filters["priority"])

    tasks = db.session.execute(query.order_by(Task.created_at.desc())).scalars().all()
    users = (
        db.session.execute(db.select(User).filter_by(is_active=True)).scalars().all()
    )
    return render_template(
        "task/list.html",
        tasks=tasks,
        projects=projects,
        users=users,
        filters=filters,
        task_statuses={status.value: status.label for status in TaskStatus},
        task_priorities={priority.value: priority.label for priority in TaskPriority},
        is_my_tasks=is_my_tasks,
    )


@task_bp.route("/")
@login_required
def list_tasks():
    return _render_task_list(is_my_tasks=False)


@task_bp.route("/my_tasks/")
@login_required
def my_tasks():
    return _render_task_list(is_my_tasks=True)


@task_bp.route("/<int:task_id>/")
@login_required
def detail(task_id):
    # タスクを取得
    task = db.get_or_404(Task, task_id)

    # ユーザーがこのタスクにアクセス可能かチェック
    if not _can_access_task(task):
        flash("このタスクにはアクセスできません。", "error")
        return redirect(url_for("project.list_projects"))

    # タスクのコメントを取得（古い順） - 簡単なリスト処理
    comments = []
    if hasattr(task, "comments"):
        comments = sorted(task.comments, key=lambda x: x.created_at)

    return render_template(
        "task/detail.html",
        task=task,
        comments=comments,
        can_edit=_can_edit_task(task),
        can_delete=_can_delete_task(task),
    )


def _task_form(projects):
    users = (
        db.session.execute(db.select(User).filter_by(is_active=True)).scalars().all()
    )
    form = TaskForm()
    form.project_id.choices = [(0, "プロジェクトを選択")] + [
        (p.id, p.name) for p in projects
    ]
    form.assignee_id.choices = [(0, "担当者を選択")] + [
        (u.id, u.display_name or u.name or u.email) for u in users
    ]
    return form


@task_bp.route("/create/", methods=["GET", "POST"])
@login_required
def create():
    # ユーザーがアクセス可能なプロジェクトを取得
    projects = _accessible_projects()

    if not projects:
        flash("タスクを作成するプロジェクトがありません。", "error")
        return redirect(url_for("project.list_projects"))

    # 選択肢に無いプロジェクト・担当者は validate_on_submit が弾く
    form = _task_form(projects)
    if form.validate_on_submit():
        # 担当者は、入れ先プロジェクトのメンバーか管理者だけ（見られない人には渡せない）
        project = db.session.get(Project, form.project_id.data)
        assignee = db.session.get(User, form.assignee_id.data or 0)
        if assignee and not (
            assignee.is_admin or (project and project.is_member(assignee))
        ):
            flash("担当者は、そのプロジェクトのメンバーから選んでください。", "error")
            return render_template("task/new.html", form=form)
        try:
            new_task = Task()
            new_task.title = form.title.data
            new_task.description = form.description.data
            new_task.project_id = form.project_id.data
            new_task.created_by = current_user.id
            new_task.assignee_id = form.assignee_id.data or None
            new_task.status = TaskStatus(form.status_id.data)
            new_task.priority = form.priority.data
            new_task.due_date = form.due_date.data

            db.session.add(new_task)
            db.session.commit()

            flash("タスクが作成されました。", "success")
            return redirect(url_for("task.detail", task_id=new_task.id))

        except Exception:
            db.session.rollback()
            flash("タスクの作成に失敗しました。", "error")

    return render_template("task/new.html", form=form)


# ヘルパー関数


def _can_access_project(project):
    if current_user.is_admin:
        return True

    return project in current_user.member_projects


def _can_access_task(task):
    return _can_access_project(task.project)


@task_bp.route("/<int:task_id>/edit/", methods=["GET", "POST"])
@login_required
def edit(task_id):
    # タスクを取得
    task = db.get_or_404(Task, task_id)

    # アクセス権チェック
    if not _can_edit_task(task):
        flash("このタスクを編集する権限がありません。", "error")
        return redirect(url_for("task.detail", task_id=task_id))

    form = _task_form(_accessible_projects())

    if form.validate_on_submit():
        # 担当者は、入れ先プロジェクトのメンバーか管理者だけ（create と同じ決まり）
        project = db.session.get(Project, form.project_id.data or 0)
        assignee = db.session.get(User, form.assignee_id.data or 0)
        if assignee and not (
            assignee.is_admin or (project and project.is_member(assignee))
        ):
            flash("担当者は、そのプロジェクトのメンバーから選んでください。", "error")
            return render_template(
                "task/edit.html",
                task=task,
                form=form,
                title="タスクの編集",
                button_text="更新",
            )
        try:
            # フォームからデータを取得して更新
            task.title = form.title.data
            task.description = form.description.data
            project_id = form.project_id.data if form.project_id.data != 0 else None
            task.project_id = project_id
            assignee_id = form.assignee_id.data if form.assignee_id.data != 0 else None
            task.assignee_id = assignee_id
            task.status = form.status_id.data
            task.priority = form.priority.data
            task.due_date = form.due_date.data
            task.updated_at = datetime.utcnow()

            # データベースに保存
            db.session.commit()

            flash("タスクが更新されました。", "success")
            return redirect(url_for("task.detail", task_id=task_id))

        except Exception:
            db.session.rollback()
            flash("タスクの更新に失敗しました。", "error")

    elif request.method == "GET":
        # GETリクエストの場合、現在の値をフォームに設定
        form.title.data = task.title
        form.description.data = task.description
        form.project_id.data = task.project_id or 0
        form.assignee_id.data = task.assignee_id or 0
        form.status_id.data = task.status
        form.priority.data = task.priority
        form.due_date.data = task.due_date

    return render_template(
        "task/edit.html",
        task=task,
        form=form,
        title="タスクの編集",
        button_text="更新",
    )


@task_bp.route("/<int:task_id>/delete/", methods=["POST"])
@login_required
def delete(task_id):
    # タスクを取得
    task = db.get_or_404(Task, task_id)

    # 削除権限チェック（作成者か管理者のみ）
    if not _can_delete_task(task):
        flash("このタスクを削除する権限がありません。", "error")
        return redirect(url_for("task.detail", task_id=task_id))

    project_id = task.project_id
    try:
        # タスクを削除
        db.session.delete(task)
        db.session.commit()

        flash("タスクが削除されました。", "success")
        return redirect(url_for("project.detail", project_id=project_id))

    except Exception:
        db.session.rollback()
        flash("タスクの削除に失敗しました。", "error")
        return redirect(url_for("task.detail", task_id=task_id))


def _can_edit_task(task):
    # アクセス権がない場合は編集不可
    if not _can_access_task(task):
        return False

    # 管理者は全て編集可能
    if current_user.is_admin:
        return True

    # 作成者または担当者は編集可能
    return task.created_by == current_user.id or task.assignee_id == current_user.id


def _can_delete_task(task):
    # 管理者は全て削除可能
    if current_user.is_admin:
        return True

    # 作成者のみ削除可能
    return task.created_by == current_user.id


@task_bp.route("/<int:task_id>/toggle-complete", methods=["POST"])
@login_required
def toggle_task_complete(task_id):
    try:
        task = db.get_or_404(Task, task_id)

        # アクセス権チェック
        if not _can_edit_task(task):
            flash("このタスクを編集する権限がありません", "error")
            return redirect(url_for("task.detail", task_id=task_id))

        # フォームからのステータスを取得
        new_status = request.form.get("status", "done")

        if new_status == "done":
            task.status = TaskStatus.DONE
            flash("タスクを完了にしました", "success")
        else:
            task.status = TaskStatus.IN_PROGRESS
            flash("タスクを進行中に変更しました", "success")

        task.updated_at = datetime.utcnow()
        db.session.commit()

        return redirect(url_for("task.detail", task_id=task_id))

    except Exception as e:
        db.session.rollback()
        flash("タスクの状態を変更できませんでした。", "error")
        current_app.logger.error(f"完了の切り替えに失敗しました: {e}")
        return redirect(url_for("task.detail", task_id=task_id))


@task_bp.route("/<int:task_id>/time-tracking", methods=["GET", "POST"])
@login_required
def time_tracking(task_id):
    task = db.get_or_404(Task, task_id)

    # アクセス権チェック
    if not _can_edit_task(task):
        flash("このタスクの作業時間を記録する権限がありません", "danger")
        return redirect(url_for("task.detail", task_id=task_id))

    form = TimeTrackingForm()
    quick_form = QuickTimeForm()

    if request.method == "POST":
        # どちらのフォームが送信されたかを判定
        if "hours" in request.form and form.validate_on_submit():
            # 詳細フォームの処理
            hours_to_add = form.hours.data or 0
            # time_spent は分で持つ（タイマーの stop_timer と同じ単位）
            task.time_spent = (task.time_spent or 0) + round(hours_to_add * 60)
            task.updated_at = datetime.utcnow()

            db.session.commit()

            flash(f"{hours_to_add}時間の作業時間を記録しました", "success")
            return redirect(url_for("task.detail", task_id=task_id))

        elif "quick_time" in request.form and quick_form.validate_on_submit():
            # クイックフォームの処理
            hours = float(quick_form.quick_time.data or 0)
            task.time_spent = (task.time_spent or 0) + round(hours * 60)
            task.updated_at = datetime.utcnow()

            db.session.commit()

            flash(f"{hours}時間の作業時間を記録しました", "success")
            return redirect(url_for("task.detail", task_id=task_id))

    return render_template(
        "task/time_tracking.html", task=task, form=form, quick_form=quick_form
    )


@task_bp.route("/<int:task_id>/quick-time", methods=["POST"])
@login_required
def quick_time_add(task_id):
    task = db.get_or_404(Task, task_id)

    if not _can_edit_task(task):
        flash("このタスクの作業時間を記録する権限がありません", "danger")
        return redirect(url_for("task.detail", task_id=task_id))

    minutes = request.form.get("minutes", type=int)
    if not minutes or minutes <= 0 or minutes > 24 * 60:
        flash("記録する時間が正しくありません", "danger")
        return redirect(url_for("task.detail", task_id=task_id))

    task.time_spent = (task.time_spent or 0) + minutes
    task.updated_at = datetime.utcnow()
    db.session.commit()

    flash(f"{minutes}分の作業時間を記録しました", "success")
    return redirect(url_for("task.detail", task_id=task_id))


@task_bp.route("/<int:task_id>/start", methods=["POST"])
@login_required
def start_task(task_id):
    task = db.get_or_404(Task, task_id)
    if not _can_edit_task(task):
        flash("このタスクのタイマーを操作する権限がありません", "danger")
        return redirect(url_for("task.detail", task_id=task_id))

    task.start_timer(current_user.id)
    db.session.commit()
    flash("タイマーを開始しました", "success")
    return redirect(url_for("task.detail", task_id=task_id))


@task_bp.route("/<int:task_id>/stop", methods=["POST"])
@login_required
def stop_task(task_id):
    task = db.get_or_404(Task, task_id)
    if not _can_edit_task(task):
        flash("このタスクのタイマーを操作する権限がありません", "danger")
        return redirect(url_for("task.detail", task_id=task_id))

    minutes = task.stop_timer()
    db.session.commit()
    flash(f"タイマーを止めました（{minutes}分を記録）", "success")
    return redirect(url_for("task.detail", task_id=task_id))


@task_bp.route("/bulk-complete", methods=["POST"])
@login_required
def bulk_complete():
    # フォームから選択されたタスクIDを取得
    # PostgreSQL は integer の列と文字列を比べられないので、int にしてから使う
    task_ids = request.form.getlist("task_ids", type=int)

    if not task_ids:
        flash("タスクが選択されていません", "warning")
        return redirect(url_for("task.list_tasks"))

    try:
        # 選択されたタスクを取得（権限チェック付き）
        query = db.select(Task).filter(
            Task.id.in_(task_ids),
            # 見られるプロジェクトのタスクで、自分が作成したか担当しているものだけ
            Task.project_id.in_([p.id for p in _accessible_projects()]),
            db.or_(
                Task.created_by == current_user.id,
                Task.assignee_id == current_user.id,
            ),
        )
        tasks = db.session.execute(query).scalars().all()

        if not tasks:
            flash("更新可能なタスクがありません", "warning")
            return redirect(url_for("task.list_tasks"))

        # 一括でステータスを「完了」に更新
        done_count = 0
        for task in tasks:
            if task.status != TaskStatus.DONE:  # 既に完了していないもののみ
                task.status = TaskStatus.DONE
                task.updated_at = datetime.utcnow()
                done_count += 1

        # データベースに保存
        db.session.commit()

        if done_count > 0:
            flash(f"{done_count}個のタスクを完了にしました！", "success")
        else:
            flash("選択されたタスクは既に完了しています", "info")

    except Exception as e:
        db.session.rollback()
        flash("タスクの更新に失敗しました", "danger")
        current_app.logger.error(f"一括完了に失敗しました: {e}")

    return redirect(url_for("task.list_tasks"))
