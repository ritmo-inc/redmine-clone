# Day 3: 👤 「僕/私の作品です」- ユーザー登録機能

---

## 今日のゴール

名前とメールアドレスで会員登録ができる機能を完成させ、「自分専用アカウント」の概念を理解する

---

## なぜこれを学ぶのか？

Web アプリケーションで最も重要な機能の一つが「ユーザー管理」です。これがあることで、「誰のデータか」を区別でき、個人専用のアプリケーションとして機能します。

---

## 実装内容

### 1. ユーザーモデルの確認

既存のユーザーモデルを確認しましょう：

```python
# app/models/user.py
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

class User(UserMixin, db.Model):
    """ユーザーモデル"""
    __tablename__ = 'user'
    
    id = mapped_column(db.Integer, primary_key=True)
    name = mapped_column(db.String(100), nullable=False)
    email = mapped_column(db.String(120), unique=True, nullable=False)
    password_hash = mapped_column(db.String(255), nullable=False)
    is_active = mapped_column(db.Boolean, default=True)
    is_admin = mapped_column(db.Boolean, default=False)
    created_at = mapped_column(db.DateTime, default=datetime.utcnow)
    
    def set_password(self, password):
        """パスワードをハッシュ化して保存"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """パスワードの確認"""
        return check_password_hash(self.password_hash, password)
    
    @property
    def display_name(self):
        """表示用の名前"""
        return self.name
```

### 2. ユーザー登録フォームの作成

```python
# app/forms/user.py
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField
from wtforms.validators import DataRequired, Email, Length, EqualTo
from wtforms import ValidationError

from app.models.user import User

class RegistrationForm(FlaskForm):
    """ユーザー登録フォーム"""
    name = StringField(
        'お名前',
        validators=[
            DataRequired(message='お名前は必須です'),
            Length(min=2, max=50, message='お名前は2文字以上50文字以内で入力してください')
        ]
    )
    
    email = StringField(
        'メールアドレス',
        validators=[
            DataRequired(message='メールアドレスは必須です'),
            Email(message='正しいメールアドレスを入力してください')
        ]
    )
    
    password = PasswordField(
        'パスワード',
        validators=[
            DataRequired(message='パスワードは必須です'),
            Length(min=6, message='パスワードは6文字以上で入力してください')
        ]
    )
    
    password2 = PasswordField(
        'パスワード（確認）',
        validators=[
            DataRequired(message='パスワード確認は必須です'),
            EqualTo('password', message='パスワードが一致しません')
        ]
    )
    
    submit = SubmitField('アカウント作成')
    
    def validate_email(self, email):
        """メールアドレスの重複チェック"""
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError('このメールアドレスは既に登録されています')
```

### 3. ユーザー認証ルートの実装

```python
# app/routes/auth.py
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user

from app import db
from app.forms.user import RegistrationForm, LoginForm
from app.models.user import User

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    """ユーザー登録"""
    # 既にログインしている場合はホームにリダイレクト
    if current_user.is_authenticated:
        return redirect(url_for('main.home'))
    
    form = RegistrationForm()
    
    if form.validate_on_submit():
        # 新しいユーザーを作成
        user = User()
        user.name = form.name.data
        user.email = form.email.data
        user.set_password(form.password.data)
        
        # データベースに保存
        db.session.add(user)
        db.session.commit()
        
        flash(f'🎉 {user.name}さん、アカウント作成が完了しました！', 'success')
        
        # 自動ログイン
        login_user(user)
        
        return redirect(url_for('main.home'))
    
    return render_template('auth/register.html', form=form)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """ログイン"""
    if current_user.is_authenticated:
        return redirect(url_for('main.home'))
    
    form = LoginForm()
    
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        
        if user and user.check_password(form.password.data):
            login_user(user, remember=form.remember_me.data)
            
            # ログイン後のリダイレクト先
            next_page = request.args.get('next')
            if next_page:
                return redirect(next_page)
            
            flash(f'👋 おかえりなさい、{user.name}さん！', 'success')
            return redirect(url_for('main.home'))
        else:
            flash('❌ メールアドレスまたはパスワードが正しくありません', 'error')
    
    return render_template('auth/login.html', form=form)

@auth_bp.route('/logout')
@login_required
def logout():
    """ログアウト"""
    logout_user()
    flash('👋 ログアウトしました', 'info')
    return redirect(url_for('main.index'))
```

### 4. 登録ページのテンプレート

