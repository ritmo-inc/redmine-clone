# -*- coding: utf-8 -*-
"""
簡単化されたユーザー認証ルート
初心者向けに複雑な型注釈や高度なセキュリティ機能を削除し、
理解しやすいコードにしています。
"""

import re

from flask import (
    Blueprint,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)
from flask_login import current_user, login_required, login_user, logout_user
from sqlalchemy.exc import IntegrityError
from werkzeug.security import check_password_hash, generate_password_hash

from app import db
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
        # POST時は登録処理を実行（ログイン済みでも処理を継続）
        # フォームからデータを取得
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        password_confirm = request.form.get("password_confirm", "")

        # 基本的なバリデーション
        if not name:
            flash("名前を入力してください。", "error")
            return render_template("user/register.html")

        if not email:
            flash("メールアドレスを入力してください。", "error")
            return render_template("user/register.html")

        # メールアドレス形式のチェック
        email_pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
        if not re.match(email_pattern, email):
            flash("有効なメールアドレスを入力してください。", "error")
            return render_template("user/register.html")

        if not password:
            flash("パスワードを入力してください。", "error")
            return render_template("user/register.html")

        if len(password) < 8:
            flash("パスワードは8文字以上で入力してください。", "error")
            return render_template("user/register.html")

        if password != password_confirm:
            flash("パスワードと確認用パスワードが一致しません。", "error")
            return render_template("user/register.html")

        # 既存ユーザーのチェック
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            flash("このメールアドレスは既に登録されています。", "error")
            return render_template("user/register.html")

        try:
            # パスワードをハッシュ化
            password_hash = generate_password_hash(password)

            # 新しいユーザーを作成
            new_user = User()
            new_user.name = name
            new_user.email = email
            new_user.password_hash = password_hash
            new_user.is_admin = False
            new_user.is_active = True

            # データベースに保存
            db.session.add(new_user)
            db.session.commit()

            flash("アカウントが作成されました。ログインしてください。", "success")
            return redirect(url_for("user.login"))

        except IntegrityError:
            db.session.rollback()
            flash("このメールアドレスは既に登録されています。", "error")
        except (ValueError, AttributeError) as e:
            db.session.rollback()
            current_app.logger.error(f"User registration validation error: {e}")
            flash("入力データに問題があります。", "error")
        except Exception as e:
            db.session.rollback()
            current_app.logger.error(f"User registration failed: {e}")
            flash("アカウントの作成に失敗しました。", "error")

    # GET時: ログイン済みユーザーはダッシュボードに移動（POSTは除く）
    if request.method == "GET" and current_user.is_authenticated:
        return redirect(url_for("main.home"))

    return render_template("user/register.html")


@user_bp.route("/login", methods=["GET", "POST"])
def login():
    """
    ユーザーログイン機能

    GET: ログインフォームを表示
    POST: ログイン情報を確認してログイン処理
    """

    if request.method == "POST":
        # POST時は認証処理を実行（ログイン済みでも処理を継続）
        # フォームからデータを取得
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        remember_me = request.form.get("remember_me") == "y"

        # 基本的なバリデーション
        if not email:
            flash("メールアドレスを入力してください。", "error")
            return render_template("user/login.html")

        if not password:
            flash("パスワードを入力してください。", "error")
            return render_template("user/login.html")

        # ユーザーの検索
        user = User.query.filter_by(email=email).first()

        # ユーザーが存在し、パスワードが正しい場合
        if (
            user
            and user.password_hash
            and check_password_hash(user.password_hash, password)
        ):
            # アクティブなユーザーかチェック
            if not user.is_active:
                flash("このアカウントはアクティブではありません。", "error")
                return render_template("user/login.html")

            # ログイン処理
            login_user(user, remember=remember_me)
            flash(f"おかえりなさい、{user.name}さん！", "success")

            # ログイン前にアクセスしようとしたページがあれば、そこにリダイレクト
            next_page = request.args.get("next")
            if next_page:
                return redirect(next_page)

            return redirect(url_for("main.home"))
        else:
            flash("Invalid email or password.", "error")
            return render_template("user/login.html")

    # GET時: ログイン済みユーザーはダッシュボードに移動（POSTは除く）
    if request.method == "GET" and current_user.is_authenticated:
        return redirect(url_for("main.home"))

    return render_template("user/login.html")


