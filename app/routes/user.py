# -*- coding: utf-8 -*-
"""
ユーザー認証ルート（修正版）
セキュアなユーザー認証、登録、プロフィール管理機能を提供

このファイルは教材用にシンプル化されています。
本番環境では以下の追加対策を検討してください：
- レート制限（ブルートフォース攻撃対策）
- 2段階認証
- アカウントロック機能
- より詳細なログ記録
"""

from flask import (
    Blueprint,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)
from flask_login import current_user, login_required, login_user, logout_user
from werkzeug.security import check_password_hash, generate_password_hash

from app import db
from app.core.error_helpers import handle_database_error, validate_required_fields
from app.core.security import check_password_strength, sanitize_input, validate_email
from app.forms.user import PasswordChangeForm
from app.models.user import User

# Blueprintの作成
user_bp = Blueprint("user", __name__)


@user_bp.route("/register", methods=["GET", "POST"])
def register():
    """
    ユーザー登録機能

    GET: 登録フォームを表示
    POST: 登録データを処理してユーザーアカウントを作成
    """
    if request.method == "POST":
        # フォームからデータを取得（テンプレートのフィールド名に合わせる）
        name = sanitize_input(request.form.get("name", ""))
        email = sanitize_input(request.form.get("email", "")).lower()
        password = request.form.get("password", "").strip()
        # テンプレートのフィールド名に合わせて修正
        confirm_password = request.form.get("password_confirm", "").strip()

        # 必須フィールドの検証
        validation_error = validate_required_fields(
            {
                "name": name,
                "email": email,
                "password": password,
                "confirm_password": confirm_password,
            }
        )
        if validation_error:
            flash(validation_error, "error")
            return render_template("user/register.html")

        # メールアドレスの形式チェック
        if not validate_email(email):
            flash("有効なメールアドレスを入力してください。", "error")
            return render_template("user/register.html")

        # パスワード確認
        if password != confirm_password:
            flash("パスワードが一致しません。", "error")
            return render_template("user/register.html")

        # パスワード強度チェック
        password_check = check_password_strength(password)
        if not password_check["is_valid"]:
            flash(password_check["message"], "error")
            return render_template("user/register.html")

        # メールアドレスの重複チェック
        existing_user = db.session.execute(
            db.select(User).filter_by(email=email)
        ).scalar_one_or_none()
        if existing_user:
            flash(
                "このメールアドレスは既に登録されています。Email already registered.",
                "error",
            )
            return render_template("user/register.html")

        try:
            # 新しいユーザーを作成
            new_user = User()
            new_user.name = name
            new_user.email = email
            new_user.password_hash = generate_password_hash(password)

            db.session.add(new_user)
            db.session.commit()

            flash("アカウントが正常に作成されました。ログインしてください。", "success")
            return redirect(url_for("user.login"))

        except Exception as e:
            return handle_database_error(e, "ユーザー登録", "user.register")

    return render_template("user/register.html")


@user_bp.route("/login", methods=["GET", "POST"])
def login():
    """
    ユーザーログイン機能

    GET: ログインフォームを表示
    POST: 認証情報を確認してログイン
    """
    if current_user.is_authenticated:
        return redirect(url_for("main.index"))

    if request.method == "POST":
        email = sanitize_input(request.form.get("email", "")).lower()
        password = request.form.get("password", "").strip()
        remember = request.form.get("remember") == "on"

        # 必須フィールドの検証
        validation_error = validate_required_fields(
            {"email": email, "password": password}
        )
        if validation_error:
            flash(validation_error, "error")
            return render_template("user/login.html")

        # メールアドレスの形式チェック
        if not validate_email(email):
            flash("有効なメールアドレスを入力してください。", "error")
            return render_template("user/login.html")

        # ユーザー検索
        user = db.session.execute(
            db.select(User).filter_by(email=email)
        ).scalar_one_or_none()

        # 認証確認
        if user and check_password_hash(user.password_hash, password):
            if not user.is_active:
                flash(
                    "アカウントが無効化されています。アクティブなアカウントでログインしてください。Account is inactive.",
                    "error",
                )
            else:
                login_user(user, remember=remember)
                flash(f"おかえりなさい、{user.name}さん！", "success")

                # ログイン後のリダイレクト先を決定
                next_page = request.args.get("next")
                if next_page:
                    return redirect(next_page)
                return redirect(url_for("dashboard.index"))
        else:
            flash(
                "メールアドレスまたはパスワードが正しくありません。Invalid credentials.",
                "error",
            )

    return render_template("user/login.html")


