"""
管理者機能ルート - 初心者向けシンプル実装
管理者専用の機能を分離して整理

教材での特徴：
- 基本的な管理機能に限定
- 権限チェックを明確化
- エラーハンドリングを統一
"""

from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from werkzeug.security import generate_password_hash

from app import db
from app.core.error_helpers import handle_database_error, validate_required_fields
from app.models.user import User

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


def require_admin():
    """管理者権限をチェックするヘルパー関数"""
    if not current_user.is_authenticated or not current_user.is_admin:
        flash("管理者権限が必要です。", "error")
        return redirect(url_for("main.home"))
    return None


@admin_bp.route("/users")
@login_required
def list_users():
    """管理者専用：ユーザー一覧管理"""
    redirect_response = require_admin()
    if redirect_response:
        return redirect_response

    users = db.session.execute(db.select(User).order_by(User.name)).scalars().all()
    return render_template("admin/users.html", users=users)


@admin_bp.route("/users/create", methods=["GET", "POST"])
@login_required
def create_user():
    """管理者専用：新規ユーザー作成"""
    redirect_response = require_admin()
    if redirect_response:
        return redirect_response

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        is_admin = request.form.get("is_admin") == "on"

        # 基本的なバリデーション（ヘルパー関数を使用）
        validation_error = validate_required_fields(
            {"名前": name, "メールアドレス": email, "パスワード": password}
        )
        if validation_error:
            flash(validation_error, "error")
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
            new_user.is_admin = is_admin
            new_user.is_active = True

            db.session.add(new_user)
            db.session.commit()

            flash(f"ユーザー '{name}' が作成されました。", "success")
            return redirect(url_for("admin.list_users"))

        except Exception as e:
            return handle_database_error(
                e, "ユーザー作成", "admin.create_user", "ユーザーの作成に失敗しました。"
            )

    return render_template("admin/create_user.html")


@admin_bp.route("/users/<int:user_id>/edit", methods=["GET", "POST"])
@login_required
def edit_user(user_id):
    """管理者専用：ユーザー情報編集"""
    redirect_response = require_admin()
    if redirect_response:
        return redirect_response

    user = db.get_or_404(User, user_id)

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        is_admin = request.form.get("is_admin") == "on"
        is_active = request.form.get("is_active") == "on"
        new_password = request.form.get("password", "").strip()

        # 基本的なバリデーション
        validation_error = validate_required_fields(
            {"名前": name, "メールアドレス": email}
        )
        if validation_error:
            flash(validation_error, "error")
            return render_template("admin/edit_user.html", user=user)

        # メールアドレスの重複チェック（自分以外）
        existing_user = db.session.execute(
            db.select(User).filter(User.email == email, User.id != user_id)
        ).scalar_one_or_none()
        if existing_user:
            flash("このメールアドレスは既に使用されています。", "error")
            return render_template("admin/edit_user.html", user=user)

        try:
            # ユーザー情報を更新
            user.name = name
            user.email = email
            user.is_admin = is_admin
            user.is_active = is_active

            # パスワードが入力されている場合は更新
            if new_password:
                user.password_hash = generate_password_hash(new_password)

            db.session.commit()
            flash(f"ユーザー '{name}' の情報を更新しました。", "success")
            return redirect(url_for("admin.list_users"))

        except Exception as e:
            return handle_database_error(
                e,
                "ユーザー情報更新",
                "admin.edit_user",
                "ユーザー情報の更新に失敗しました。",
            )

    return render_template("admin/edit_user.html", user=user)


@admin_bp.route("/users/<int:user_id>/delete", methods=["POST"])
@login_required
def delete_user(user_id):
    """管理者専用：ユーザー削除（非アクティブ化）"""
    redirect_response = require_admin()
    if redirect_response:
        return redirect_response

    user = db.get_or_404(User, user_id)

    # 自分自身は削除できない
    if user.id == current_user.id:
        flash("自分自身を削除することはできません。", "error")
        return redirect(url_for("admin.list_users"))

    try:
        # 完全削除ではなく非アクティブ化（安全のため）
        user.is_active = False
        db.session.commit()
        flash(f"ユーザー '{user.name}' を非アクティブにしました。", "success")

    except Exception as e:
        return handle_database_error(
            e, "ユーザー削除", "admin.list_users", "ユーザーの削除に失敗しました。"
        )

    return redirect(url_for("admin.list_users"))
