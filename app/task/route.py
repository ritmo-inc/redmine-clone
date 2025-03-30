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
from sqlalchemy import and_
from sqlalchemy.exc import SQLAlchemyError

from app import db
from app.project.model import Project
from app.security import require_permission
from app.task.form import TaskForm
from app.task.model import Task, TaskStatus
from app.user.model import User

task_bp = Blueprint("task", __name__)
report_bp = Blueprint("report", __name__)


@task_bp.route("/tasks")
@login_required
def list():
    """タスク一覧を表示"""
    # 管理者は全タスクを表示
    if current_user.is_admin:
        tasks = Task.query.order_by(Task.created_at.desc()).all()
    else:
        # 一般ユーザーはアクセス権のあるプロジェクトのタスクのみ表示
        accessible_projects = [
            p.id for p in Project.query.all() if p.is_accessible_by(current_user)
        ]
        tasks = (
            Task.query.filter(Task.project_id.in_(accessible_projects))
            .order_by(Task.created_at.desc())
            .all()
        )

    return render_template("task/list.html", tasks=tasks)


@task_bp.route("/tasks/new", methods=["GET", "POST"])
@login_required
def new():
    """新規タスク作成"""
    form = TaskForm()

    # プロジェクト選択肢をアクセス可能なものに制限
    accessible_projects = [
        p for p in Project.query.all() if p.is_accessible_by(current_user)
    ]
    form.project_id.choices = [(p.id, p.title) for p in accessible_projects]

    if form.validate_on_submit():
        # プロジェクトへのアクセス権を確認
        project = Project.query.get(form.project_id.data)
        if not project or not project.is_accessible_by(current_user):
            flash("指定されたプロジェクトへのアクセス権限がありません。", "danger")
            return redirect(url_for("task.list"))

        task = Task(
            title=form.title.data,
            content=form.content.data,
            status_id=form.status_id.data,
            priority_id=form.priority_id.data,
            project_id=form.project_id.data,
            user_id=form.user_id.data,
            due_at=form.due_at.data,
            progress=form.progress.data,
            created_by=current_user.id,
        )
        db.session.add(task)
        db.session.commit()
        flash("タスクを作成しました。", "success")
        return redirect(url_for("task.detail", task_id=task.id))

    return render_template("task/new.html", form=form)


@task_bp.route("/tasks/<int:task_id>")
@login_required
def detail(task_id: int):
    """タスク詳細を表示"""
    task = Task.query.get_or_404(task_id)

    # タスクが属するプロジェクトへのアクセス権をチェック
    project = Project.query.get(task.project_id)
    if not project or not project.is_accessible_by(current_user):
        flash("このタスクへのアクセス権限がありません。", "danger")
        return redirect(url_for("task.list"))

    return render_template("task/detail.html", task=task)


@task_bp.route("/tasks/<int:task_id>/edit", methods=["GET", "POST"])
@login_required
def edit(task_id: int):
    """タスクの編集"""
    task = Task.query.get_or_404(task_id)

    # タスクが属するプロジェクトへのアクセス権をチェック
    project = Project.query.get(task.project_id)
    if not project or not project.is_accessible_by(current_user):
        flash("このタスクへのアクセス権限がありません。", "danger")
        return redirect(url_for("task.list"))

    form = TaskForm(obj=task)

    # プロジェクト選択肢をアクセス可能なものに制限
    accessible_projects = [
        p for p in Project.query.all() if p.is_accessible_by(current_user)
    ]
    form.project_id.choices = [(p.id, p.title) for p in accessible_projects]

    if form.validate_on_submit():
        try:
            current_app.logger.debug(f"タスク更新開始: task_id={task_id}")

            # 選択されたプロジェクトへのアクセス権を確認
            new_project = Project.query.get(form.project_id.data)
            if not new_project or not new_project.is_accessible_by(current_user):
                flash("指定されたプロジェクトへのアクセス権限がありません。", "danger")
                return redirect(url_for("task.detail", task_id=task_id))

            # フォームの値をタスクオブジェクトに反映
            form.populate_obj(task)
            db.session.commit()
            current_app.logger.debug(f"タスク更新完了: task_id={task_id}")
            flash("タスクを更新しました。", "success")
            return redirect(url_for("task.list"))
        except SQLAlchemyError as e:
            db.session.rollback()
            current_app.logger.error(
                f"タスク更新エラー (DB): task_id={task_id}, error={str(e)}"
            )
            flash(
                "タスクの更新に失敗しました。データベースエラーが発生しました。",
                "danger",
            )
        except Exception as e:
            db.session.rollback()
            current_app.logger.error(
                f"タスク更新エラー: task_id={task_id}, error={str(e)}"
            )
            flash("タスクの更新に失敗しました。", "danger")
    else:
        current_app.logger.debug(
            f"フォームバリデーションエラー: task_id={task_id}, errors={form.errors}"
        )

    return render_template(
        "task/edit.html", form=form, task=task, title="タスクの編集", button_text="更新"
    )


