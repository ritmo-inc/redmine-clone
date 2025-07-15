# -*- coding: utf-8 -*-
"""
簡単化されたユーザー認証ルート
初心者向けに複雑な型注釈や高度なセキュリティ機能を削除し、
理解しやすいコードにしています。
"""

from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required, login_user, logout_user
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
    # 既にログイン済みの場合はホームページにリダイレクト
    if current_user.is_authenticated:
        return redirect(url_for("main.home"))

    if request.method == "POST":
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

        if not password:
            flash("パスワードを入力してください。", "error")
            return render_template("user/register.html")

        if len(password) < 6:
            flash("パスワードは6文字以上で入力してください。", "error")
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
            new_user = User(
                name=name,
                email=email,
                password=password_hash,
                is_admin=False,
                is_active=True,
            )

            # データベースに保存
            db.session.add(new_user)
            db.session.commit()

            flash("アカウントが作成されました。ログインしてください。", "success")
            return redirect(url_for("user.login"))

        except Exception:
            db.session.rollback()
            flash("アカウントの作成に失敗しました。", "error")

    return render_template("user/register.html")


@user_bp.route("/login", methods=["GET", "POST"])
def login():
    """
    ユーザーログイン機能

    GET: ログインフォームを表示
    POST: ログイン情報を確認してログイン処理
    """
    # 既にログイン済みの場合はホームページにリダイレクト
    if current_user.is_authenticated:
        return redirect(url_for("main.home"))

    if request.method == "POST":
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
        if user and user.password and check_password_hash(user.password, password):
            # アクティブなユーザーかチェック
            if not user.is_active:
                flash("このアカウントは無効化されています。", "error")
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
            flash("メールアドレスまたはパスワードが間違っています。", "error")

    return render_template("user/login.html")


@user_bp.route("/logout")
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
    return render_template("user/profile.html", user=current_user)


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
            return render_template("user/edit_profile.html", user=current_user)

        try:
            # ユーザー情報を更新
            current_user.name = name
            db.session.commit()

            flash("プロフィールが更新されました。", "success")
            return redirect(url_for("user.profile"))

        except Exception:
            db.session.rollback()
            flash("プロフィールの更新に失敗しました。", "error")

    return render_template("user/edit_profile.html", user=current_user)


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

        if len(new_password) < 6:
            flash("新しいパスワードは6文字以上で入力してください。", "error")
            return render_template("user/change_password.html")

        if new_password != confirm_password:
            flash("新しいパスワードと確認用パスワードが一致しません。", "error")
            return render_template("user/change_password.html")

        # 現在のパスワードの確認
        if not check_password_hash(current_user.password, current_password):
            flash("現在のパスワードが間違っています。", "error")
            return render_template("user/change_password.html")

        try:
            # 新しいパスワードをハッシュ化して保存
            new_password_hash = generate_password_hash(new_password)
            current_user.password = new_password_hash
            db.session.commit()

            flash("パスワードが変更されました。", "success")
            return redirect(url_for("user.profile"))

        except Exception:
            db.session.rollback()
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
