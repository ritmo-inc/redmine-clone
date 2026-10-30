"""
簡単化されたタスク管理ルート

学習向けに複雑な型注釈や高度な機能を削除し、
理解しやすいコードにしています。

注意：この簡略化版では、Taskモデルの基本的なフィールドのみを使用し、
StatusやPriorityのenumは使わずに文字列で扱います。
"""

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
from app.forms.task import QuickTimeForm, TaskForm, TimeTrackingForm
from app.models.project import Project
from app.models.task import Task, TaskPriority, TaskStatus
from app.models.user import User

# Blueprintの作成
task_bp = Blueprint("task", __name__, url_prefix="/tasks")


def _accessible_projects():
    """ログイン中のユーザーが見られるプロジェクト（管理者は全部、一般ユーザーはメンバーのものだけ）"""
    if current_user.is_admin:
        return db.session.execute(db.select(Project)).scalars().all()
    return current_user.member_projects.all()


def _render_task_list(is_my_tasks):
    """タスク一覧を絞り込んで表示する（list_tasks と my_tasks で共通）"""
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
    """タスク一覧（見られるプロジェクトのタスクを、検索条件で絞り込む）"""
    return _render_task_list(is_my_tasks=False)


@task_bp.route("/my_tasks/")
@login_required
def my_tasks():
    """自分が担当しているタスクの一覧"""
    return _render_task_list(is_my_tasks=True)


@task_bp.route("/<int:task_id>/")
@login_required
def detail(task_id):
    """
    タスク詳細表示

    Args:
        task_id: 表示するタスクのID
    """
    # タスクを取得
    task = db.get_or_404(Task, task_id)

    # ユーザーがこのタスクにアクセス可能かチェック
    if not _can_access_task(task):
        flash("このタスクにはアクセスできません。", "error")
        return redirect(url_for("task.list_tasks"))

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


@task_bp.route("/create/", methods=["GET", "POST"])
@login_required
def create():
    """
    新しいタスクの作成

    GET: 作成フォームを表示
    POST: タスクを作成してデータベースに保存
    """
    # ユーザーがアクセス可能なプロジェクトを取得
    projects = _accessible_projects()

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
        project = db.session.get(Project, project_id)
        if not project:
            flash("指定されたプロジェクトが見つかりません。", "error")
            return render_template("task/new.html", projects=projects)

        if not _can_access_project(project):
            flash("このプロジェクトにはアクセスできません。", "error")
            return render_template("task/new.html", projects=projects)

        # 担当者の確認（指定されている場合）
        if assignee_id:
            assignee = db.session.get(User, assignee_id)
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
            new_task = Task()
            new_task.title = title
            new_task.description = description
            new_task.project_id = project_id
            new_task.created_by = current_user.id
            new_task.assignee_id = assignee_id if assignee_id else None
            new_task.due_date = due_at

            # データベースに保存
            db.session.add(new_task)
            db.session.commit()

            flash("タスクが作成されました。", "success")
            return redirect(url_for("task.detail", task_id=new_task.id))

        except Exception:
            db.session.rollback()
            flash("タスクの作成に失敗しました。", "error")

    # アクティブなユーザーの一覧を取得（担当者選択用）
    users = (
        db.session.execute(db.select(User).filter_by(is_active=True)).scalars().all()
    )

    # フォームオブジェクトを作成
    form = TaskForm(request.form)

    # プロジェクト選択肢を設定
    form.project_id.choices = [(0, "プロジェクトを選択")] + [
        (p.id, p.name) for p in projects
    ]

    # 担当者選択肢を設定
    form.assignee_id.choices = [(0, "担当者を選択")] + [
        (u.id, u.display_name or u.name or u.email) for u in users
    ]

    # ステータス選択肢を作成
    task_statuses = {status.value: status.label for status in TaskStatus}

    # 優先度選択肢を作成
    task_priorities = {priority.value: priority.label for priority in TaskPriority}

    return render_template(
        "task/new.html",
        form=form,
        projects=projects,
        users=users,
        task_statuses=task_statuses,
        task_priorities=task_priorities,
    )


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

    return project in current_user.member_projects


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
    task = db.get_or_404(Task, task_id)

    # アクセス権チェック
    if not _can_edit_task(task):
        flash("このタスクを編集する権限がありません。", "error")
        return redirect(url_for("task.detail", task_id=task_id))

    # ユーザーがアクセス可能なプロジェクトを取得
    projects = _accessible_projects()

    # アクティブなユーザーの一覧を取得（担当者選択用）
    users = (
        db.session.execute(db.select(User).filter_by(is_active=True)).scalars().all()
    )

    # フォームの作成
    form = TaskForm()

    # プロジェクトと担当者の選択肢を設定
    form.project_id.choices = [(0, "プロジェクトを選択")] + [
        (p.id, p.name) for p in projects
    ]
    form.assignee_id.choices = [(0, "担当者を選択")] + [
        (u.id, u.display_name or u.name or u.email) for u in users
    ]

    if form.validate_on_submit():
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
            task.due_date = form.due_date.data.date() if form.due_date.data else None
            task.updated_at = datetime.now()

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
        if task.due_date:
            # DateTimeLocalField用にdatetimeに変換
            import datetime as dt

            form.due_date.data = dt.datetime.combine(task.due_date, dt.time())
        else:
            form.due_date.data = None

    return render_template(
        "task/edit.html",
        task=task,
        form=form,
        projects=projects,
        users=users,
        title="タスクの編集",
        button_text="更新",
    )


@task_bp.route("/<int:task_id>/delete/", methods=["POST"])
@login_required
def delete(task_id):
    """
    タスクの削除

    Args:
        task_id: 削除するタスクのID
    """
    # タスクを取得
    task = db.get_or_404(Task, task_id)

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
    return task.created_by == current_user.id or task.assignee_id == current_user.id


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
    return task.created_by == current_user.id


@task_bp.route("/<int:task_id>/toggle-complete", methods=["POST"])
@login_required
def toggle_task_complete(task_id):
    """
    タスクの完了状態を切り替え
    """
    try:
        task = db.get_or_404(Task, task_id)

        # アクセス権チェック
        if not _can_edit_task(task):
            flash("このタスクを編集する権限がありません", "error")
            return redirect(url_for("project.detail", project_id=task.project_id))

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

        # プロジェクト詳細ページにリダイレクト
        return redirect(url_for("project.detail", project_id=task.project_id))

    except Exception as e:
        db.session.rollback()
        flash(f"エラーが発生しました: {str(e)}", "error")
        return redirect(url_for("project.detail", project_id=task.project_id))


@task_bp.route("/<int:task_id>/time-tracking", methods=["GET", "POST"])
@login_required
def time_tracking(task_id):
    """
    作業時間記録
    """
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
    """
    詳細画面のボタン（+30分・+1時間・+2時間）から作業時間を足す
    """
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
    """タイマーを開始する（開始時刻を task.start_at に記録する）"""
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
    """タイマーを止め、経過した分を time_spent に足す"""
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
    """
    選択したタスクを一括で完了にする

    学習ポイント：
    - フォームから複数の値を取得する方法
    - データベースの一括更新
    - フラッシュメッセージでの結果通知
    """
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
            # 自分が作成したタスクか、自分が担当しているタスクのみ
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
