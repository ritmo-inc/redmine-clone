"""
簡単化されたタスク管理ルート
初心者向けに複雑な型注釈や高度な機能を削除し、
理解しやすいコードにしています。

注意：この簡略化版では、Taskモデルの基本的なフィールドのみを使用し、
StatusやPriorityのenumは使わずに文字列で扱います。
"""

from datetime import datetime

from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from app import db
from app.models.project import Project
from app.models.task import Task
from app.models.user import User

# Blueprintの作成
task_bp = Blueprint("task", __name__)


@task_bp.route("/my_tasks/")
@login_required
def my_tasks():
    """
    自分のタスク一覧表示
    """
    tasks = Task.query.filter_by(assignee_id=current_user.id).order_by(Task.created_at.desc()).all()
    return render_template("task/list.html", tasks=tasks, projects=Project.query.all(), users=User.query.all())


@task_bp.route("/")
@login_required
def list_tasks():
    """
    タスク一覧表示
    現在のユーザーがアクセス可能なタスクの一覧を表示
    """
    # ユーザーが関係しているプロジェクトを取得
    user_projects = []
    if current_user.is_admin:
        # 管理者は全プロジェクトにアクセス可能
        user_projects = Project.query.all()
    else:
        # 一般ユーザーは自分がメンバーのプロジェクトのみ
        user_projects = current_user.projects

    # プロジェクトIDのリストを作成
    project_ids = [p.id for p in user_projects]

    # タスクを取得（最新順で表示）
    tasks = (
        Task.query.filter(Task.project_id.in_(project_ids))
        .order_by(Task.created_at.desc())
        .all()
    )

    # フィルタリング用のデータ
    projects = user_projects
    users = User.query.filter_by(is_active=True).all()

    return render_template(
        "task/list.html", tasks=tasks, projects=projects, users=users
    )


@task_bp.route("/<int:task_id>/")
@login_required
def detail(task_id):
    """
    タスク詳細表示

    Args:
        task_id: 表示するタスクのID
    """
    # タスクを取得
    task = Task.query.get_or_404(task_id)

    # ユーザーがこのタスクにアクセス可能かチェック
    if not _can_access_task(task):
        flash("このタスクにはアクセスできません。", "error")
        return redirect(url_for("task.list_tasks"))

    # タスクのコメントを取得（古い順）
    comments = task.comments.order_by("created_at").all()

    return render_template("task/detail.html", task=task, comments=comments)


@task_bp.route("/create/", methods=["GET", "POST"])
@login_required
def create():
    """
    新しいタスクの作成

    GET: 作成フォームを表示
    POST: タスクを作成してデータベースに保存
    """
    # ユーザーがアクセス可能なプロジェクトを取得
    if current_user.is_admin:
        projects = Project.query.all()
    else:
        projects = current_user.projects

    if not projects:
        flash("タスクを作成するプロジェクトがありません。", "error")
        return redirect(url_for("task.list_tasks"))

    if request.method == "POST":
        # フォームからデータを取得
        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        project_id = request.form.get("project_id", type=int)
        assignee_id = request.form.get("assignee_id", type=int)
        due_date_str = request.form.get("due_date", "").strip()

        # 基本的なバリデーション
        if not title:
            flash("タイトルを入力してください。", "error")
            return render_template("task/new.html", projects=projects)

        if not project_id:
            flash("プロジェクトを選択してください。", "error")
            return render_template("task/new.html", projects=projects)

        # プロジェクトの存在確認とアクセス権チェック
        project = Project.query.get(project_id)
        if not project:
            flash("指定されたプロジェクトが見つかりません。", "error")
            return render_template("task/new.html", projects=projects)

        if not _can_access_project(project):
            flash("このプロジェクトにはアクセスできません。", "error")
            return render_template("task/new.html", projects=projects)

        # 担当者の確認（指定されている場合）
        if assignee_id:
            assignee = User.query.get(assignee_id)
            if not assignee or not assignee.is_active:
                flash("指定された担当者が見つかりません。", "error")
                return render_template("task/new.html", projects=projects)

        # 期限日の処理
        due_at = None
        if due_date_str:
            try:
                due_at = datetime.strptime(due_date_str, "%Y-%m-%d")
            except ValueError:
                flash("期限日の形式が正しくありません。", "error")
                return render_template("task/new.html", projects=projects)

        try:
            # 新しいタスクを作成
            new_task = Task(
                title=title,
                description=description,
                project_id=project_id,
                created_by=current_user.id,
                assignee_id=assignee_id if assignee_id else None,
                due_at=due_at,
            )

            # データベースに保存
            db.session.add(new_task)
            db.session.commit()

            flash("タスクが作成されました。", "success")
            return redirect(url_for("task.detail", task_id=new_task.id))

        except Exception:
            db.session.rollback()
            flash("タスクの作成に失敗しました。", "error")

    # アクティブなユーザーの一覧を取得（担当者選択用）
    users = User.query.filter_by(is_active=True).all()

    return render_template("task/new.html", projects=projects, users=users)