@user_bp.route("/logout", methods=["GET", "POST"])
@login_required
def logout():
    """ユーザーログアウト機能"""
    logout_user()
    flash("ログアウトしました。", "info")
    return redirect(url_for("user.login"))


@user_bp.route("/profile")
@login_required
def profile():
    """ユーザープロフィール表示"""
    from app.models.project import Project
    from app.models.task import Task
    from app.models.comment import Comment

    # ユーザーが作成したプロジェクトを取得
    projects = db.session.execute(
        db.select(Project)
        .filter(Project.created_by == current_user.id)
        .order_by(Project.created_at.desc())
        .limit(6)  # 最大6件表示
    ).scalars().all()

    # アクティビティサマリーのデータを取得
    # 総タスク数（作成者または担当者として）
    total_tasks = db.session.execute(
        db.select(db.func.count(Task.id))
        .filter(
            db.or_(
                Task.created_by == current_user.id,
                Task.assignee_id == current_user.id
            )
        )
    ).scalar() or 0

    # 完了タスク数
    done_tasks = db.session.execute(
        db.select(db.func.count(Task.id))
        .filter(
            db.and_(
                Task.status == "done",
                db.or_(
                    Task.created_by == current_user.id,
                    Task.assignee_id == current_user.id
                )
            )
        )
    ).scalar() or 0

    # 進行中タスク数
    in_progress_tasks = db.session.execute(
        db.select(db.func.count(Task.id))
        .filter(
            db.and_(
                Task.status == "in_progress",
                db.or_(
                    Task.created_by == current_user.id,
                    Task.assignee_id == current_user.id
                )
            )
        )
    ).scalar() or 0

    # コメント数（ユーザーが投稿したコメント）
    comment_count = db.session.execute(
        db.select(db.func.count(Comment.id))
        .filter(Comment.user_id == current_user.id)
    ).scalar() or 0

    # 統計データをまとめる
    activity_stats = {
        'total_tasks': total_tasks,
        'done_tasks': done_tasks,
        'in_progress_tasks': in_progress_tasks,
        'comment_count': comment_count
    }

    return render_template("profile/index.html",
                         user=current_user,
                         projects=projects,
                         activity_stats=activity_stats)


@user_bp.route("/profile/edit", methods=["GET", "POST"])
@login_required
def edit_profile():
    """
    プロフィール編集機能

    GET: 編集フォームを表示
    POST: 変更を保存
    """
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        display_name = request.form.get("display_name", "").strip()
        department = request.form.get("department", "").strip()
        bio = request.form.get("bio", "").strip()

        # 必須フィールドの検証
        validation_error = validate_required_fields({"name": name, "email": email})
        if validation_error:
            flash(validation_error, "error")
            return render_template("user/edit_profile.html", user=current_user)

        # メールアドレスの重複チェック（自分以外）
        existing_user = db.session.execute(
            db.select(User).filter(User.email == email, User.id != current_user.id)
        ).scalar_one_or_none()
        if existing_user:
            flash("このメールアドレスは既に使用されています。", "error")
            return render_template("user/edit_profile.html", user=current_user)

        try:
            # ユーザー情報を更新
            current_user.name = name
            current_user.email = email
            current_user.display_name = display_name if display_name else None
            current_user.department = department if department else None
            current_user.profile_bio = bio if bio else None
            db.session.commit()

            flash("プロフィールを更新しました。", "success")
            return redirect(url_for("user.profile"))

        except Exception as e:
            return handle_database_error(e, "プロフィールの更新に失敗しました。")

    return render_template("user/edit_profile.html", user=current_user)


