# -*- coding: utf-8 -*-

from flask import (
    Blueprint,
    abort,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)
from flask_login import current_user, login_required, login_user, logout_user
from werkzeug.security import check_password_hash, generate_password_hash

from app import db
from app.forms.user import LoginForm, PasswordChangeForm, RegistrationForm
from app.models.user import User

# Blueprintの作成
user_bp = Blueprint("user", __name__)


@user_bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("main.index"))

    # 必須・メールの形式・パスワードの長さと一致・重複は RegistrationForm の検証で見る
    form = RegistrationForm()
    if form.validate_on_submit():
        new_user = User()
        new_user.name = form.name.data.strip()
        new_user.email = form.email.data.strip().lower()
        new_user.set_password(form.password.data)

        db.session.add(new_user)
        db.session.commit()

        flash("アカウントが正常に作成されました。ログインしてください。", "success")
        return redirect(url_for("user.login"))

    return render_template("user/register.html", form=form)


@user_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("main.index"))

    form = LoginForm()
    if form.validate_on_submit():
        user = db.session.execute(
            db.select(User).filter_by(email=form.email.data.strip().lower())
        ).scalar_one_or_none()

        if user is None or not user.check_password(form.password.data):
            flash(
                "メールアドレスまたはパスワードが正しくありません。Invalid credentials.",
                "error",
            )
        elif not user.is_active:
            flash(
                "アカウントが無効化されています。アクティブなアカウントでログインしてください。Account is inactive.",
                "error",
            )
        else:
            login_user(user, remember=form.remember.data)
            flash(f"おかえりなさい、{user.name}さん！", "success")

            # ログイン後のリダイレクト先を決定
            # next はこのサイトの中のパス（/ で始まる）だけ使う。https://… や //… を通すと、
            # このログイン画面が外のサイトへ飛ばす踏み台になる（オープンリダイレクト）。
            # ブラウザは //… と、/ が3本以上続く形を「別のサイト」と読み、\ を / と読み、
            # タブや改行を捨てて読む。だから // で始まる物・\ を含む物・表示できない文字を含む物を断る
            next_page = request.args.get("next", "")
            if (
                next_page.startswith("/")
                and not next_page.startswith("//")
                and "\\" not in next_page
                and next_page.isprintable()
            ):
                return redirect(next_page)
            return redirect(url_for("main.index"))

    return render_template("user/login.html", form=form)


@user_bp.route("/logout", methods=["GET", "POST"])
@login_required
def logout():
    logout_user()
    flash("ログアウトしました。", "info")
    return redirect(url_for("user.login"))


@user_bp.route("/profile")
@login_required
def profile():
    return render_template("user/profile.html", user=current_user)


@user_bp.route("/profile/edit", methods=["GET", "POST"])
@login_required
def edit_profile():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()

        if not name or not email:
            flash("名前とメールアドレスを入力してください。", "error")
            return render_template("user/edit_profile.html", user=current_user)

        # 名前は登録画面と同じ50文字まで。メールは列の長さの120文字まで。列より長い値は
        # PostgreSQL が保存のときに断って 500 になるので、保存の前に断る
        if len(name) > 50 or len(email) > 120:
            flash(
                "名前は50文字以内、メールアドレスは120文字以内で入力してください。",
                "error",
            )
            return render_template("user/edit_profile.html", user=current_user)

        # ユーザー名の重複チェック（自分以外）
        existing_user = db.session.execute(
            db.select(User).filter(User.name == name, User.id != current_user.id)
        ).scalar_one_or_none()
        if existing_user:
            flash("このユーザー名は既に使用されています。", "error")
            return render_template("user/edit_profile.html", user=current_user)

        # メールアドレスの重複チェック（自分以外）
        existing_user = db.session.execute(
            db.select(User).filter(User.email == email, User.id != current_user.id)
        ).scalar_one_or_none()
        if existing_user:
            flash("このメールアドレスは既に使用されています。", "error")
            return render_template("user/edit_profile.html", user=current_user)

        # ユーザー情報を更新
        current_user.name = name
        current_user.email = email
        db.session.commit()

        flash("プロフィールを更新しました。", "success")
        return redirect(url_for("user.profile"))

    return render_template("user/edit_profile.html", user=current_user)