# ヘルパー関数


def _can_access_project(project):
    """
    ユーザーがプロジェクトにアクセス可能かチェック

    Args:
        project: プロジェクトオブジェクト

    Returns:
        bool: アクセス可能な場合True
    """
    if current_user.is_admin:
        return True

    return project in current_user.projects


def _can_access_task(task):
    """
    ユーザーがタスクにアクセス可能かチェック

    Args:
        task: タスクオブジェクト

    Returns:
        bool: アクセス可能な場合True
    """
    return _can_access_project(task.project)


@task_bp.route("/<int:task_id>/edit/", methods=["GET", "POST"])
@login_required
def edit(task_id):
    """
    タスクの編集

    Args:
        task_id: 編集するタスクのID
    """
    # タスクを取得
    task = Task.query.get_or_404(task_id)

    # アクセス権チェック
    if not _can_edit_task(task):
        flash("このタスクを編集する権限がありません。", "error")
        return redirect(url_for("task.detail", task_id=task_id))

    # ユーザーがアクセス可能なプロジェクトを取得
    if current_user.is_admin:
        projects = Project.query.all()
    else:
        projects = current_user.projects

    if request.method == "POST":
        # フォームからデータを取得
        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        project_id = request.form.get("project_id", type=int)
        assignee_id = request.form.get("assignee_id", type=int)
        status = request.form.get("status", "新規")
        priority = request.form.get("priority", "中")
        due_date_str = request.form.get("due_date", "").strip()

        # 基本的なバリデーション
        if not title:
            flash("タイトルを入力してください。", "error")
            return render_template("task/edit.html", task=task, projects=projects)

        if not project_id:
            flash("プロジェクトを選択してください。", "error")
            return render_template("task/edit.html", task=task, projects=projects)

        # プロジェクトの存在確認とアクセス権チェック
        project = Project.query.get(project_id)
        if not project or not _can_access_project(project):
            flash("指定されたプロジェクトにはアクセスできません。", "error")
            return render_template("task/edit.html", task=task, projects=projects)

        # 担当者の確認（指定されている場合）
        assignee = None
        if assignee_id:
            assignee = User.query.get(assignee_id)
            if not assignee or not assignee.is_active:
                flash("指定された担当者が見つかりません。", "error")
                return render_template("task/edit.html", task=task, projects=projects)

        # 期限日の処理
        due_date = None
        if due_date_str:
            try:
                due_date = datetime.strptime(due_date_str, "%Y-%m-%d").date()
            except ValueError:
                flash("期限日の形式が正しくありません。", "error")
                return render_template("task/edit.html", task=task, projects=projects)

        try:
            # タスクの情報を更新
            task.title = title
            task.description = description
            task.project_id = project_id
            task.assignee_id = assignee_id
            task.status = status
            task.priority = priority
            task.due_date = due_date
            task.updated_at = datetime.now()

            # データベースに保存
            db.session.commit()

            flash("タスクが更新されました。", "success")
            return redirect(url_for("task.detail", task_id=task_id))

        except Exception:
            db.session.rollback()
            flash("タスクの更新に失敗しました。", "error")

    # アクティブなユーザーの一覧を取得（担当者選択用）
    users = User.query.filter_by(is_active=True).all()

    return render_template("task/edit.html", task=task, projects=projects, users=users)


