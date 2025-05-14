from functools import wraps
from typing import Any, Callable, cast

from flask import (
    Blueprint,
    abort,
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
from app.core.exceptions import ValidationError
from app.core.security import (
    sanitize_input,
    validate_password_strength,
)
from app.core.types import ResponseType
from app.task.model import Task
from app.timelog.model import TimeLog
from app.user.form import LoginForm, PasswordChangeForm, RegistrationForm
from app.user.model import User

user_bp = Blueprint("user", __name__)  # Renamed to user_bp


def admin_required(f: Callable) -> Callable:
    @wraps(f)
    def decorated_function(*args: Any, **kwargs: Any) -> Any:
        if not current_user.is_authenticated or not current_user.is_admin:
            current_app.logger.warning(
                f"Unauthorized admin access attempt by user "
                f"{current_user.id if current_user.is_authenticated else 'anonymous'}"
            )
            abort(403)
        return f(*args, **kwargs)

    return decorated_function


@user_bp.route("/register", methods=["GET", "POST"])
def register() -> ResponseType:
    if current_user.is_authenticated:
        return cast(ResponseType, redirect(url_for("main.home")))

    form = RegistrationForm()
    if form.validate_on_submit():
        try:
            password_data = form.password.data
            if not password_data:
                flash("パスワードは必須です。", "danger")
                return render_template(
                    "user/register.html", title="Register", form=form
                )  # Line length fixed
            validate_password_strength(password_data)
            hashed_password = generate_password_hash(
                password_data, method="pbkdf2:sha256:100000"
            )

            name_data = form.name.data
            email_data = form.email.data
            name = sanitize_input(name_data.strip() if name_data else "")
            email = sanitize_input(email_data.lower().strip() if email_data else "")

            user_data = {
                "name": name,
                "email": email,
                "password": hashed_password,
                "role_id": 0,  # 一般ユーザー
            }
            new_user = User(**user_data)
            db.session.add(new_user)
            db.session.commit()

            flash("アカウントが作成されました", "success")
            return cast(ResponseType, redirect(url_for("user.login")))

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


@user_bp.route("/login", methods=["GET", "POST"])
def login() -> ResponseType:
    if current_user.is_authenticated:
        return cast(ResponseType, redirect(url_for("main.home")))

    form = LoginForm()
    if form.validate_on_submit():
        try:
            email_data = form.email.data
            password_data = form.password.data
            if not email_data or not password_data:
                flash("メールアドレスとパスワードを入力してください。", "danger")
                return render_template("user/login.html", title="Login", form=form)

            email = sanitize_input(email_data.lower().strip())
            user_to_login = User.query.filter_by(email=email).first()

            if (
                not user_to_login
                or not user_to_login.password
                or not check_password_hash(user_to_login.password, password_data)
            ):
                flash(
                    "ログインに失敗しました。メールアドレスまたはパスワードが正しくありません。",
                    "danger",
                )  # Line length fixed
                current_app.logger.warning(f"Failed login attempt for email: {email}")
                return render_template("user/login.html", title="Login", form=form)

            if not user_to_login.is_active:
                flash("このアカウントは無効化されています。", "danger")
                return render_template("user/login.html", title="Login", form=form)

            login_user(user_to_login, remember=form.remember.data)
            db.session.commit()
            flash("ログインしました。", "success")

            next_page = request.args.get("next")
            if next_page and next_page.startswith("/"):
                return cast(ResponseType, redirect(next_page))
            return cast(ResponseType, redirect(url_for("main.home")))

        except Exception as e:
            from traceback import format_exc

            error_details = format_exc()
            current_app.logger.error(f"Login error: {str(e)}\n{error_details}")
            flash("ログイン処理中にエラーが発生しました。", "danger")

    return render_template("user/login.html", title="Login", form=form)


@user_bp.route("/logout", methods=["POST"])
@login_required
def logout() -> ResponseType:
    logout_user()
    flash("ログアウトしました。", "success")
    return cast(ResponseType, redirect(url_for("main.home")))


@user_bp.route("/account")
@login_required
def account() -> str:
    return render_template("user/account.html", title="Account", user=current_user)


@user_bp.route("/account/password", methods=["GET", "POST"])
@login_required
def change_password() -> ResponseType:
    form = PasswordChangeForm()
    if form.validate_on_submit():
        try:
            current_password_data = form.current_password.data
            new_password_data = form.new_password.data
            if (
                not current_user.password
                or not current_password_data
                or not new_password_data
            ):
                flash(
                    "現在のパスワードと新しいパスワードを入力してください。", "danger"
                )
                return render_template("user/password_change.html", form=form)

            if not check_password_hash(current_user.password, current_password_data):
                flash("現在のパスワードが正しくありません。", "danger")
                return render_template("user/password_change.html", form=form)

            validate_password_strength(new_password_data)
            current_user.password = generate_password_hash(
                new_password_data, method="pbkdf2:sha256:100000"
            )
            db.session.commit()

            flash("パスワードが変更されました。", "success")
            return cast(ResponseType, redirect(url_for("user.account")))

        except ValidationError as e:
            flash(str(e), "danger")
        except Exception as e:
            db.session.rollback()
            current_app.logger.error(f"Password change error: {str(e)}")
            flash("パスワード変更中にエラーが発生しました。", "danger")

    return render_template("user/password_change.html", form=form)


@user_bp.route("/admin/user")
@login_required
@admin_required
def user_list() -> str:
    users = User.query.all()
    return render_template("user/list.html", title="ユーザー一覧", users=users)


@user_bp.route("/admin/user/add", methods=["GET", "POST"])
@login_required
@admin_required
def add_user() -> ResponseType:
    form = RegistrationForm()
    if form.validate_on_submit():
        try:
            password_data = form.password.data
            if not password_data:
                flash("パスワードは必須です。", "danger")
                return render_template("user/new.html", title="ユーザー追加", form=form)
            validate_password_strength(password_data)
            hashed_password = generate_password_hash(
                password_data, method="pbkdf2:sha256:100000"
            )

            name_data = form.name.data
            email_data = form.email.data
            name = sanitize_input(name_data.strip() if name_data else "")
            email = sanitize_input(email_data.lower().strip() if email_data else "")

            user_data = {
                "name": name,
                "email": email,
                "password": hashed_password,
                "role_id": 1 if form.is_admin.data else 0,  # 管理者または一般ユーザー
            }
            new_user = User(**user_data)
            db.session.add(new_user)
            db.session.commit()

            flash(f"ユーザー {name} が作成されました。", "success")
            return cast(ResponseType, redirect(url_for("user.user_list")))

        except ValidationError as e:
            flash(str(e), "danger")
        except IntegrityError:
            db.session.rollback()
            flash("このメールアドレスは既に登録されています。", "danger")
        except Exception as e:
            db.session.rollback()
            current_app.logger.error(f"User creation error: {str(e)}")
            flash("ユーザーの作成中にエラーが発生しました。", "danger")

    return render_template("user/new.html", title="ユーザー追加", form=form)


@user_bp.route("/admin/user/edit/<int:user_id>", methods=["GET", "POST"])
@login_required
@admin_required
def admin_edit_user(user_id: int) -> ResponseType:
    user_to_edit = User.query.get_or_404(user_id)
    form = RegistrationForm(obj=user_to_edit)

    if form.validate_on_submit():
        try:
            name_data = form.name.data
            email_data = form.email.data
            user_to_edit.name = sanitize_input(name_data.strip() if name_data else "")
            user_to_edit.email = sanitize_input(
                email_data.lower().strip() if email_data else ""
            )

            password_data = form.password.data
            if password_data:
                validate_password_strength(password_data)
                user_to_edit.password = generate_password_hash(
                    password_data, method="pbkdf2:sha256:100000"
                )

            user_to_edit.role_id = (
                1 if form.is_admin.data else 0
            )  # 管理者または一般ユーザー
            db.session.commit()

            flash("ユーザー情報が更新されました！", "success")
            return cast(ResponseType, redirect(url_for("user.user_list")))
        except ValidationError as e:
            flash(str(e), "danger")
        except IntegrityError:
            db.session.rollback()
            flash("このメールアドレスは既に使用されています。", "danger")
        except Exception as e:
            db.session.rollback()
            current_app.logger.error(f"User update error: {str(e)}")
            flash("ユーザー情報の更新中にエラーが発生しました。", "danger")
    elif request.method == "GET":
        form.name.data = user_to_edit.name
        form.email.data = user_to_edit.email
        form.is_admin.data = (
            user_to_edit.is_admin
        )  # is_admin プロパティは role_id に基づいて動作

    return render_template(
        "user/edit.html", title="ユーザーを編集", form=form, user=user_to_edit
    )


@user_bp.route("/admin/user/delete/<int:user_id>", methods=["POST"])
@login_required
@admin_required
def admin_delete_user(user_id: int) -> ResponseType:
    try:
        user_to_delete = User.query.get_or_404(user_id)
        db.session.delete(user_to_delete)
        db.session.commit()
        flash("ユーザーが削除されました！", "success")
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Error deleting user {user_id}: {str(e)}")
        flash("ユーザー削除中にエラーが発生しました。", "danger")
    return cast(ResponseType, redirect(url_for("user.user_list")))


@user_bp.route("/profile/charts")
@login_required
def profile_charts() -> ResponseType:
    """ユーザーの作業時間分析チャートを表示"""
    user = current_user

    from datetime import datetime, timedelta

    end_date = datetime.utcnow()
    start_date = end_date - timedelta(days=30)

    total_hours = (
        db.session.query(db.func.sum(TimeLog.hours))
        .filter(TimeLog.user_id == user.id)
        .scalar()
        or 0
    )

    total_tasks = Task.query.filter_by(user_id=user.id).count()

    completed_tasks = Task.query.filter_by(
        user_id=user.id, status_id=3  # 完了ステータス
    ).count()

    avg_hours_per_task = total_hours / total_tasks if total_tasks > 0 else 0

    recent_logs = (
        TimeLog.query.filter_by(user_id=user.id)
        .order_by(TimeLog.started_at.desc())
        .limit(10)
        .all()
    )

    return render_template(
        "user/profile_charts.html",
        user=user,
        total_hours=total_hours,
        total_tasks=total_tasks,
        completed_tasks=completed_tasks,
        avg_hours_per_task=avg_hours_per_task,
        recent_logs=recent_logs,
    )