@user_bp.route("/logout", methods=["GET", "POST"])
@login_required
def logout():
    """
    ログアウト機能
    現在のユーザーをログアウトして、ログインページにリダイレクト
    """
    user_name = current_user.name
    logout_user()
    flash(f"{user_name}さん、お疲れ様でした！", "info")
    return redirect(url_for("user.login"))


@user_bp.route("/profile")
@login_required
def profile():
    """
    ユーザープロフィール表示
    現在ログイン中のユーザーの情報を表示
    """
    return render_template("user/account.html", user=current_user)


@user_bp.route("/profile/edit", methods=["GET", "POST"])
@login_required
def edit_profile():
    """
    プロフィール編集機能

    GET: 編集フォームを表示
    POST: 編集内容を保存
    """
    if request.method == "POST":
        # フォームからデータを取得
        name = request.form.get("name", "").strip()

        # 基本的なバリデーション
        if not name:
            flash("名前を入力してください。", "error")
            return render_template("user/edit.html", user=current_user)

        try:
            # ユーザー情報を更新
            current_user.name = name
            db.session.commit()

            flash("プロフィールが更新されました。", "success")
            return redirect(url_for("user.profile"))

        except Exception:
            db.session.rollback()
            flash("プロフィールの更新に失敗しました。", "error")

    return render_template("user/edit.html", user=current_user)


@user_bp.route("/change_password", methods=["GET", "POST"])
@login_required
def change_password():
    """
    パスワード変更機能

    GET: パスワード変更フォームを表示
    POST: パスワードを変更
    """
    if request.method == "POST":
        # フォームからデータを取得
        current_password = request.form.get("current_password", "")
        new_password = request.form.get("new_password", "")
        confirm_password = request.form.get("confirm_password", "")

        # 基本的なバリデーション
        if not current_password:
            flash("現在のパスワードを入力してください。", "error")
            return render_template("user/change_password.html")

        if not new_password:
            flash("新しいパスワードを入力してください。", "error")
            return render_template("user/change_password.html")

        if len(new_password) < 8:
            flash("新しいパスワードは8文字以上で入力してください。", "error")
            return render_template("user/change_password.html")

        if new_password != confirm_password:
            flash("新しいパスワードと確認用パスワードが一致しません。", "error")
            return render_template("user/change_password.html")

        # 現在のパスワードの確認
        if not check_password_hash(current_user.password_hash, current_password):
            flash("現在のパスワードが間違っています。", "error")
            return render_template("user/change_password.html")

        try:
            # 新しいパスワードをハッシュ化して保存
            new_password_hash = generate_password_hash(new_password)
            current_user.password_hash = new_password_hash
            db.session.commit()

            flash("パスワードが変更されました。", "success")
            return redirect(url_for("user.profile"))

        except (ValueError, AttributeError) as e:
            db.session.rollback()
            current_app.logger.error(f"Password change validation error: {e}")
            flash("入力データに問題があります。", "error")
        except Exception as e:
            db.session.rollback()
            current_app.logger.error(f"Password change failed: {e}")
            flash("パスワードの変更に失敗しました。", "error")

    return render_template("user/change_password.html")


@user_bp.route("/users")
@login_required
def list_users():
    """
    ユーザー一覧表示
    全てのアクティブなユーザーの一覧を表示
    """
    # アクティブなユーザーのみを取得
    users = User.query.filter_by(is_active=True).order_by(User.name).all()

    return render_template("user/list.html", users=users)


@user_bp.route("/admin/users")
@login_required
def admin_users():
    """
    管理者専用：ユーザー一覧管理
    """
    if not current_user.is_admin:
        flash("管理者権限が必要です。", "error")
        return redirect(url_for("project.list_projects"))

    return list_users()


@user_bp.route("/user/<int:user_id>")
@login_required
def user_profile(user_id):
    """
    ユーザープロファイル表示（互換性のため）
    """
    return view_user(user_id)