@user_bp.route("/users")
@login_required
def list_users():
    if not current_user.is_admin:
        flash("管理者権限が必要です。", "error")
        return redirect(url_for("main.index"))

    filters = {
        "keyword": request.args.get("keyword", "").strip(),
        "role": request.args.get("role", ""),
        "status": request.args.get("status", ""),
    }
    query = db.select(User).order_by(User.name)
    if filters["keyword"]:
        pattern = f"%{filters['keyword']}%"
        query = query.filter(
            db.or_(User.name.ilike(pattern), User.email.ilike(pattern))
        )
    if filters["role"] in ("admin", "user"):
        query = query.filter(User.is_admin == (filters["role"] == "admin"))
    if filters["status"] in ("active", "inactive"):
        query = query.filter(User.is_active == (filters["status"] == "active"))

    users = db.paginate(
        query,
        page=request.args.get("page", 1, type=int),
        per_page=10,
        error_out=False,
    )
    return render_template("user/list.html", users=users, filters=filters)


@user_bp.route("/user/<int:user_id>")
@login_required
def view_user(user_id):
    user = db.get_or_404(User, user_id)
    return render_template("user/detail.html", user=user)


@user_bp.route("/user/<int:user_id>/edit", methods=["GET", "POST"])
@user_bp.route("/users/<int:user_id>/edit", methods=["GET", "POST"])  # テスト互換性
@login_required
def edit_user(user_id):
    user = db.get_or_404(User, user_id)

    # 自分のプロフィールまたは管理者のみ編集可能
    if user.id != current_user.id and not current_user.is_admin:
        flash("他のユーザーのプロフィールは編集できません。", "error")
        abort(403)

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()

        if not name or not email:
            flash("名前とメールアドレスを入力してください。", "error")
            return render_template("user/edit_user.html", user=user)

        # 名前は登録画面と同じ50文字まで。メールは列の長さの120文字まで。列より長い値は
        # PostgreSQL が保存のときに断って 500 になるので、保存の前に断る
        if len(name) > 50 or len(email) > 120:
            flash(
                "名前は50文字以内、メールアドレスは120文字以内で入力してください。",
                "error",
            )
            return render_template("user/edit_user.html", user=user)

        # ユーザー名の重複チェック（編集される人以外）
        existing_user = db.session.execute(
            db.select(User).filter(User.name == name, User.id != user.id)
        ).scalar_one_or_none()
        if existing_user:
            flash("このユーザー名は既に使用されています。", "error")
            return render_template("user/edit_user.html", user=user)

        # メールアドレスの重複チェック（編集される人以外）
        existing_user = db.session.execute(
            db.select(User).filter(User.email == email, User.id != user.id)
        ).scalar_one_or_none()
        if existing_user:
            flash("このメールアドレスは既に使用されています。", "error")
            return render_template("user/edit_user.html", user=user)

        # ユーザー情報を更新
        user.name = name
        user.email = email
        db.session.commit()

        flash("ユーザー情報を更新しました。", "success")
        return redirect(url_for("user.view_user", user_id=user.id))

    return render_template("user/edit_user.html", user=user)


@user_bp.route("/change_password", methods=["GET", "POST"])
@user_bp.route("/user/change_password", methods=["GET", "POST"])  # テスト用エイリアス
@login_required
def change_password():
    form = PasswordChangeForm()

    if form.validate_on_submit():
        current_password = form.current_password.data or ""
        new_password = form.new_password.data or ""

        # 現在のパスワードを確認
        if not check_password_hash(current_user.password_hash, current_password):
            flash("現在のパスワードが正しくありません。", "error")
            return render_template("user/password_change.html", form=form)

        # 新しいパスワードを設定
        current_user.password_hash = generate_password_hash(new_password)
        db.session.commit()

        flash("パスワードを変更しました。", "success")
        return redirect(url_for("user.profile"))

    return render_template("user/password_change.html", form=form)
