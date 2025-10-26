"""
プロジェクト管理機能 - シンプル実装
プロジェクトの作成、表示、編集、削除機能

教材用の特徴：
- 複雑な権限管理は簡略化
- 基本的なCRUD操作に焦点
- エラーハンドリングを統一化
"""

from flask import Blueprint, current_app, flash, jsonify, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from app import db
from app.core.security import sanitize_input
from app.forms.project import ProjectForm, ProjectMemberForm
from app.forms.search import ProjectTaskFilterForm
from app.models.project import Project
from app.models.task import Task, TaskStatus
from app.models.user import User

project_bp = Blueprint("project", __name__, url_prefix="/projects")


def check_project_access(project):
    """プロジェクトアクセス権限をチェック"""
    if not current_user.is_authenticated:
        return False

    # 管理者またはプロジェクト作成者はアクセス可能
    if current_user.is_admin or project.created_by == current_user.id:
        return True

    # プロジェクトメンバーもアクセス可能
    for member in project.members:
        if member.id == current_user.id:
            return True

    return False


@project_bp.route("/")
@login_required
def list_projects():
    """プロジェクト一覧を表示"""
    # 現在のユーザーがアクセスできるすべてのプロジェクトを取得
    if current_user.is_admin:
        # 管理者はすべてのプロジェクトを表示
        projects = Project.query.order_by(Project.name).all()
    else:
        # 一般ユーザーは自分が参加しているプロジェクトのみ表示
        projects = (
            Project.query.filter(
                Project.members.any(id=current_user.id)
            )
            .order_by(Project.name)
            .all()
        )

    return render_template("project/list.html", projects=projects)


@project_bp.route("/<int:project_id>")
@project_bp.route("/<int:project_id>/")
@login_required
def detail(project_id):
    """プロジェクト詳細を表示"""
    project = db.get_or_404(Project, project_id)

    # アクセス権限をチェック
    if not check_project_access(project):
        flash("このプロジェクトにアクセスする権限がありません。", "error")
        return redirect(url_for("project.list_projects"))

    # プロジェクトのタスク一覧を取得
    tasks = (
        Task.query.filter_by(project_id=project_id)
        .order_by(Task.created_at.desc())
        .all()
    )

    # 基本的な統計情報を計算
    total_tasks = len(tasks)
    # Enum で厳密比較（数値マジックナンバー排除）
    done_tasks = sum(1 for task in tasks if task.status == TaskStatus.DONE)
    in_progress_tasks = sum(
        1 for task in tasks if task.status == TaskStatus.IN_PROGRESS
    )
    todo_tasks = sum(1 for task in tasks if task.status == TaskStatus.TODO)

    # 総作業時間を計算
    total_hours = sum(task.time_spent or 0 for task in tasks)

    stats = {
        "total_tasks": total_tasks,
        "done_tasks": done_tasks,
        "in_progress_tasks": in_progress_tasks,
        "todo_tasks": todo_tasks,
        "total_hours": total_hours,
        "completion_rate": (
            (done_tasks / total_tasks * 100) if total_tasks > 0 else 0
        ),
    }

    # フィルターフォームを初期化
    filter_form = ProjectTaskFilterForm()

    # プロジェクトメンバーの選択肢を設定
    project_users = [
        (user.id, user.display_name_or_name) for user in project.members
    ]
    filter_form.assignee_id.choices = [("", "すべて")] + project_users

    return render_template(
        "project/detail.html",
        project=project,
        tasks=tasks,
        statistics=stats,
        filter_form=filter_form,
        project_users=project_users
    )


@project_bp.route("/create", methods=["GET", "POST"])
@login_required
def create():
    """新規プロジェクト作成"""
    form = ProjectForm()

    if form.validate_on_submit():
        try:
            # フォームデータを安全に取得
            name = sanitize_input(form.name.data or "")
            description = sanitize_input(form.description.data or "")

            # 重複名チェック：同じ名前のプロジェクトが存在する場合は連番を付与
            original_name = name
            counter = 2
            while Project.query.filter_by(name=name).first() is not None:
                name = f"{original_name} ({counter})"
                counter += 1

            # 新しいプロジェクトを作成
            project = Project()
            project.name = name
            project.description = description
            project.status = form.status.data
            project.created_by = current_user.id

            # 作成者を自動的にメンバーに追加
            project.members.append(current_user)

            # データベースに保存
            db.session.add(project)
            db.session.commit()

            # 名前が変更された場合はメッセージを表示
            if name != original_name:
                flash(f"同じ名前のプロジェクトが存在するため、「{name}」として作成されました。", "info")
            else:
                flash("プロジェクトが作成されました。", "success")
            return redirect(url_for("project.detail", project_id=project.id))

        except Exception as e:
            db.session.rollback()
            current_app.logger.error(f"Project creation failed: {e}")
            flash("プロジェクトの作成に失敗しました。", "error")
    else:
        if form.errors:
            current_app.logger.warning(f"Form validation errors: {form.errors}")

    return render_template("project/new.html", form=form)