@user_bp.route("/user/<int:user_id>/edit", methods=["GET", "POST"])
@login_required
def user_edit_profile(user_id):
    """
    ユーザープロファイル編集（互換性のため）
    """
    # 本人のプロフィール編集の場合
    if current_user.id == user_id:
        if request.method == "POST":
            # フォームからデータを取得
            name = request.form.get("name", "").strip()
            email = request.form.get("email", "").strip().lower()

            # 基本的なバリデーション
            if not name:
                flash("名前を入力してください。", "error")
                return render_template("user/edit.html", user=current_user)

            try:
                # ユーザー情報を更新
                current_user.name = name
                if email:  # メールアドレスが提供された場合のみ更新
                    current_user.email = email
                db.session.commit()

                flash("プロフィールが更新されました。", "success")
                return redirect(url_for("user.profile"))

            except Exception:
                db.session.rollback()
                flash("プロフィールの更新に失敗しました。", "error")

        return render_template("user/edit.html", user=current_user)

    # 管理者が他のユーザーを編集する場合
    elif current_user.is_admin:
        return admin_edit_user(user_id)

    # それ以外は403
    else:
        return render_template("errors/403.html"), 403


@user_bp.route("/user/change_password", methods=["GET", "POST"])
@login_required
def user_change_password():
    """
    パスワード変更機能（互換性のため）
    """
    return change_password()


@user_bp.route("/users/<int:user_id>")
@login_required
def view_user(user_id):
    """
    特定のユーザーの詳細表示

    Args:
        user_id: 表示するユーザーのID
    """
    # ユーザーを検索
    user = User.query.get_or_404(user_id)

    # アクティブでないユーザーは表示しない
    if not user.is_active:
        flash("このユーザーは存在しません。", "error")
        return redirect(url_for("user.list_users"))

    return render_template("user/detail.html", user=user)


@user_bp.route("/users/create", methods=["GET", "POST"])
@login_required
def create_user():
    """
    管理者専用：新規ユーザー作成
    """
    if not current_user.is_admin:
        flash("管理者権限が必要です。", "error")
        return redirect(url_for("main.home"))

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        is_admin = request.form.get("is_admin") == "on"

        # 基本的なバリデーション
        if not name or not email or not password:
            flash("すべての必須フィールドを入力してください。", "error")
            return render_template("user/create.html")

        # メールアドレスの重複チェック
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            flash("このメールアドレスは既に登録されています。", "error")
            return render_template("user/create.html")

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
            return redirect(url_for("user.list_users"))

        except Exception:
            db.session.rollback()
            flash("ユーザーの作成に失敗しました。", "error")

    return render_template("user/create.html")


@user_bp.route("/users/add", methods=["GET", "POST"])
@login_required
def add_user():
    """
    管理者専用：新規ユーザー追加（create_userのエイリアス）
    """
    return create_user()


@user_bp.route("/users/<int:user_id>/edit", methods=["GET", "POST"])
@login_required
def admin_edit_user(user_id):
    """
    管理者専用：ユーザー情報編集
    """
    if not current_user.is_admin:
        return render_template("errors/403.html"), 403

    user = User.query.get_or_404(user_id)

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        is_admin = request.form.get("is_admin") == "on"
        is_active = request.form.get("is_active") == "on"
        new_password = request.form.get("password", "").strip()

        # 基本的なバリデーション
        if not name or not email:
            flash("名前とメールアドレスは必須です。", "error")
            return render_template("user/edit.html", user=user)

        # メールアドレスの重複チェック（自分以外）
        existing_user = User.query.filter(
            User.email == email, User.id != user_id
        ).first()
        if existing_user:
            flash("このメールアドレスは既に使用されています。", "error")
            return render_template("user/edit.html", user=user)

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
            return redirect(url_for("user.list_users"))

        except Exception:
            db.session.rollback()
            flash("ユーザー情報の更新に失敗しました。", "error")

    return render_template("user/edit.html", user=user)


@user_bp.route("/users/<int:user_id>/delete", methods=["POST"])
@login_required
def admin_delete_user(user_id):
    """
    管理者専用：ユーザー削除
    """
    if not current_user.is_admin:
        flash("管理者権限が必要です。", "error")
        return redirect(url_for("main.home"))

    # 自分自身は削除できない
    if user_id == current_user.id:
        flash("自分自身を削除することはできません。", "error")
        return redirect(url_for("user.list_users"))

    user = User.query.get_or_404(user_id)

    try:
        # ソフト削除（is_activeをFalseに設定）
        user.is_active = False
        db.session.commit()

        flash(f"ユーザー '{user.name}' を削除しました。", "success")

    except Exception:
        db.session.rollback()
        flash("ユーザーの削除に失敗しました。", "error")

    return redirect(url_for("user.list_users"))


# エイリアス：テンプレートの互換性のため
@user_bp.route("/user_list")
@login_required
def user_list():
    """
    互換性のためのエイリアス
    """
    return list_users()