@user_bp.route("/users")
@login_required
def list_users():
    """
    ユーザー一覧表示（管理者用）

    管理者のみアクセス可能
    """
    if not current_user.is_admin:
        flash("管理者権限が必要です。", "error")
        return redirect(url_for("dashboard.index"))

    try:
        page = request.args.get("page", 1, type=int)
        per_page = 10  # 1ページあたりの表示件数

        users = db.paginate(
            db.select(User).order_by(User.name),
            page=page,
            per_page=per_page,
            error_out=False,
        )

        return render_template("user/list.html", users=users)

    except Exception as e:
        return handle_database_error(e, "ユーザー一覧の取得に失敗しました。")


# エイリアス：テンプレートの互換性のため
@user_bp.route("/user_list")
@login_required
def user_list():
    """互換性のためのエイリアス"""
    return list_users()


@user_bp.route("/user/<int:user_id>")
@login_required
def view_user(user_id):
    """ユーザー詳細表示"""
    user = db.get_or_404(User, user_id)
    return render_template("user/detail.html", user=user)


@user_bp.route("/user/<int:user_id>/edit", methods=["GET", "POST"])
@user_bp.route("/users/<int:user_id>/edit", methods=["GET", "POST"])  # テスト互換性
@login_required
def edit_user(user_id):
    """ユーザー編集"""
    user = db.get_or_404(User, user_id)

    # 自分のプロフィールまたは管理者のみ編集可能
    if user.id != current_user.id and not current_user.is_admin:
        flash("他のユーザーのプロフィールは編集できません。", "error")
        from flask import abort

        abort(403)

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()

        # 必須フィールドの検証
        validation_error = validate_required_fields({"name": name, "email": email})
        if validation_error:
            flash(validation_error, "error")
            return render_template("user/edit_user.html", user=user)

        # メールアドレスの重複チェック（自分以外）
        existing_user = db.session.execute(
            db.select(User).filter(User.email == email, User.id != user.id)
        ).scalar_one_or_none()
        if existing_user:
            flash("このメールアドレスは既に使用されています。", "error")
            return render_template("user/edit_user.html", user=user)

        try:
            # ユーザー情報を更新
            user.name = name
            user.email = email
            db.session.commit()

            flash("ユーザー情報を更新しました。", "success")
            return redirect(url_for("user.view_user", user_id=user.id))

        except Exception as e:
            return handle_database_error(e, "ユーザー情報の更新に失敗しました。")

    return render_template("user/edit_user.html", user=user)