@task_bp.route("/tasks/<int:task_id>/delete", methods=["POST"])
@login_required
def delete(task_id: int):
    """タスクの削除"""
    task = Task.query.get_or_404(task_id)

    # タスクが属するプロジェクトへのアクセス権をチェック
    project = Project.query.get(task.project_id)
    if not project or not project.is_accessible_by(current_user):
        flash("このタスクへのアクセス権限がありません。", "danger")
        return redirect(url_for("task.list"))

    # タスク作成者またはプロジェクト作成者または管理者のみが削除可能
    if (
        task.created_by != current_user.id
        and project.created_by != current_user.id
        and not current_user.is_admin
    ):
        flash("このタスクを削除する権限がありません。", "danger")
        return redirect(url_for("task.detail", task_id=task_id))

    db.session.delete(task)
    db.session.commit()
    flash("タスクを削除しました。", "success")
    return redirect(url_for("task.list"))


@task_bp.route("/tasks/bulk-delete", methods=["POST"])
@login_required
def bulk_delete():
    """タスクの一括削除"""
    task_ids = request.form.getlist("selected_tasks[]")
    if not task_ids:
        flash("タスクが選択されていません。", "warning")
        return redirect(url_for("task.list"))

    # アクセス権のあるタスクのみを削除
    tasks_to_delete = []
    for task_id in task_ids:
        task = Task.query.get(task_id)
        if task:
            project = Project.query.get(task.project_id)
            # アクセス権とタスク削除権限をチェック
            if (
                project
                and project.is_accessible_by(current_user)
                and (
                    task.created_by == current_user.id
                    or project.created_by == current_user.id
                    or current_user.is_admin
                )
            ):
                tasks_to_delete.append(task)

    for task in tasks_to_delete:
        db.session.delete(task)

    db.session.commit()
    flash(f"{len(tasks_to_delete)}件のタスクを削除しました。", "success")
    return redirect(url_for("task.list"))


@task_bp.route("/tasks/<int:task_id>/toggle-status", methods=["POST"])
@login_required
def toggle_status(task_id: int):
    """タスクのステータスを循環的に切り替え"""
    task = Task.query.get_or_404(task_id)

    # タスクが属するプロジェクトへのアクセス権をチェック
    project = Project.query.get(task.project_id)
    if not project or not project.is_accessible_by(current_user):
        flash("このタスクへのアクセス権限がありません。", "danger")
        return redirect(url_for("task.list"))

    # 現在のステータスに基づいて次のステータスを決定
    status_cycle = {
        TaskStatus.NOT_STARTED.value: TaskStatus.IN_PROGRESS.value,
        TaskStatus.IN_PROGRESS.value: TaskStatus.COMPLETED.value,
        TaskStatus.COMPLETED.value: TaskStatus.NOT_STARTED.value,
    }

    task.status_id = status_cycle.get(task.status_id, TaskStatus.NOT_STARTED.value)
    db.session.commit()

    # ステータスのラベルを取得
    status_labels = {
        TaskStatus.NOT_STARTED.value: "未着手",
        TaskStatus.IN_PROGRESS.value: "進行中",
        TaskStatus.COMPLETED.value: "完了",
    }

    return {
        "status": task.status_id,
        "label": status_labels[task.status_id],
        "message": "ステータスを更新しました",
    }