```html
<!-- app/templates/auth/register.html -->
{% extends "base.html" %}

{% block title %}👤 アカウント作成{% endblock %}

{% block content %}
<div class="container">
    <div class="row justify-content-center">
        <div class="col-md-6">
            <div class="card">
                <div class="card-header">
                    <h3 class="text-center">👤 新規アカウント作成</h3>
                </div>
                <div class="card-body">
                    <form method="POST">
                        {{ form.hidden_tag() }}
                        
                        <div class="mb-3">
                            {{ form.name.label(class="form-label") }}
                            {{ form.name(class="form-control") }}
                            {% if form.name.errors %}
                                <div class="text-danger">
                                    {% for error in form.name.errors %}
                                        <small>{{ error }}</small>
                                    {% endfor %}
                                </div>
                            {% endif %}
                        </div>
                        
                        <div class="mb-3">
                            {{ form.email.label(class="form-label") }}
                            {{ form.email(class="form-control") }}
                            {% if form.email.errors %}
                                <div class="text-danger">
                                    {% for error in form.email.errors %}
                                        <small>{{ error }}</small>
                                    {% endfor %}
                                </div>
                            {% endif %}
                        </div>
                        
                        <div class="mb-3">
                            {{ form.password.label(class="form-label") }}
                            {{ form.password(class="form-control") }}
                            <small class="form-text text-muted">6文字以上で入力してください</small>
                            {% if form.password.errors %}
                                <div class="text-danger">
                                    {% for error in form.password.errors %}
                                        <small>{{ error }}</small>
                                    {% endfor %}
                                </div>
                            {% endif %}
                        </div>
                        
                        <div class="mb-3">
                            {{ form.password2.label(class="form-label") }}
                            {{ form.password2(class="form-control") }}
                            {% if form.password2.errors %}
                                <div class="text-danger">
                                    {% for error in form.password2.errors %}
                                        <small>{{ error }}</small>
                                    {% endfor %}
                                </div>
                            {% endif %}
                        </div>
                        
                        <div class="d-grid">
                            {{ form.submit(class="btn btn-primary btn-lg") }}
                        </div>
                    </form>
                    
                    <hr>
                    <p class="text-center">
                        既にアカウントをお持ちですか？ 
                        <a href="{{ url_for('auth.login') }}">ログイン</a>
                    </p>
                </div>
            </div>
        </div>
    </div>
</div>
{% endblock %}
```

### 5. ナビゲーションの更新

```html
<!-- app/templates/includes/navbar.html -->
<nav class="navbar navbar-expand-lg navbar-dark bg-primary">
    <div class="container">
        <a class="navbar-brand" href="{{ url_for('main.index') }}">
            📋 タスク管理アプリ
        </a>
        
        <div class="navbar-nav ms-auto">
            {% if current_user.is_authenticated %}
                <span class="navbar-text me-3">
                    👋 {{ current_user.display_name }}さん
                </span>
                <a class="nav-link" href="{{ url_for('auth.logout') }}">
                    ログアウト
                </a>
            {% else %}
                <a class="nav-link" href="{{ url_for('auth.login') }}">
                    ログイン
                </a>
                <a class="nav-link" href="{{ url_for('auth.register') }}">
                    新規登録
                </a>
            {% endif %}
        </div>
    </div>
</nav>
```

---

## ポイント解説

### 1. パスワードのハッシュ化

パスワードをそのまま保存するのは危険です。ハッシュ化することで安全に保管できます：

```python
# 危険（生パスワード保存）
user.password = "mypassword"  # ❌

# 安全（ハッシュ化して保存）
user.set_password("mypassword")  # ✅
```

**例え話**: パスワードを「暗号」に変換して金庫に保管するようなもの。元のパスワードは復元できませんが、入力されたパスワードが正しいかどうかは確認できます。

### 2. Flask-Login の威力

`Flask-Login` は「ログイン状態の管理」を自動化してくれます：

```python
from flask_login import login_required, current_user

@app.route('/profile')
@login_required  # ログインが必要
def profile():
    return f"こんにちは、{current_user.name}さん！"
```

**例え話**: 会員制クラブの「会員証チェック」を自動化してくれるシステムです。

### 3. フォームバリデーション

ユーザーの入力内容を自動でチェックしてくれます：

```python
validators=[
    DataRequired(message='必須項目です'),
    Email(message='正しいメールアドレスを入力してください'),
    Length(min=6, message='6文字以上で入力してください')
]
```

**例え話**: 書類の「記入漏れチェック」や「形式チェック」を自動で行ってくれる秘書のようなものです。

---

## 今日の成果

以下の手順で動作確認をしてください：

### 動作確認手順

1. **サーバーを起動**
   ```bash
   task run
   ```

2. **新規登録を試す**
   - `http://localhost:5000/auth/register` にアクセス
   - 名前、メールアドレス、パスワードを入力
   - 「アカウント作成」ボタンをクリック

3. **ログイン状態を確認**
   - 登録後、自動でログインされる
   - ナビゲーションバーに名前が表示される

4. **ログアウト・再ログインを試す**
   - 「ログアウト」をクリック
   - 再度ログインページでログインを試す

### 期待される結果

- ✅ アカウント作成が正常に完了する
- ✅ 登録後、自動でログインされる
- ✅ ナビゲーションバーに名前が表示される
- ✅ ログアウト・再ログインが正常に動作する

---

## セキュリティのポイント

### 1. パスワードの安全性
- 最低6文字以上
- ハッシュ化して保存
- 生パスワードはログに残さない

### 2. メールアドレスの重複チェック
- 同じメールアドレスでの重複登録を防ぐ
- ユニーク制約でデータベースレベルでも保護

### 3. 入力値の検証
- XSS攻撃対策（自動エスケープ）
- SQLインジェクション対策（ORMの使用）

---

## まとめ

- ユーザーモデルとデータベース設計を理解した
- フォームバリデーションの重要性を学んだ
- パスワードのハッシュ化によるセキュリティ対策を実装した
- Flask-Login による認証システムの基本を習得した

**明日予告**: ログイン機能を実装して、「秘密の合言葉」でアプリにアクセスできるようにします！
