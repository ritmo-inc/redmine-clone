"""
簡単化されたタスク管理ルート

学習向けに複雑な型注釈や高度な機能を削除し、
理解しやすいコードにしています。

注意：この簡略化版では、Taskモデルの基本的なフィールドのみを使用し、
StatusやPriorityのenumは使わずに文字列で扱います。
"""

from datetime import datetime, timezone

from flask import (
    Blueprint,
    current_app,
    flash,
    jsonify,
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
from app.routes.project import check_project_access

# Blueprintの作成
task_bp = Blueprint("task", __name__, url_prefix="/tasks")


@task_bp.route("/my_tasks/")
@login_required
def my_tasks():
    """
    自分のタスク一覧表示
    """
    tasks = (
        Task.query.filter_by(assignee_id=current_user.id)
        .order_by(Task.created_at.desc())
        .all()
    )
    # ステータス選択肢を作成
    try:
        task_statuses = {status.value: status.label for status in TaskStatus}
    except Exception:
        task_statuses = {"todo": "未対応", "in_progress": "進行中", "done": "完了"}

    # 優先度選択肢を作成
    try:
        task_priorities = {priority.value: priority.label for priority in TaskPriority}
    except Exception:
        task_priorities = {1: "低", 2: "中", 3: "高"}

    # 簡易ページネーション情報（テンプレート用）
    class SimplePagination:
        def __init__(self, tasks_list):
            self.total = len(tasks_list)
            self.page = 1
            self.per_page = self.total
            self.pages = 1
            self.prev_num = None
            self.next_num = None

    tasks_pagination = SimplePagination(tasks)

    return render_template(
        "task/list.html",
        tasks=tasks,
        projects=db.session.execute(db.select(Project)).scalars().all(),
        users=db.session.execute(db.select(User)).scalars().all(),
        task_statuses=task_statuses,
        task_priorities=task_priorities,
        tasks_pagination=tasks_pagination,
        is_my_tasks=True,
        filters={},
        now=datetime.now(),
    )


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
        user_projects = db.session.execute(db.select(Project)).scalars().all()
    else:
        # 一般ユーザーは自分がメンバーのプロジェクトのみ
        user_projects = list(current_user.member_projects)

    # プロジェクトIDのリストを作成
    project_ids = [p.id for p in user_projects]

    # プロジェクトがない場合は空のタスクリストを返す
    if not project_ids:
        current_app.logger.warning(
            f"User {current_user.email} has no accessible projects"
        )
        tasks = []
    else:
        # ベースクエリを作成
        try:
            # join を使用してN+1クエリ問題を回避
            from sqlalchemy.orm import joinedload

            query = (
                Task.query.filter(Task.project_id.in_(project_ids))
                .options(joinedload(Task.project), joinedload(Task.assignee))
            )
        except Exception:
            # フォールバック: joinedloadなしで取得
            query = Task.query.filter(Task.project_id.in_(project_ids))

        # フィルタリングパラメーターを取得
        keyword = request.args.get("keyword", "").strip()
        project_id = request.args.get("project_id", "")
        assignee_id = request.args.get("assignee_id", "")
        status = request.args.get("status", "")
        priority = request.args.get("priority", "")
        due_date_start = request.args.get("due_date_start", "")
        due_date_end = request.args.get("due_date_end", "")
        sort_by = request.args.get("sort_by", "created_at")
        sort_order = request.args.get("sort_order", "desc")

        # キーワード検索
        if keyword:
            query = query.filter(
                db.or_(
                    Task.title.contains(keyword),
                    Task.description.contains(keyword)
                )
            )

        # プロジェクトフィルター
        if project_id:
            try:
                project_id_int = int(project_id)
                query = query.filter(Task.project_id == project_id_int)
            except ValueError:
                pass

        # 担当者フィルター
        if assignee_id:
            try:
                assignee_id_int = int(assignee_id)
                query = query.filter(Task.assignee_id == assignee_id_int)
            except ValueError:
                pass

        # ステータスフィルター
        if status:
            try:
                status_enum = TaskStatus(status)
                query = query.filter(Task.status == status_enum)
            except ValueError:
                pass

        # 優先度フィルター
        if priority:
            try:
                priority_int = int(priority)
                priority_enum = TaskPriority(priority_int)
                query = query.filter(Task.priority == priority_enum)
            except ValueError:
                pass

        # 期限日フィルター
        if due_date_start:
            try:
                start_date = datetime.strptime(due_date_start, "%Y-%m-%d").date()
                query = query.filter(Task.due_date >= start_date)
            except ValueError:
                pass

        if due_date_end:
            try:
                end_date = datetime.strptime(due_date_end, "%Y-%m-%d").date()
                query = query.filter(Task.due_date <= end_date)
            except ValueError:
                pass

        # ソート
        if sort_by == "title":
            order_col = Task.title
        elif sort_by == "due_date":
            order_col = Task.due_date
        elif sort_by == "priority":
            order_col = Task.priority
        elif sort_by == "status":
            order_col = Task.status
        elif sort_by == "updated_at":
            order_col = Task.updated_at
        else:  # default: created_at
            order_col = Task.created_at

        if sort_order == "asc":
            query = query.order_by(order_col.asc())
        else:
            query = query.order_by(order_col.desc())

        tasks = query.all()

    # フィルタリング用のデータ
    projects = user_projects
    users = User.query.filter_by(is_active=True).all()

    # フィルターパラメーターをテンプレートに渡す
    filters = {
        "keyword": request.args.get("keyword", ""),
        "project_id": request.args.get("project_id", ""),
        "assignee_id": request.args.get("assignee_id", ""),
        "status": request.args.get("status", ""),
        "priority": request.args.get("priority", ""),
        "due_date_start": request.args.get("due_date_start", ""),
        "due_date_end": request.args.get("due_date_end", ""),
        "sort_by": request.args.get("sort_by", "created_at"),
        "sort_order": request.args.get("sort_order", "desc"),
    }

    # ステータス選択肢を作成
    try:
        task_statuses = {status.value: status.label for status in TaskStatus}
    except Exception:
        task_statuses = {"todo": "未対応", "in_progress": "進行中", "done": "完了"}

    # 優先度選択肢を作成
    try:
        task_priorities = {priority.value: priority.label for priority in TaskPriority}
    except Exception:
        task_priorities = {1: "低", 2: "中", 3: "高"}

    # 簡易ページネーション情報（テンプレート用）
    class SimplePagination:
        def __init__(self, tasks_list):
            self.total = len(tasks_list)
            self.page = 1
            self.per_page = self.total
            self.pages = 1
            self.prev_num = None
            self.next_num = None

    tasks_pagination = SimplePagination(tasks)

    return render_template(
        "task/list.html",
        tasks=tasks,
        projects=projects,
        users=users,
        filters=filters,
        task_statuses=task_statuses,
        task_priorities=task_priorities,
        tasks_pagination=tasks_pagination,
        is_my_tasks=False,
        now=datetime.now(),
        today=datetime.now().date(),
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
    task = db.get_or_404(Task, task_id)

    # ユーザーがこのタスクにアクセス可能かチェック
    if not _can_access_task(task):
        flash("このタスクにはアクセスできません。", "error")
        return redirect(url_for("task.list_tasks"))

    # タスクのコメントを取得（古い順） - 簡単なリスト処理
    comments = []
    if hasattr(task, "comments"):
        comments = sorted(task.comments, key=lambda x: x.created_at)

    return render_template("task/detail.html", task=task, comments=comments)


@task_bp.route("/create/", methods=["GET", "POST"])
@login_required
def create():
    """
    新しいタスクの作成

    GET: 作成フォームを表示
    POST: タスクを作成してデータベースに保存
    """
    # URLパラメータからproject_idを取得
    default_project_id = request.args.get("project_id", type=int)

    # ユーザーがアクセス可能なプロジェクトを取得
    if current_user.is_admin:
        projects = db.session.execute(db.select(Project)).scalars().all()
    else:
        projects = current_user.member_projects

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
            # 重複名チェック：同じプロジェクト内で同じ名前のタスクが存在する場合は連番を付与
            original_title = title
            counter = 2
            while Task.query.filter_by(project_id=project_id, title=title).first() is not None:
                title = f"{original_title} ({counter})"
                counter += 1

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

            # タイトルが変更された場合はメッセージを表示
            if title != original_title:
                flash(f"同じ名前のタスクが存在するため、「{title}」として作成されました。", "info")
            else:
                flash("タスクが作成されました。", "success")
            return redirect(url_for("task.detail", task_id=new_task.id))

        except Exception:
            db.session.rollback()
            flash("タスクの作成に失敗しました。", "error")

    # アクティブなユーザーの一覧を取得（担当者選択用）
    users = User.query.filter_by(is_active=True).all()

    # フォームオブジェクトを作成
    form = TaskForm(request.form)

    # プロジェクト選択肢を設定
    form.project_id.choices = [(0, "プロジェクトを選択")] + [
        (p.id, p.name) for p in projects
    ]

    # デフォルトのプロジェクトを設定（URLパラメータから）
    if default_project_id and not request.form:
        form.project_id.data = default_project_id

    # 担当者選択肢を設定
    form.assignee_id.choices = [(0, "担当者を選択")] + [
        (u.id, u.display_name_or_name) for u in users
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
        default_project_id=default_project_id,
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
    return check_project_access(project)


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
    if current_user.is_admin:
        projects = db.session.execute(db.select(Project)).scalars().all()
    else:
        projects = current_user.member_projects

    # アクティブなユーザーの一覧を取得（担当者選択用）
    users = User.query.filter_by(is_active=True).all()

    # フォームの作成
    form = TaskForm()

    # プロジェクトと担当者の選択肢を設定
    form.project_id.choices = [(0, "プロジェクトを選択")] + [
        (p.id, p.name) for p in projects
    ]
    form.assignee_id.choices = [(0, "担当者を選択")] + [
        (u.id, u.display_name_or_name) for u in users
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
        title="タスクを編集",
        button_text="更新"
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


@task_bp.route("/<int:task_id>/comment/", methods=["POST"])
@login_required
def add_comment(task_id):
    """
    タスクにコメントを追加

    Args:
        task_id: コメントを追加するタスクのID
    """
    # タスクを取得
    task = db.get_or_404(Task, task_id)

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
        from app.models.comment import Comment

        comment = Comment()
        comment.task_id = task_id
        comment.user_id = current_user.id
        comment.content = content

        # データベースに保存
        db.session.add(comment)
        db.session.commit()

        flash("コメントが追加されました。", "success")

    except Exception:
        db.session.rollback()
        flash("コメントの追加に失敗しました。", "error")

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

        task.updated_at = datetime.now(timezone.utc)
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
    try:
        task = db.get_or_404(Task, task_id)

        # アクセス権チェック
        if not _can_edit_task(task):
            flash("このタスクの作業時間を記録する権限がありません", "danger")
            return redirect(url_for("task.detail", task_id=task_id))

        form = TimeTrackingForm()
        quick_form = QuickTimeForm()

    except Exception as e:
        current_app.logger.error(f"Error in time_tracking view: {e}")
        flash("作業記録画面の表示中にエラーが発生しました。", "error")
        return redirect(url_for("task.list_tasks"))

    if request.method == "POST":
        # どちらのフォームが送信されたかを判定
        if "hours" in request.form and form.validate_on_submit():
            # 詳細フォームの処理
            hours_to_add = form.hours.data or 0
            current_time = task.time_spent or 0
            task.time_spent = current_time + hours_to_add
            task.updated_at = datetime.now(timezone.utc)

            db.session.commit()

            flash(f"{hours_to_add}時間の作業時間を記録しました", "success")
            return redirect(url_for("task.detail", task_id=task_id))

        elif "quick_time" in request.form and quick_form.validate_on_submit():
            # クイックフォームの処理
            hours = float(quick_form.quick_time.data or 0)
            current_time = task.time_spent or 0
            task.time_spent = current_time + hours
            task.updated_at = datetime.now(timezone.utc)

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
    クイック作業時間記録（AJAX用）
    """
    task = db.get_or_404(Task, task_id)

    # アクセス権チェック
    if not _can_edit_task(task):
        return jsonify({"error": "権限がありません"}), 403

    try:
        # JSONリクエストの確認
        if not request.json:
            return jsonify({"error": "JSONデータが不正です"}), 400

        hours = float(request.json.get("hours", 0))
        if hours <= 0 or hours > 24:
            return jsonify({"error": "不正な時間です"}), 400

        current_time = task.time_spent or 0
        task.time_spent = current_time + hours
        task.updated_at = datetime.now(timezone.utc)

        db.session.commit()

        return jsonify(
            {
                "success": True,
                "message": f"{hours}時間を記録しました",
                "total_time": task.time_spent,
            }
        )

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": f"エラーが発生しました: {str(e)}"}), 500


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
    task_ids = request.form.getlist("task_ids")

    if not task_ids:
        flash("タスクが選択されていません", "warning")
        return redirect(url_for("task.list_tasks"))

    try:
        # 選択されたタスクを取得（権限チェック付き）
        tasks = Task.query.filter(
            Task.id.in_(task_ids),
            # 自分のタスクまたは自分が割り当てられたタスクのみ
            db.or_(
                Task.user_id == current_user.id, Task.assignee_id == current_user.id
            ),
        ).all()

        if not tasks:
            flash("更新可能なタスクがありません", "warning")
            return redirect(url_for("task.list_tasks"))

        # 一括でステータスを「完了」に更新
        done_count = 0
        for task in tasks:
            if task.status != TaskStatus.DONE:  # 既に完了していないもののみ
                task.status = TaskStatus.DONE
                task.updated_at = datetime.now(timezone.utc)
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
        print(f"Bulk complete error: {e}")  # デバッグ用

    return redirect(url_for("task.list_tasks"))