@task_bp.route("/tasks/<int:task_id>/start", methods=["POST"])
@login_required
def start_task(task_id: int):
    try:
        current_app.logger.debug(f"タスク開始処理: task_id={task_id}")
        task = Task.query.get_or_404(task_id)

        # タスクが属するプロジェクトへのアクセス権をチェック
        project = Project.query.get(task.project_id)
        if not project or not project.is_accessible_by(current_user):
            flash("このタスクへのアクセス権限がありません。", "danger")
            return redirect(url_for("task.list"))

        if task.user_id != current_user.id:
            flash("割り当てられていないタスクは開始できません。", "danger")
            return redirect(url_for("task.detail", task_id=task_id))

        # 既に進行中のタスクがある場合は停止
        running_tasks = Task.query.filter(
            and_(Task.user_id == current_user.id, Task.start_at != None)
        ).all()
        for running_task in running_tasks:
            running_task.stop_work()

        if not task.can_start():
            flash(
                "依存関係のあるタスクが完了していないため、開始できません。", "warning"
            )
            return redirect(url_for("task.detail", task_id=task_id))

        task.start_work()
        db.session.commit()
        current_app.logger.debug(f"タスク開始完了: task_id={task_id}")
        flash("タスクの時間計測を開始しました！", "success")
    except Exception as error:
        db.session.rollback()
        current_app.logger.error(
            f"タスク開始エラー: task_id={task_id}, error={str(error)}"
        )
        flash("タスクの開始中にエラーが発生しました。", "danger")

    return redirect(url_for("task.detail", task_id=task_id))


@task_bp.route("/tasks/<int:task_id>/stop", methods=["POST"])
@login_required
def stop_task(task_id: int):
    try:
        current_app.logger.debug(f"タスク停止処理: task_id={task_id}")
        task = Task.query.get_or_404(task_id)

        # タスクが属するプロジェクトへのアクセス権をチェック
        project = Project.query.get(task.project_id)
        if not project or not project.is_accessible_by(current_user):
            flash("このタスクへのアクセス権限がありません。", "danger")
            return redirect(url_for("task.list"))

        if task.user_id != current_user.id:
            flash("割り当てられていないタスクは停止できません。", "danger")
            return redirect(url_for("task.detail", task_id=task_id))

        if task.start_at:
            task.stop_work()
            db.session.commit()
            current_app.logger.debug(f"タスク停止完了: task_id={task_id}")
            flash("タスクの時間計測を停止しました！", "success")
    except Exception as error:
        db.session.rollback()
        current_app.logger.error(
            f"タスク停止エラー: task_id={task_id}, error={str(error)}"
        )
        flash("タスクの停止中にエラーが発生しました。", "danger")

    return redirect(url_for("task.detail", task_id=task_id))


@task_bp.route("/my-tasks")
@login_required
def my_tasks():
    """現在のユーザーのタスク一覧を表示"""
    tasks = (
        Task.query.filter_by(user_id=current_user.id)
        .order_by(Task.created_at.desc())
        .all()
    )
    return render_template("task/list.html", tasks=tasks, is_my_tasks=True)


@report_bp.route("/report")
@login_required
@require_permission("view_reports")
def report():
    try:
        users = User.query.filter_by(is_active=True).all()
        return render_template("report.html", users=users)
    except Exception:
        flash("レポートの取得に失敗しました。", "danger")
        return redirect(url_for("main.home"))


@report_bp.route("/report/<int:user_id>")
@login_required
@require_permission("view_reports")
def user_report(user_id: int):
    try:
        user = User.query.get_or_404(user_id)
        tasks = Task.query.filter_by(user_id=user_id).all()
        total_time = sum(task.time for task in tasks if task.time is not None)
        return render_template(
            "report/user_report.html", user=user, tasks=tasks, total_time=total_time
        )
    except Exception:
        flash("ユーザーレポートの取得に失敗しました。", "danger")
        return redirect(url_for("report.report"))