@project_bp.route("/<int:project_id>/edit", methods=["GET", "POST"])
@login_required
def edit(project_id):
    """プロジェクトの編集"""
    project = db.get_or_404(Project, project_id)

    # アクセス権限をチェック（作成者または管理者のみ編集可能）
    if not (current_user.is_admin or project.created_by == current_user.id):
        flash("このプロジェクトを編集する権限がありません。", "error")
        return redirect(url_for("project.detail", project_id=project_id))

    form = ProjectForm(obj=project)

    if form.validate_on_submit():
        try:
            # フォームデータを安全に取得して更新
            project.name = sanitize_input(form.name.data or "")
            project.description = sanitize_input(form.description.data or "")
            project.status = form.status.data

            # データベースに保存
            db.session.commit()

            flash("プロジェクトが更新されました。", "success")
            return redirect(url_for("project.detail", project_id=project.id))

        except Exception as e:
            db.session.rollback()
            flash("プロジェクトの更新に失敗しました。", "error")
            current_app.logger.error(f"プロジェクト更新エラー: {e}")
            return render_template(
                "project/edit.html",
                form=form,
                project=project,
                title="プロジェクトを編集",
                button_text="保存",
            )

    return render_template(
        "project/edit.html",
        form=form,
        project=project,
        title="プロジェクトを編集",
        button_text="保存",
    )


@project_bp.route("/<int:project_id>/delete", methods=["GET", "POST"])
@login_required
def delete(project_id):
    """プロジェクトの削除"""
    project = db.get_or_404(Project, project_id)

    # アクセス権限をチェック（作成者または管理者のみ削除可能）
    if not (current_user.is_admin or project.created_by == current_user.id):
        flash("このプロジェクトを削除する権限がありません。", "error")
        return redirect(url_for("project.detail", project_id=project_id))

    # GETリクエストの場合は削除確認画面を表示
    if request.method == "GET":
        # プロジェクトのタスク一覧を取得
        tasks = (
            Task.query.filter_by(project_id=project_id)
            .order_by(Task.created_at.desc())
            .all()
        )
        return render_template("project/delete_confirm.html", project=project, tasks=tasks)

    # POSTリクエストで確認済みの場合のみ削除実行
    if request.form.get("confirm") == "yes":
        try:
            # 関連するタスクを先に削除
            Task.query.filter_by(project_id=project_id).delete()

            # プロジェクトを削除
            db.session.delete(project)
            db.session.commit()

            flash("プロジェクトが削除されました。", "success")
            return redirect(url_for("project.list_projects"))

        except Exception as e:
            db.session.rollback()
            current_app.logger.error(f"プロジェクト削除エラー: {e}")
            flash("プロジェクトの削除に失敗しました。", "error")
            return redirect(url_for("project.detail", project_id=project_id))
    else:
        flash("削除がキャンセルされました。", "info")
        return redirect(url_for("project.detail", project_id=project_id))


@project_bp.route("/<int:project_id>/archive", methods=["POST"])
@login_required
def archive(project_id):
    """プロジェクトのアーカイブ"""
    project = db.get_or_404(Project, project_id)

    # アクセス権限をチェック（作成者または管理者のみ）
    if not (current_user.is_admin or project.created_by == current_user.id):
        flash("このプロジェクトをアーカイブする権限がありません。", "error")
        return redirect(url_for("project.detail", project_id=project_id))

    try:
        project.status = "archived"
        db.session.commit()
        flash("プロジェクトがアーカイブされました。", "success")
    except Exception:
        db.session.rollback()
        flash("プロジェクトのアーカイブに失敗しました。", "error")

    return redirect(url_for("project.detail", project_id=project_id))


