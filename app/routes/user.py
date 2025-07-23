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
from app.core.security import check_password_strength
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
        # フォームからデータを取得
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "").strip()
        confirm_password = request.form.get("confirm_password", "").strip()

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
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            flash("このメールアドレスは既に登録されています。", "error")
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
            return handle_database_error(e, "ユーザー登録に失敗しました。")

    return render_template("user/register.html")


@user_bp.route("/login", methods=["GET", "POST"])
def login():
    """
    ユーザーログイン機能

    GET: ログインフォームを表示
    POST: 認証情報を確認してログイン
    """
    if current_user.is_authenticated:
        return redirect(url_for("main.home"))

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "").strip()
        remember = request.form.get("remember") == "on"

        # 必須フィールドの検証
        validation_error = validate_required_fields(
            {"email": email, "password": password}
        )
        if validation_error:
            flash(validation_error, "error")
            return render_template("user/login.html")

        # ユーザー検索
        user = User.query.filter_by(email=email).first()

        # 認証確認
        if (
            user
            and user.is_active
            and check_password_hash(user.password_hash, password)
        ):
            login_user(user, remember=remember)
            flash(f"おかえりなさい、{user.name}さん！", "success")

            # ログイン後のリダイレクト先を決定
            next_page = request.args.get("next")
            if next_page:
                return redirect(next_page)
            return redirect(url_for("main.home"))
        else:
            flash("メールアドレスまたはパスワードが正しくありません。", "error")

    return render_template("user/login.html")


@user_bp.route("/logout")
@login_required
def logout():
    """ユーザーログアウト機能"""
    logout_user()
    flash("ログアウトしました。", "info")
    return redirect(url_for("main.home"))


@user_bp.route("/profile")
@login_required
def profile():
    """ユーザープロフィール表示"""
    return render_template("user/profile.html", user=current_user)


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

        # 必須フィールドの検証
        validation_error = validate_required_fields({"name": name, "email": email})
        if validation_error:
            flash(validation_error, "error")
            return render_template("user/edit_profile.html", user=current_user)

        # メールアドレスの重複チェック（自分以外）
        existing_user = User.query.filter(
            User.email == email, User.id != current_user.id
        ).first()
        if existing_user:
            flash("このメールアドレスは既に使用されています。", "error")
            return render_template("user/edit_profile.html", user=current_user)

        try:
            # ユーザー情報を更新
            current_user.name = name
            current_user.email = email
            db.session.commit()

            flash("プロフィールを更新しました。", "success")
            return redirect(url_for("user.profile"))

        except Exception as e:
            return handle_database_error(e, "プロフィールの更新に失敗しました。")

    return render_template("user/edit_profile.html", user=current_user)


@user_bp.route("/profile/change_password", methods=["GET", "POST"])
@login_required
def change_password():
    """
    パスワード変更機能

    GET: パスワード変更フォームを表示
    POST: パスワードを変更
    """
    form = PasswordChangeForm()

    if form.validate_on_submit():
        current_password = form.current_password.data or ""
        new_password = form.new_password.data or ""

        # データが空でないかチェック
        if not current_password or not new_password:
            flash("すべてのフィールドを入力してください。", "error")
            return render_template("user/change_password.html", form=form)

        # 現在のパスワードを確認
        if not check_password_hash(current_user.password_hash, current_password):
            flash("現在のパスワードが正しくありません。", "error")
            return render_template("user/change_password.html", form=form)

        # 新しいパスワードの強度チェック
        password_check = check_password_strength(new_password)
        if not password_check["is_valid"]:
            flash(password_check["message"], "error")
            return render_template("user/change_password.html", form=form)

        try:
            # パスワードを更新
            current_user.password_hash = generate_password_hash(new_password)
            db.session.commit()

            flash("パスワードを変更しました。", "success")
            return redirect(url_for("user.profile"))

        except Exception as e:
            return handle_database_error(e, "パスワードの変更に失敗しました。")

    return render_template("user/change_password.html", form=form)


@user_bp.route("/users")
@login_required
def list_users():
    """
    ユーザー一覧表示（管理者用）

    管理者のみアクセス可能
    """
    if not current_user.is_admin:
        flash("管理者権限が必要です。", "error")
        return redirect(url_for("main.home"))

    try:
        page = request.args.get("page", 1, type=int)
        per_page = 10  # 1ページあたりの表示件数

        users = User.query.paginate(page=page, per_page=per_page, error_out=False)

        return render_template("user/list.html", users=users)

    except Exception as e:
        return handle_database_error(e, "ユーザー一覧の取得に失敗しました。")


# エイリアス：テンプレートの互換性のため
@user_bp.route("/user_list")
@login_required
def user_list():
    """互換性のためのエイリアス"""
    return list_users()


# 管理者機能は admin.py に移動しました
# admin_create_user, admin_edit_user, admin_delete_user は admin.py を参照してください