@task_bp.route("/<int:task_id>/delete/", methods=["POST"])
@login_required
def delete(task_id):
    """
    タスクの削除

    Args:
        task_id: 削除するタスクのID
    """
    # タスクを取得
    task = Task.query.get_or_404(task_id)

    # 削除権限チェック（作成者か管理者のみ）
    if not _can_delete_task(task):
        flash("このタスクを削除する権限がありません。", "error")
        return redirect(url_for("task.detail", task_id=task_id))

    try:
        # タスクを削除
        db.session.delete(task)
        db.session.commit()

        flash("タスクが削除されました。", "success")
        return redirect(url_for("task.list_tasks"))

    except Exception:
        db.session.rollback()
        flash("タスクの削除に失敗しました。", "error")
        return redirect(url_for("task.detail", task_id=task_id))


@task_bp.route("/<int:task_id>/comment/", methods=["POST"])
@login_required
def add_comment(task_id):
    """
    タスクにコメントを追加

    Args:
        task_id: コメントを追加するタスクのID
    """
    # タスクを取得
    task = Task.query.get_or_404(task_id)

    # アクセス権チェック
    if not _can_access_task(task):
        flash("このタスクにはアクセスできません。", "error")
        return redirect(url_for("task.list_tasks"))

    # コメント内容を取得
    content = request.form.get("content", "").strip()

    if not content:
        flash("コメント内容を入力してください。", "error")
        return redirect(url_for("task.detail", task_id=task_id))

    try:
        # コメントを作成
        from app.models.task_comment import TaskComment

        comment = TaskComment(
            task_id=task_id,
            user_id=current_user.id,
            content=content,
            created_at=datetime.now(),
        )

        # データベースに保存
        db.session.add(comment)
        db.session.commit()

        flash("コメントが追加されました。", "success")

    except Exception:
        db.session.rollback()
        flash("コメントの追加に失敗しました。", "error")

    return redirect(url_for("task.detail", task_id=task_id))


# ヘルパー関数


def _can_access_project(project):
    """
    ユーザーがプロジェクトにアクセス可能かチェック

    Args:
        project: プロジェクトオブジェクト

    Returns:
        bool: アクセス可能な場合True
    """
    if current_user.is_admin:
        return True

    return project in current_user.projects


def _can_access_task(task):
    """
    ユーザーがタスクにアクセス可能かチェック

    Args:
        task: タスクオブジェクト

    Returns:
        bool: アクセス可能な場合True
    """
    return _can_access_project(task.project)


def _can_edit_task(task):
    """
    ユーザーがタスクを編集可能かチェック

    Args:
        task: タスクオブジェクト

    Returns:
        bool: 編集可能な場合True
    """
    # アクセス権がない場合は編集不可
    if not _can_access_task(task):
        return False

    # 管理者は全て編集可能
    if current_user.is_admin:
        return True

    # 作成者または担当者は編集可能
    return task.author_id == current_user.id or task.assignee_id == current_user.id


def _can_delete_task(task):
    """
    ユーザーがタスクを削除可能かチェック

    Args:
        task: タスクオブジェクト

    Returns:
        bool: 削除可能な場合True
    """
    # 管理者は全て削除可能
    if current_user.is_admin:
        return True

    # 作成者のみ削除可能
    return task.author_id == current_user.id
