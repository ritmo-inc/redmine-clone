# -*- coding: utf-8 -*-
"""
管理者機能ルート
管理者専用の機能を提供
"""

from datetime import datetime, timedelta
from functools import wraps

from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from werkzeug.security import generate_password_hash

from app import db
from app.core.error_helpers import handle_database_error, validate_required_fields
from app.core.security import check_password_strength, sanitize_input, validate_email
from app.models.user import User

# Blueprintの作成
admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


def admin_required(f):
    """管理者権限チェックデコレーター"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            flash("この機能にアクセスするには管理者権限が必要です。", "error")
            return redirect(url_for("dashboard.index"))
        return f(*args, **kwargs)

    return decorated_function


@admin_bp.route("/")
@admin_bp.route("/dashboard")
@login_required
@admin_required
def dashboard():
    """
    管理者ダッシュボード

    システム全体の統計情報と最近のアクティビティを表示
    """
    try:
        # 統計データの取得
        total_users = db.session.execute(
            db.select(db.func.count(User.id))
        ).scalar() or 0

        active_users = db.session.execute(
            db.select(db.func.count(User.id)).filter(User.is_active == True)
        ).scalar() or 0

        admin_users = db.session.execute(
            db.select(db.func.count(User.id)).filter(User.is_admin == True)
        ).scalar() or 0

        # 今日の新規登録ユーザー数
        today = datetime.now().date()
        new_users_today = db.session.execute(
            db.select(db.func.count(User.id)).filter(
                db.func.date(User.created_at) == today
            )
        ).scalar() or 0

        # 最近登録されたユーザー（最新10件）
        recent_users = db.session.execute(
            db.select(User).order_by(User.created_at.desc()).limit(10)
        ).scalars().all()

        stats = {
            "total_users": total_users,
            "active_users": active_users,
            "admin_users": admin_users,
            "new_users_today": new_users_today,
        }

        return render_template(
            "admin/dashboard.html", stats=stats, recent_users=recent_users
        )

    except Exception as e:
        import traceback
        from flask import current_app
        current_app.logger.error(f"管理者ダッシュボードエラー: {type(e).__name__}: {str(e)}")
        current_app.logger.error(traceback.format_exc())
        return handle_database_error(e, "ダッシュボードの読み込み")


@admin_bp.route("/users")
@login_required
@admin_required
def list_users():
    """
    ユーザー一覧表示（管理者専用）

    全ユーザーの一覧を表示
    """
    try:
        users = db.session.execute(db.select(User).order_by(User.name)).scalars().all()
        return render_template("admin/users.html", users=users)

    except Exception as e:
        import traceback
        from flask import current_app
        current_app.logger.error(f"ユーザー一覧エラー: {type(e).__name__}: {str(e)}")
        current_app.logger.error(traceback.format_exc())
        return handle_database_error(e, "ユーザー一覧の取得")


@admin_bp.route("/users/create", methods=["GET", "POST"])
@login_required
@admin_required
def create_user():
    """
    ユーザー作成（管理者専用）

    GET: ユーザー作成フォームを表示
    POST: 新規ユーザーを作成
    """
    if request.method == "POST":
        name = sanitize_input(request.form.get("name", ""))
        email = sanitize_input(request.form.get("email", "")).lower()
        password = request.form.get("password", "").strip()
        department = sanitize_input(request.form.get("department", ""))
        is_admin = request.form.get("is_admin") == "on"
        is_active = request.form.get("is_active") == "on"

        # 必須フィールドの検証
        validation_error = validate_required_fields(
            {"name": name, "email": email, "password": password}
        )
        if validation_error:
            flash(validation_error, "error")
            return render_template("admin/create_user.html")

        # メールアドレスの形式チェック
        if not validate_email(email):
            flash("有効なメールアドレスを入力してください。", "error")
            return render_template("admin/create_user.html")

        # パスワード強度チェック
        password_check = check_password_strength(password)
        if not password_check["is_valid"]:
            flash(password_check["message"], "error")
            return render_template("admin/create_user.html")

        # メールアドレスの重複チェック
        existing_user = db.session.execute(
            db.select(User).filter_by(email=email)
        ).scalar_one_or_none()
        if existing_user:
            flash("このメールアドレスは既に登録されています。", "error")
            return render_template("admin/create_user.html")

        try:
            # 新しいユーザーを作成
            new_user = User()
            new_user.name = name
            new_user.email = email
            new_user.password_hash = generate_password_hash(password)
            new_user.department = department if department else None
            new_user.is_admin = is_admin
            new_user.is_active = is_active

            db.session.add(new_user)
            db.session.commit()

            flash(f"ユーザー「{name}」を作成しました。", "success")
            return redirect(url_for("admin.list_users"))

        except Exception as e:
            return handle_database_error(e, "ユーザー作成", "admin.create_user")

    return render_template("admin/create_user.html")


@admin_bp.route("/users/<int:user_id>/edit", methods=["GET", "POST"])
@login_required
@admin_required
def edit_user(user_id):
    """
    ユーザー編集（管理者専用）

    GET: ユーザー編集フォームを表示
    POST: ユーザー情報を更新
    """
    user = db.get_or_404(User, user_id)

    # 管理者の総数を取得
    admin_count = db.session.execute(
        db.select(db.func.count(User.id)).filter(User.is_admin == True)
    ).scalar() or 0

    if request.method == "POST":
        name = sanitize_input(request.form.get("name", ""))
        email = sanitize_input(request.form.get("email", "")).lower()
        department = sanitize_input(request.form.get("department", ""))
        is_admin = request.form.get("is_admin") == "on"
        is_active = request.form.get("is_active") == "on"

        # 必須フィールドの検証
        validation_error = validate_required_fields({"name": name, "email": email})
        if validation_error:
            flash(validation_error, "error")
            return render_template("admin/edit_user.html", user=user, admin_count=admin_count)

        # メールアドレスの形式チェック
        if not validate_email(email):
            flash("有効なメールアドレスを入力してください。", "error")
            return render_template("admin/edit_user.html", user=user, admin_count=admin_count)

        # メールアドレスの重複チェック（自分以外）
        existing_user = db.session.execute(
            db.select(User).filter(User.email == email, User.id != user.id)
        ).scalar_one_or_none()
        if existing_user:
            flash("このメールアドレスは既に使用されています。", "error")
            return render_template("admin/edit_user.html", user=user, admin_count=admin_count)

        # 最後の管理者の権限を解除しようとしている場合
        if user.is_admin and not is_admin and admin_count <= 1:
            flash("管理者が1人のため権限を解除できません。", "error")
            return render_template("admin/edit_user.html", user=user, admin_count=admin_count)

        # 最後の管理者を無効化しようとしている場合
        if user.is_admin and not is_active and admin_count <= 1:
            flash("管理者が1人のため無効化できません。", "error")
            return render_template("admin/edit_user.html", user=user, admin_count=admin_count)

        try:
            # ユーザー情報を更新
            user.name = name
            user.email = email
            user.department = department if department else None
            user.is_admin = is_admin
            user.is_active = is_active

            db.session.commit()

            flash(f"ユーザー「{name}」の情報を更新しました。", "success")
            return redirect(url_for("admin.list_users"))

        except Exception as e:
            return handle_database_error(e, "ユーザー情報の更新")

    return render_template("admin/edit_user.html", user=user, admin_count=admin_count)


@admin_bp.route("/users/<int:user_id>/toggle-status", methods=["POST"])
@login_required
@admin_required
def toggle_user_status(user_id):
    """
    ユーザーのアクティブ状態を切り替え（管理者専用）

    ユーザーを有効化または無効化
    """
    user = db.get_or_404(User, user_id)

    # 自分自身の状態は変更できない
    if user.id == current_user.id:
        flash("自分自身のアカウント状態は変更できません。", "error")
        return redirect(url_for("admin.list_users"))

    # 管理者の総数を取得
    admin_count = db.session.execute(
        db.select(db.func.count(User.id)).filter(User.is_admin == True)
    ).scalar() or 0

    # 最後の管理者を無効化しようとしている場合
    if user.is_admin and user.is_active and admin_count <= 1:
        flash("管理者が1人のため無効化できません。", "error")
        return redirect(url_for("admin.list_users"))

    try:
        user.is_active = not user.is_active
        db.session.commit()

        status = "有効化" if user.is_active else "無効化"
        flash(f"ユーザー「{user.name}」を{status}しました。", "success")

    except Exception as e:
        return handle_database_error(e, "ユーザー状態の変更")

    return redirect(url_for("admin.list_users"))


@admin_bp.route("/users/<int:user_id>/delete", methods=["POST"])
@login_required
@admin_required
def delete_user(user_id):
    """
    ユーザー削除（管理者専用）

    ユーザーを完全に削除
    """
    user = db.get_or_404(User, user_id)

    # 自分自身は削除できない
    if user.id == current_user.id:
        flash("自分自身のアカウントは削除できません。", "error")
        return redirect(url_for("admin.list_users"))

    try:
        user_name = user.name
        db.session.delete(user)
        db.session.commit()

        flash(f"ユーザー「{user_name}」を削除しました。", "success")

    except Exception as e:
        return handle_database_error(e, "ユーザーの削除")

    return redirect(url_for("admin.list_users"))
