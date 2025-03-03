from datetime import datetime, timedelta
from functools import wraps
from typing import Any, Callable, Optional, Union

from flask import (
    Blueprint,
    Response,
    abort,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_login import current_user, login_required, login_user, logout_user
from sqlalchemy.exc import IntegrityError
from sqlalchemy.sql import text
from werkzeug.security import check_password_hash, generate_password_hash

from app import db
from app.core.exceptions import ValidationError
from app.core.security import sanitize_input, validate_password_strength
from app.task.model import Task
from app.user.form import LoginForm, RegistrationForm, UserForm
from app.user.model import Activity, User

user = Blueprint("user", __name__)

# レート制限の設定
limiter = Limiter(
    key_func=get_remote_address, default_limits=["200 per day", "50 per hour"]
)


def admin_required(f: Callable) -> Callable:
    @wraps(f)
    def decorated_function(*args: Any, **kwargs: Any) -> Any:
        if not current_user.is_authenticated or not current_user.is_admin:
            current_app.logger.warning(
                f"Unauthorized admin access attempt by user {current_user.id if current_user.is_authenticated else 'anonymous'}"
            )
            abort(403)
        return f(*args, **kwargs)

    return decorated_function


@user.route("/register", methods=["GET", "POST"])
@limiter.limit("5 per hour")  # 登録試行回数の制限
def register() -> Union[str, Response]:
    if current_user.is_authenticated:
        return redirect(url_for("main.home"))

    form = RegistrationForm()
    if form.validate_on_submit():
        try:
            # パスワード強度の検証
            if form.password.data:
                validate_password_strength(form.password.data)
                hashed_password = generate_password_hash(
                    form.password.data, method="pbkdf2:sha256:100000"
                )
            else:
                hashed_password = None

            # 入力値のサニタイズ
            name = sanitize_input(form.name.data.strip())
            email = sanitize_input(form.email.data.lower().strip())

            user = User(
                name=name,
                email=email,
                password=hashed_password,
                is_admin=False,  # 管理者は登録フォームから作成不可
            )
            db.session.add(user)
            db.session.commit()

            flash("アカウントが作成されました！ログインしてください。", "success")
            return redirect(url_for("user.login"))

        except ValidationError as e:
            flash(str(e), "danger")
        except IntegrityError:
            db.session.rollback()
            flash("このメールアドレスは既に登録されています。", "danger")
        except Exception as e:
            db.session.rollback()
            current_app.logger.error(f"User registration error: {str(e)}")
            flash("アカウントの作成中にエラーが発生しました。", "danger")

    return render_template("user/register.html", title="Register", form=form)


@user.route("/login", methods=["GET", "POST"])
@limiter.limit("10 per minute")  # ログイン試行回数の制限
def login() -> Union[str, Response]:
    if current_user.is_authenticated:
        return redirect(url_for("main.home"))

    form = LoginForm()
    if form.validate_on_submit():
        try:
            email = sanitize_input(form.email.data.lower().strip())
            user = User.query.filter_by(email=email).first()

            if user and check_password_hash(user.password, form.password.data):
                if user.is_active:
                    login_user(user, remember=form.remember.data)
                    user.last_login = datetime.utcnow()
                    db.session.commit()

                    next_page = request.args.get("next")
                    if next_page and next_page.startswith("/"):  # 相対URLのみ許可
                        return redirect(next_page)
                    return redirect(url_for("main.home"))
                else:
                    flash("このアカウントは無効化されています。", "danger")
            else:
                flash(
                    "ログインに失敗しました。メールアドレスまたはパスワードが正しくありません。",
                    "danger",
                )
                current_app.logger.warning(f"Failed login attempt for email: {email}")
        except Exception as e:
            current_app.logger.error(f"Login error: {str(e)}")
            flash("ログイン処理中にエラーが発生しました。", "danger")

    return render_template("user/login.html", title="Login", form=form)


@user.route("/logout", methods=["GET", "POST"])
@login_required
def logout() -> Response:
    logout_user()
    return redirect(url_for("main.home"))


@user.route("/account")
@login_required
def account() -> str:
    return render_template("user/account.html", title="Account", user=current_user)


@user.route("/admin/user")
@login_required
@admin_required
def user_list() -> str:
    # フィルターパラメータの取得
    keyword = request.args.get("keyword", "").strip()
    role = request.args.get("role", "")
    status = request.args.get("status", "")

    # クエリの構築
    query = User.query

    if keyword:
        query = query.filter(
            (User.name.ilike(f"%{keyword}%")) | (User.email.ilike(f"%{keyword}%"))
        )

    if role:
        if role == "admin":
            query = query.filter(User.is_admin == True)
        elif role == "user":
            query = query.filter(User.is_admin == False)

    if status:
        if status == "active":
            query = query.filter(User.is_active == True)
        elif status == "inactive":
            query = query.filter(User.is_active == False)

    users = query.all()
    form = RegistrationForm()
    return render_template(
        "user/list.html", title="ユーザー一覧", users=users, form=form
    )


@user.route("/admin/user/add", methods=["GET", "POST"])
@login_required
@admin_required
def add_user() -> Union[str, Response]:
    form = RegistrationForm()
    if form.validate_on_submit():
        try:
            if form.password.data:
                validate_password_strength(form.password.data)
                hashed_password = generate_password_hash(
                    form.password.data, method="pbkdf2:sha256:100000"
                )
            else:
                hashed_password = None

            name = sanitize_input(form.name.data.strip())
            email = sanitize_input(form.email.data.lower().strip())

            user = User(
                name=name,
                email=email,
                password=hashed_password,
                is_admin=form.is_admin.data,
            )
            db.session.add(user)
            db.session.commit()

            flash(f"ユーザー {name} が作成されました。", "success")
            return redirect(url_for("user.user_list"))

        except ValidationError as e:
            flash(str(e), "danger")
        except IntegrityError:
            db.session.rollback()
            flash("このメールアドレスは既に登録されています。", "danger")
        except Exception as e:
            db.session.rollback()
            current_app.logger.error(f"User creation error: {str(e)}")
            flash("ユーザーの作成中にエラーが発生しました。", "danger")

    return render_template("user/add.html", title="ユーザー追加", form=form)


@user.route("/admin/user/edit/<int:user_id>", methods=["GET", "POST"])
@login_required
def admin_edit_user(user_id: int) -> Union[str, Response]:
    if not current_user.is_admin:
        abort(403)
    user = User.query.get_or_404(user_id)
    form = RegistrationForm()
    if form.validate_on_submit():
        user.name = form.name.data
        user.email = form.email.data
        if form.password.data:
            user.password = generate_password_hash(form.password.data)
        db.session.commit()
        flash("ユーザー情報が更新されました！", "success")
        return redirect(url_for("user.user_list"))
    elif request.method == "GET":
        form.name.data = user.name
        form.email.data = user.email
    return render_template(
        "user/edit.html", title="ユーザーを編集", form=form, button_text="更新"
    )


@user.route("/admin/user/delete/<int:user_id>", methods=["POST"])
@login_required
def admin_delete_user(user_id: int) -> Response:
    if not current_user.is_admin:
        abort(403)
    try:
        user = User.query.get_or_404(user_id)

        # プロジェクトメンバーシップの削除
        user.projects = []

        # ユーザーに関連するタスクの処理
        Task.query.filter_by(user_id=user.id).update({"user_id": None})
        Task.query.filter_by(created_by=user.id).update({"created_by": None})

        # タイムログの削除（NOT NULL制約があるため、関連レコードを削除）
        db.session.execute(
            text("DELETE FROM time_log WHERE user_id = :user_id"), {"user_id": user.id}
        )

        # アクティビティの削除
        Activity.query.filter_by(user_id=user.id).delete()

        # ユーザーの削除
        db.session.delete(user)
        db.session.commit()

        flash("ユーザーが削除されました！", "success")
        return redirect(url_for("user.user_list"))
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Error deleting user {user_id}: {str(e)}")
        flash("データベースエラーが発生しました。", "danger")
        return redirect(url_for("user.user_list"))


@user.route("/user/<int:user_id>/tasks")
@login_required
def user_tasks(user_id: int) -> str:
    user = User.query.get_or_404(user_id)
    tasks = Task.query.filter_by(user_id=user.id).all()
    return render_template("user/tasks.html", tasks=tasks, user=user)


@user.route("/user/new", methods=["GET", "POST"])
@login_required
def new_user() -> Union[str, Response]:
    form = UserForm()
    if form.validate_on_submit():
        hashed_password = generate_password_hash(form.password.data)
        user = User(
            name=form.username.data,
            email=form.email.data,
            password=hashed_password,
            is_admin=form.is_admin.data,
        )
        db.session.add(user)
        db.session.commit()
        flash("ユーザーが作成されました！", "success")
        return redirect(url_for("user.user_list"))
    return render_template(
        "user/edit.html", title="ユーザーを追加", form=form, button_text="追加"
    )


@user.route("/user/<int:user_id>/update", methods=["GET", "POST"])
@login_required
def update_user(user_id: int) -> Union[str, Response]:
    user = User.query.get_or_404(user_id)
    form = UserForm()
    if form.validate_on_submit():
        user.name = form.name.data
        user.email = form.email.data
        if form.password.data:
            user.password = generate_password_hash(form.password.data)
        user.is_admin = form.is_admin.data
        db.session.commit()
        flash("ユーザーが更新されました！", "success")
        return redirect(url_for("user.user_list"))
    elif request.method == "GET":
        form.name.data = user.name
        form.email.data = user.email
        form.is_admin.data = user.is_admin
    return render_template(
        "user/edit.html", title="ユーザーを編集", form=form, button_text="更新"
    )


@user.route("/users")
@login_required
def list() -> str:
    users = User.query.all()
    return render_template("user/list.html", users=users)


@user.route("/user/<int:user_id>")
@login_required
def user_detail(user_id: int) -> str:
    user = User.query.get_or_404(user_id)
    return render_template("user/detail.html", user=user)


@user.route("/user/<int:user_id>/delete", methods=["POST"])
@login_required
def delete_user(user_id: int) -> Response:
    user = User.query.get_or_404(user_id)
    db.session.delete(user)
    db.session.commit()
    flash("ユーザーが削除されました！", "success")
    return redirect(url_for("user.list"))


@user.route("/create", methods=["GET", "POST"])
@login_required
@admin_required
def create_user() -> Union[str, Response]:
    form = RegistrationForm()
    if form.validate_on_submit():
        try:
            if form.password.data:
                validate_password_strength(form.password.data)
                hashed_password = generate_password_hash(
                    form.password.data, method="pbkdf2:sha256:100000"
                )
            else:
                hashed_password = None
            name = sanitize_input(form.name.data.strip())
            email = sanitize_input(form.email.data.lower().strip())
            user = User(
                name=name,
                email=email,
                password=hashed_password,
                is_admin=form.is_admin.data,
                is_active=True,
            )
            db.session.add(user)
            db.session.commit()
            flash("ユーザーを作成しました。", "success")
            return redirect(url_for("user.user_list"))
        except ValidationError as e:
            flash(str(e), "danger")
        except IntegrityError:
            db.session.rollback()
            flash("このメールアドレスは既に登録されています。", "danger")
        except Exception as e:
            db.session.rollback()
            current_app.logger.error(f"User creation error: {str(e)}")
            flash("ユーザーの作成中にエラーが発生しました。", "danger")
    return render_template("user/create.html", form=form)