@project_bp.route("/<int:project_id>/members", methods=["GET"])
@login_required
def members(project_id):
    """プロジェクトメンバー一覧表示"""
    try:
        project = db.get_or_404(Project, project_id)

        # アクセス権限をチェック
        if not check_project_access(project):
            flash("このプロジェクトにアクセスする権限がありません。", "error")
            return redirect(url_for("project.list_projects"))

        # メンバー管理権限をチェック
        # 管理者: 常に権限あり
        # 作成者: メンバーである場合のみ権限あり
        can_manage = current_user.is_admin or (
            project.created_by == current_user.id and current_user in project.members
        )

        # 追加可能なユーザー一覧（まだメンバーでないユーザー）
        eligible_users = []
        if can_manage:
            current_member_ids = [member.id for member in project.members]
            eligible_users = User.query.filter(
                User.is_active.is_(True), User.id.notin_(current_member_ids)
            ).all()

        form = ProjectMemberForm()
        form.user_id.choices = [
            (user.id, f"{user.display_name_or_name} ({user.email})") for user in eligible_users
        ]

        return render_template(
            "project/members.html", project=project, form=form, can_manage=can_manage
        )
    except Exception as e:
        import traceback
        from flask import current_app
        current_app.logger.error(f"メンバー管理ページエラー: {type(e).__name__}: {str(e)}")
        current_app.logger.error(traceback.format_exc())
        flash("メンバー管理ページの表示中にエラーが発生しました。", "error")
        return redirect(url_for("project.list_projects"))


@project_bp.route("/<int:project_id>/members/add", methods=["POST"])
@login_required
def add_member(project_id):
    """プロジェクトメンバー追加"""
    project = db.get_or_404(Project, project_id)

    # メンバー管理権限をチェック
    # 管理者: 常に権限あり
    # 作成者: メンバーである場合のみ権限あり
    if not (current_user.is_admin or (project.created_by == current_user.id and current_user in project.members)):
        flash("メンバーを追加する権限がありません。", "error")
        return redirect(url_for("project.members", project_id=project_id))

    form = ProjectMemberForm()

    # 追加可能なユーザー一覧を設定
    current_member_ids = [member.id for member in project.members]
    eligible_users = User.query.filter(
        User.is_active.is_(True), User.id.notin_(current_member_ids)
    ).all()
    form.user_id.choices = [
        (user.id, f"{user.display_name_or_name} ({user.email})") for user in eligible_users
    ]

    if form.validate_on_submit():
        try:
            user = User.query.get(form.user_id.data)
            if user:
                project.members.append(user)
                db.session.commit()
                flash(f"{user.display_name_or_name}をプロジェクトメンバーに追加しました。", "success")
            else:
                flash("指定されたユーザーが見つかりません。", "error")
        except Exception:
            db.session.rollback()
            flash("メンバー追加中にエラーが発生しました。", "error")

    return redirect(url_for("project.members", project_id=project_id))


@project_bp.route("/<int:project_id>/members/<int:user_id>/remove", methods=["POST"])
@login_required
def remove_member(project_id, user_id):
    """プロジェクトメンバー削除"""
    project = db.get_or_404(Project, project_id)
    user = db.get_or_404(User, user_id)

    # メンバー管理権限をチェック
    # 管理者: 常に権限あり
    # 作成者: メンバーである場合のみ権限あり
    if not (current_user.is_admin or (project.created_by == current_user.id and current_user in project.members)):
        flash("メンバーを削除する権限がありません。", "error")
        return redirect(url_for("project.members", project_id=project_id))

    try:
        project.members.remove(user)
        db.session.commit()
        flash(f"{user.display_name_or_name}をプロジェクトメンバーから削除しました。", "success")
    except Exception:
        db.session.rollback()
        flash("メンバー削除中にエラーが発生しました。", "error")

    return redirect(url_for("project.members", project_id=project_id))


@project_bp.route("/<int:project_id>/members/api", methods=["GET"])
@login_required
def get_project_members(project_id):
    """プロジェクトメンバーをJSON形式で取得するAPIエンドポイント"""
    try:
        project = db.get_or_404(Project, project_id)

        # アクセス権限チェック
        if not check_project_access(project):
            return jsonify({"error": "アクセス権限がありません"}), 403

        # プロジェクトメンバーの情報を取得
        members = [
            {
                "id": member.id,
                "name": member.display_name_or_name,
                "email": member.email
            }
            for member in project.members
            if member.is_active
        ]

        return jsonify({"members": members})
    except Exception as e:
        current_app.logger.error(f"プロジェクトメンバー取得エラー: {str(e)}")
        return jsonify({"error": "メンバー情報の取得に失敗しました"}), 500
