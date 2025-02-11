import bcrypt  # bcryptをインポート
from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required, login_user, logout_user
from werkzeug.security import check_password_hash, generate_password_hash

from app import db
from app.task.model import Task
from app.user.form import LoginForm, RegistrationForm, UserForm
from app.user.model import User

user = Blueprint("user", __name__)


@user.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("main.home"))
    form = RegistrationForm()
    if form.validate_on_submit():
        if form.password.data:
            hashed_password = (
                generate_password_hash(form.password.data)
                if form.password.data
                else None
            )
        else:
            hashed_password = None
        user = User(
            name=form.name.data,
            email=form.email.data,
            password=hashed_password,
            is_admin=form.is_admin.data,
        )
        db.session.add(user)
        db.session.commit()
        flash("アカウントが作成されました！ログインしてください。", "success")
        return redirect(url_for("user.login"))
    return render_template("user/register.html", title="Register", form=form)


@user.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("main.home"))
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if (
            user
            and form.password.data
            and check_password_hash(user.password, form.password.data)
        ):
            login_user(user, remember=form.remember.data)
            next_page = request.args.get("next")
            if next_page:
                return redirect(next_page)
            else:
                return redirect(url_for("main.home"))
        else:
            flash(
                "ログインに失敗しました。メールアドレスとパスワードを確認してください。",
                "danger",
            )
    return render_template("user/login.html", title="Login", form=form)


@user.route("/logout")
def logout():
    logout_user()
    return redirect(url_for("main.home"))


@user.route("/account")
@login_required
def account():
    return render_template("user/account.html", title="Account")


@user.route("/admin/user")
@login_required
def user_list():
    if not current_user.is_admin:
        abort(403)
    users = User.query.all()
    form = RegistrationForm()
    return render_template(
        "user/list.html", title="ユーザー一覧", users=users, form=form
    )


@user.route("/admin/user/add", methods=["GET", "POST"])
@login_required
def add_user():
    if not current_user.is_admin:
        abort(403)
    form = RegistrationForm()
    if form.validate_on_submit():
        hashed_password = (
            generate_password_hash(form.password.data) if form.password.data else None
        )
        user = User(
            name=form.name.data,
            email=form.email.data,
            password=hashed_password,
            is_admin=form.is_admin.data,
        )
        db.session.add(user)
        db.session.commit()
        flash("ユーザーが追加されました！", "success")
        return redirect(url_for("user.user_list"))
    return render_template(
        "user/edit.html", title="ユーザーを追加", form=form, button_text="追加"
    )


@user.route("/admin/user/edit/<int:user_id>", methods=["GET", "POST"])
@login_required
def edit_user(user_id):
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
def delete_user(user_id):
    if not current_user.is_admin:
        abort(403)
    user = User.query.get_or_404(user_id)
    db.session.delete(user)
    db.session.commit()
    flash("ユーザーが削除されました！", "success")
    return redirect(url_for("user.user_list"))


@user.route("/user/<int:user_id>/tasks")
@login_required
def user_tasks(user_id):
    user = User.query.get_or_404(user_id)
    tasks = Task.query.filter_by(user_id=user.id).all()
    return render_template("user/tasks.html", tasks=tasks, user=user)


@user.route("/user/new", methods=["GET", "POST"])
@login_required
def new_user():
    form = UserForm()
    if form.validate_on_submit():
        hashed_password = bcrypt.generate_password_hash(form.password.data).decode(
            "utf-8"
        )
        user = User(
            name=form.username.data,  # 修正: username -> name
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
def update_user(user_id):
    user = User.query.get_or_404(user_id)
    form = UserForm()
    if form.validate_on_submit():
        user.name = form.username.data  # 修正: username -> name
        user.email = form.email.data
        if form.password.data:
            user.password = bcrypt.generate_password_hash(form.password.data).decode(
                "utf-8"
            )
        user.is_admin = form.is_admin.data
        db.session.commit()
        flash("ユーザーが更新されました！", "success")
        return redirect(url_for("user.user_list"))
    elif request.method == "GET":
        form.username.data = user.name  # 修正: username -> name
        form.email.data = user.email
        form.is_admin.data = user.is_admin
    return render_template(
        "user/edit.html", title="ユーザーを編集", form=form, button_text="更新"
    )
