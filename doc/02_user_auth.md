---
marp: true
theme: default
class:
  - lead
  - invert

style: |
  .auth-hero {
    background: linear-gradient(135deg, #3b82f6 0%, #8b5cf6 100%);
    color: white;
    padding: 30px;
    border-radius: 15px;
    margin: 20px 0;
    text-align: center;
    box-shadow: 0 8px 32px rgba(59, 130, 246, 0.3);
  }
  .feature-card {
    background: linear-gradient(135deg, #1e293b 0%, #334155 100%);
    border: 2px solid #3b82f6;
    border-radius: 12px;
    padding: 20px;
    margin: 15px 0;
    box-shadow: 0 4px 16px rgba(0, 0, 0, 0.2);
  }
  .code-block {
    background: #0f172a;
    border: 1px solid #334155;
    border-radius: 8px;
    padding: 20px;
    margin: 15px 0;
    font-family: 'JetBrains Mono', monospace;
  }
  .warning {
    background: linear-gradient(135deg, #f59e0b 0%, #d97706 100%);
    color: white;
    padding: 15px;
    border-radius: 8px;
    margin: 15px 0;
  }
  .success {
    background: linear-gradient(135deg, #10b981 0%, #059669 100%);
    color: white;
    padding: 15px;
    border-radius: 8px;
    margin: 15px 0;
  }
---

# Day 2: 👤 ユーザー登録・ログイン

<div class="auth-hero">
  <h2>🔐 認証システムの構築</h2>
  <p>セキュアなユーザー管理機能を実装しよう</p>
</div>

---

## 今日のゴール 🎯

ユーザー登録とログイン機能を完成させ、認証が必要なタスク管理アプリの基盤を作る

---

## なぜこれを学ぶのか？

タスク管理アプリでは「誰のタスクか」を区別する必要があります。ユーザー認証機能により、個人専用のタスク管理が可能になり、チームでの利用時も情報の混在を防げます。

**例え話**: 図書館の利用証のようなもの。利用証があることで「この本を借りたのは誰か」が分かり、個人の履歴も管理できます。

---

## 実装内容

### 1. ユーザーモデルの作成

```python
# app/models/user.py
from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy import Integer, String, DateTime, Boolean
from sqlalchemy.orm import mapped_column

from app import db

class User(UserMixin, db.Model):
    """ユーザーモデル"""
    __tablename__ = 'users'

    id = mapped_column(Integer, primary_key=True)
    username = mapped_column(String(80), unique=True, nullable=False)
    email = mapped_column(String(120), unique=True, nullable=False)
    password_hash = mapped_column(String(255), nullable=False)
    name = mapped_column(String(100), nullable=False)
    is_active = mapped_column(Boolean, default=True, nullable=False)
    created_at = mapped_column(DateTime, default=datetime.utcnow)
    updated_at = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def set_password(self, password):
        """パスワードをハッシュ化して保存"""
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        """入力されたパスワードが正しいかチェック"""
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f'<User {self.username}>'

    @property
    def created_at_formatted(self):
        """作成日時を日本語形式で返す"""
        return self.created_at.strftime('%Y年%m月%d日')
```

### 2. ユーザー認証フォームの作成

```python
# app/forms/user.py
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, EmailField
from wtforms.validators import DataRequired, Length, Email, EqualTo, ValidationError
from app.models.user import User

class RegistrationForm(FlaskForm):
    """ユーザー登録フォーム"""
    username = StringField('ユーザー名', validators=[
        DataRequired(message='ユーザー名は必須です'),
        Length(min=3, max=20, message='ユーザー名は3文字以上20文字以下で入力してください')
    ])

    name = StringField('表示名', validators=[
        DataRequired(message='表示名は必須です'),
        Length(min=1, max=50, message='表示名は50文字以下で入力してください')
    ])

    email = EmailField('メールアドレス', validators=[
        DataRequired(message='メールアドレスは必須です'),
        Email(message='正しいメールアドレス形式で入力してください')
    ])

    password = PasswordField('パスワード', validators=[
        DataRequired(message='パスワードは必須です'),
        Length(min=6, message='パスワードは6文字以上で入力してください')
    ])

    password2 = PasswordField('パスワード（確認）', validators=[
        DataRequired(message='パスワード確認は必須です'),
        EqualTo('password', message='パスワードが一致しません')
    ])

    submit = SubmitField('登録')

    def validate_username(self, username):
        """ユーザー名の重複チェック"""
        user = User.query.filter_by(username=username.data).first()
        if user:
            raise ValidationError('このユーザー名は既に使用されています')

    def validate_email(self, email):
        """メールアドレスの重複チェック"""
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError('このメールアドレスは既に登録されています')

class LoginForm(FlaskForm):
    """ログインフォーム"""
    username = StringField('ユーザー名', validators=[
        DataRequired(message='ユーザー名は必須です')
    ])

    password = PasswordField('パスワード', validators=[
        DataRequired(message='パスワードは必須です')
    ])

    submit = SubmitField('ログイン')
```

### 3. 認証ルートの作成

```python
# app/routes/user.py
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from app import db
from app.models.user import User
from app.forms.user import RegistrationForm, LoginForm

user_bp = Blueprint('user', __name__)

@user_bp.route('/register', methods=['GET', 'POST'])
def register():
    """ユーザー登録"""
    if current_user.is_authenticated:
        return redirect(url_for('main.home'))

    form = RegistrationForm()
    if form.validate_on_submit():
        user = User(
            username=form.username.data,
            name=form.name.data,
            email=form.email.data
        )
        user.set_password(form.password.data)

        db.session.add(user)
        db.session.commit()

        flash(f'{user.name}さん、登録が完了しました！ログインしてください。', 'success')
        return redirect(url_for('user.login'))

    return render_template('user/register.html', title='ユーザー登録', form=form)

@user_bp.route('/login', methods=['GET', 'POST'])
def login():
    """ログイン"""
    if current_user.is_authenticated:
        return redirect(url_for('main.home'))

    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()

        if user and user.check_password(form.password.data):
            login_user(user)
            next_page = request.args.get('next')
            flash(f'{user.name}さん、お帰りなさい！', 'success')
            return redirect(next_page) if next_page else redirect(url_for('main.home'))

        flash('ユーザー名またはパスワードが正しくありません', 'danger')

    return render_template('user/login.html', title='ログイン', form=form)

@user_bp.route('/logout')
@login_required
def logout():
    """ログアウト"""
    flash('ログアウトしました', 'info')
    logout_user()
    return redirect(url_for('main.home'))

@user_bp.route('/profile')
@login_required
def profile():
    """プロフィール表示"""
    return render_template('user/profile.html', title='プロフィール')
```

### 4. ユーザーローダーの設定

```python
# app/__init__.py を更新
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager

db = SQLAlchemy()
login_manager = LoginManager()

def create_app():
    app = Flask(__name__)
    app.config['SECRET_KEY'] = 'dev-secret-key-change-later'
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///site.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'user.login'
    login_manager.login_message = 'このページにアクセスするにはログインが必要です'
    login_manager.login_message_category = 'warning'

    @login_manager.user_loader
    def load_user(user_id):
        from app.models.user import User
        return User.query.get(int(user_id))

    # ブループリントの登録
    from app.routes.main import main_bp
    from app.routes.user import user_bp
    app.register_blueprint(main_bp)
    app.register_blueprint(user_bp)

    return app
```

### 5. ユーザー登録テンプレート

```html
<!-- app/templates/user/register.html -->
{% extends "base.html" %} {% block content %}
<div class="row justify-content-center">
  <div class="col-md-6">
    <div class="card">
      <div class="card-header">
        <h4 class="mb-0">👤 ユーザー登録</h4>
      </div>
      <div class="card-body">
        <form method="POST">
          {{ form.hidden_tag() }}

          <div class="mb-3">
            {{ form.username.label(class="form-label") }} {{
            form.username(class="form-control") }} {% if form.username.errors %}
            <div class="text-danger">
              {% for error in form.username.errors %}
              <small>{{ error }}</small>
              {% endfor %}
            </div>
            {% endif %}
          </div>

          <div class="mb-3">
            {{ form.name.label(class="form-label") }} {{
            form.name(class="form-control") }} {% if form.name.errors %}
            <div class="text-danger">
              {% for error in form.name.errors %}
              <small>{{ error }}</small>
              {% endfor %}
            </div>
            {% endif %}
          </div>

          <div class="mb-3">
            {{ form.email.label(class="form-label") }} {{
            form.email(class="form-control") }} {% if form.email.errors %}
            <div class="text-danger">
              {% for error in form.email.errors %}
              <small>{{ error }}</small>
              {% endfor %}
            </div>
            {% endif %}
          </div>

          <div class="mb-3">
            {{ form.password.label(class="form-label") }} {{
            form.password(class="form-control") }} {% if form.password.errors %}
            <div class="text-danger">
              {% for error in form.password.errors %}
              <small>{{ error }}</small>
              {% endfor %}
            </div>
            {% endif %}
          </div>

          <div class="mb-3">
            {{ form.password2.label(class="form-label") }} {{
            form.password2(class="form-control") }} {% if form.password2.errors
            %}
            <div class="text-danger">
              {% for error in form.password2.errors %}
              <small>{{ error }}</small>
              {% endfor %}
            </div>
            {% endif %}
          </div>

          <div class="d-grid">{{ form.submit(class="btn btn-primary") }}</div>
        </form>
      </div>
      <div class="card-footer text-center">
        <small class="text-muted">
          既にアカウントをお持ちですか？
          <a href="{{ url_for('user.login') }}">ログイン</a>
        </small>
      </div>
    </div>
  </div>
</div>
{% endblock %}
```

### 6. ログインテンプレート

```html
<!-- app/templates/user/login.html -->
{% extends "base.html" %} {% block content %}
<div class="row justify-content-center">
  <div class="col-md-6">
    <div class="card">
      <div class="card-header">
        <h4 class="mb-0">🔐 ログイン</h4>
      </div>
      <div class="card-body">
        <form method="POST">
          {{ form.hidden_tag() }}

          <div class="mb-3">
            {{ form.username.label(class="form-label") }} {{
            form.username(class="form-control") }} {% if form.username.errors %}
            <div class="text-danger">
              {% for error in form.username.errors %}
              <small>{{ error }}</small>
              {% endfor %}
            </div>
            {% endif %}
          </div>

          <div class="mb-3">
            {{ form.password.label(class="form-label") }} {{
            form.password(class="form-control") }} {% if form.password.errors %}
            <div class="text-danger">
              {% for error in form.password.errors %}
              <small>{{ error }}</small>
              {% endfor %}
            </div>
            {% endif %}
          </div>

          <div class="d-grid">{{ form.submit(class="btn btn-primary") }}</div>
        </form>
      </div>
      <div class="card-footer text-center">
        <small class="text-muted">
          アカウントをお持ちでない方は
          <a href="{{ url_for('user.register') }}">ユーザー登録</a>
        </small>
      </div>
    </div>
  </div>
</div>
{% endblock %}
```

### 7. ベーステンプレートの更新

```html
<!-- app/templates/base.html を更新 -->
<!DOCTYPE html>
<html lang="ja">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>{% if title %}{{ title }}{% else %}TaskMaster Pro{% endif %}</title>
    <link
      href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css"
      rel="stylesheet"
    />
    <link
      rel="stylesheet"
      href="{{ url_for('static', filename='css/style.css') }}"
    />
  </head>
  <body>
    <nav class="navbar navbar-expand-lg navbar-dark bg-primary">
      <div class="container">
        <a class="navbar-brand" href="{{ url_for('main.home') }}">
          🚀 TaskMaster Pro
        </a>
        <button
          class="navbar-toggler"
          type="button"
          data-bs-toggle="collapse"
          data-bs-target="#navbarNav"
        >
          <span class="navbar-toggler-icon"></span>
        </button>
        <div class="collapse navbar-collapse" id="navbarNav">
          <ul class="navbar-nav ms-auto">
            <li class="nav-item">
              <a class="nav-link" href="{{ url_for('main.home') }}">ホーム</a>
            </li>
            {% if current_user.is_authenticated %}
            <li class="nav-item">
              <a class="nav-link" href="{{ url_for('user.profile') }}"
                >{{ current_user.name }}さん</a
              >
            </li>
            <li class="nav-item">
              <a class="nav-link" href="{{ url_for('user.logout') }}"
                >ログアウト</a
              >
            </li>
            {% else %}
            <li class="nav-item">
              <a class="nav-link" href="{{ url_for('user.login') }}"
                >ログイン</a
              >
            </li>
            <li class="nav-item">
              <a class="nav-link" href="{{ url_for('user.register') }}">登録</a>
            </li>
            {% endif %}
          </ul>
        </div>
      </div>
    </nav>

    <main class="container mt-4">
      <!-- フラッシュメッセージの表示 -->
      {% with messages = get_flashed_messages(with_categories=true) %} {% if
      messages %} {% for category, message in messages %}
      <div
        class="alert alert-{{ 'danger' if category == 'error' else category }} alert-dismissible fade show"
        role="alert"
      >
        {{ message }}
        <button
          type="button"
          class="btn-close"
          data-bs-dismiss="alert"
        ></button>
      </div>
      {% endfor %} {% endif %} {% endwith %} {% block content %}{% endblock %}
    </main>

    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
  </body>
</html>
```

### 8. データベース初期化スクリプト

```python
# init_db.py
from app import create_app, db

app = create_app()

with app.app_context():
    # テーブル作成
    db.create_all()
    print("データベースを初期化しました")
```

---

## ポイント解説

### 1. パスワードハッシュ化

**パスワードハッシュ化**は、パスワードを暗号化して保存する重要な技術です。元のパスワードに戻すことはできないため、安全です。

### 2. Flask-Login

**Flask-Login**は、ユーザーのログイン状態を管理するライブラリです。「今ログインしているのは誰か」を簡単に判断できます。

### 3. フォームバリデーション

**バリデーション**は、入力データが正しい形式かチェックする機能です。不正なデータの登録を防ぎます。

---

## 今日の成果

以下の手順で動作確認をしてください：

1. データベースを初期化

   ```bash
   python init_db.py
   ```

2. アプリケーションを起動

   ```bash
   python run.py
   ```

3. ブラウザで以下を確認：

   - ユーザー登録: `http://localhost:5000/register`
   - ログイン: `http://localhost:5000/login`
   - ナビゲーションメニューの変化

4. テストユーザーを作成してログイン・ログアウトを確認

---

## まとめ

- ユーザーモデルとパスワードハッシュ化
- ユーザー登録・ログイン・ログアウト機能
- フォームバリデーションとエラー表示
- ログイン状態に応じたナビゲーション表示
- 明日からのタスク管理機能の準備完了

**お疲れさまでした！**
明日は いよいよタスク作成機能を実装します。ユーザー認証ができたので、個人専用のタスク管理が可能になります！
