from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required, login_user, logout_user
from werkzeug.security import check_password_hash, generate_password_hash

from app import db
from app.users.form import LoginForm, RegistrationForm
from app.users.model import User

users = Blueprint("users", __name__)


@users.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("main.home"))
    form = RegistrationForm()
    if form.validate_on_submit():
        hashed_password = generate_password_hash(form.password.data)
        user = User(
            username=form.username.data, email=form.email.data, password=hashed_password
        )
        db.session.add(user)
        db.session.commit()
        flash("アカウントが作成されました！ログインしてください。", "success")
        return redirect(url_for("users.login"))
    return render_template("register.html", title="Register", form=form)


@users.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("main.home"))
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user and check_password_hash(user.password, form.password.data):
            login_user(user, remember=form.remember.data)
            next_page = request.args.get("next")
            return redirect(next_page) if next_page else redirect(url_for("main.home"))
        else:
            flash(
                "ログインに失敗しました。メールアドレスとパスワードを確認してください。",
                "danger",
            )
    return render_template("login.html", title="Login", form=form)


@users.route("/logout")
def logout():
    logout_user()
    return redirect(url_for("main.home"))


@users.route("/account")
@login_required
def account():
    return render_template("account.html", title="Account")


@users.route("/admin/users")
@login_required
def user_list():
    if not current_user.is_admin:
        abort(403)
    users = User.query.all()
    form = RegistrationForm()
    return render_template(
        "user_list.html", title="ユーザー一覧", users=users, form=form
    )


@users.route("/admin/users/add", methods=["GET", "POST"])
@login_required
def add_user():
    if not current_user.is_admin:
        abort(403)
    form = RegistrationForm()
    if form.validate_on_submit():
        hashed_password = generate_password_hash(form.password.data)
        user = User(
            username=form.username.data, email=form.email.data, password=hashed_password
        )
        db.session.add(user)
        db.session.commit()
        flash("ユーザーが追加されました！", "success")
        return redirect(url_for("users.user_list"))
    return render_template(
        "edit_user.html", title="ユーザーを追加", form=form, button_text="追加"
    )


@users.route("/admin/users/edit/<int:user_id>", methods=["GET", "POST"])
@login_required
def edit_user(user_id):
    if not current_user.is_admin:
        abort(403)
    user = User.query.get_or_404(user_id)
    form = RegistrationForm()
    if form.validate_on_submit():
        user.username = form.username.data
        user.email = form.email.data
        if form.password.data:
            user.password = generate_password_hash(form.password.data)
        db.session.commit()
        flash("ユーザー情報が更新されました！", "success")
        return redirect(url_for("users.user_list"))
    elif request.method == "GET":
        form.username.data = user.username
        form.email.data = user.email
    return render_template(
        "edit_user.html", title="ユーザーを編集", form=form, button_text="更新"
    )


@users.route("/admin/users/delete/<int:user_id>", methods=["POST"])
@login_required
def delete_user(user_id):
    if not current_user.is_admin:
        abort(403)
    user = User.query.get_or_404(user_id)
    db.session.delete(user)
    db.session.commit()
    flash("ユーザーが削除されました！", "success")
    return redirect(url_for("users.user_list"))