@user_bp.route("/profile/activity")
@login_required
def activity_history():
    """ユーザーのアクティビティ履歴表示"""
    from app.models.project import Project
    from app.models.task import Task
    from app.models.comment import Comment
    from datetime import datetime, timedelta

    # ページネーション設定
    page = request.args.get("page", 1, type=int)
    per_page = 20

    # 日付フィルター
    days = request.args.get("days", 30, type=int)
    start_date = datetime.now() - timedelta(days=days)

    activities = []

    # コメント投稿履歴
    comments = db.session.execute(
        db.select(Comment, Task.title.label('task_title'))
        .join(Task, Comment.task_id == Task.id)
        .filter(Comment.user_id == current_user.id)
        .filter(Comment.created_at >= start_date)
    ).all()

    for comment_data in comments:
        comment = comment_data[0]
        task_title = comment_data[1]
        activities.append({
            'date': comment.created_at,
            'type': 'comment',
            'icon': 'fas fa-comment',
            'color': 'info',
            'description': f'タスク「{task_title}」にコメントを投稿しました',
            'detail': comment.content[:100] + ('...' if len(comment.content) > 100 else ''),
            'url': f'/task/detail/{comment.task_id}'
        })

    # タスク作成履歴
    tasks_created = db.session.execute(
        db.select(Task)
        .filter(Task.created_by == current_user.id)
        .filter(Task.created_at >= start_date)
    ).scalars().all()

    for task in tasks_created:
        activities.append({
            'date': task.created_at,
            'type': 'task_created',
            'icon': 'fas fa-plus-circle',
            'color': 'success',
            'description': f'新しいタスク「{task.title}」を作成しました',
            'detail': task.description[:100] + ('...' if task.description and len(task.description) > 100 else '') if task.description else '',
            'url': f'/task/detail/{task.id}'
        })

    # タスク更新履歴（updated_atが作成日時と異なる場合）
    tasks_updated = db.session.execute(
        db.select(Task)
        .filter(
            db.or_(
                Task.created_by == current_user.id,
                Task.assignee_id == current_user.id
            )
        )
        .filter(Task.updated_at >= start_date)
        .filter(Task.updated_at > Task.created_at)
    ).scalars().all()

    for task in tasks_updated:
        activities.append({
            'date': task.updated_at,
            'type': 'task_updated',
            'icon': 'fas fa-edit',
            'color': 'warning',
            'description': f'タスク「{task.title}」を更新しました',
            'detail': f'ステータス: {task.status}',
            'url': f'/task/detail/{task.id}'
        })

    # プロジェクト作成履歴
    projects_created = db.session.execute(
        db.select(Project)
        .filter(Project.created_by == current_user.id)
        .filter(Project.created_at >= start_date)
    ).scalars().all()

    for project in projects_created:
        activities.append({
            'date': project.created_at,
            'type': 'project_created',
            'icon': 'fas fa-folder-plus',
            'color': 'primary',
            'description': f'新しいプロジェクト「{project.name}」を作成しました',
            'detail': project.description[:100] + ('...' if project.description and len(project.description) > 100 else '') if project.description else '',
            'url': f'/project/detail/{project.id}'
        })

    # 時系列でソート（新しい順）
    activities.sort(key=lambda x: x['date'], reverse=True)

    # ページネーション
    total = len(activities)
    start = (page - 1) * per_page
    end = start + per_page
    activities_page = activities[start:end]

    # ページネーション情報
    has_prev = page > 1
    has_next = end < total
    prev_num = page - 1 if has_prev else None
    next_num = page + 1 if has_next else None

    return render_template("profile/activity.html",
                         activities=activities_page,
                         user=current_user,
                         page=page,
                         has_prev=has_prev,
                         has_next=has_next,
                         prev_num=prev_num,
                         next_num=next_num,
                         total=total,
                         days=days)


@user_bp.route("/change_password", methods=["GET", "POST"])
@user_bp.route("/user/change_password", methods=["GET", "POST"])  # テスト用エイリアス
@login_required
def change_password():
    """パスワード変更"""
    form = PasswordChangeForm()

    if form.validate_on_submit():
        current_password = form.current_password.data or ""
        new_password = form.new_password.data or ""

        # 現在のパスワードを確認
        if not check_password_hash(current_user.password_hash, current_password):
            flash("現在のパスワードが正しくありません。", "error")
            return render_template("user/password_change.html", form=form)

        try:
            # 新しいパスワードを設定
            current_user.password_hash = generate_password_hash(new_password)
            db.session.commit()

            flash("パスワードを変更しました。", "success")
            return redirect(url_for("user.profile"))

        except Exception as e:
            return handle_database_error(e, "パスワードの変更に失敗しました。")

    return render_template("user/password_change.html", form=form)


# 管理者機能は admin.py に移動しました
# admin_create_user, admin_edit_user, admin_delete_user は admin.py を参照してください
