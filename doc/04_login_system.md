# Day 4: 🔑 秘密の合言葉 - ログイン機能

---

## 今日のゴール

パスワードでログインできる機能を完成させ、セキュアな認証システムの基本を理解する

---

## なぜこれを学ぶのか？

ログイン機能は Web アプリのセキュリティの要です。正しいユーザーだけがアクセスできるようにする「デジタルな鍵と錠前」の仕組みを作ります。

---

## 実装内容

### 1. ログインフォームの作成

```python
# app/forms/user.py に追加
class LoginForm(FlaskForm):
    """ログインフォーム"""
    email = StringField(
        'メールアドレス',
        validators=[
            DataRequired(message='メールアドレスを入力してください'),
            Email(message='正しいメールアドレスを入力してください')
        ]
    )
    
    password = PasswordField(
        'パスワード',
        validators=[
            DataRequired(message='パスワードを入力してください')
        ]
    )
    
    remember_me = BooleanField('ログイン状態を保持する')
    submit = SubmitField('ログイン')
```

### 2. ログインページのテンプレート

```html
<!-- app/templates/auth/login.html -->
{% extends "base.html" %}

{% block title %}🔑 ログイン{% endblock %}

{% block content %}
<div class="container">
    <div class="row justify-content-center">
        <div class="col-md-6">
            <div class="card">
                <div class="card-header">
                    <h3 class="text-center">🔑 ログイン</h3>
                </div>
                <div class="card-body">
                    <form method="POST">
                        {{ form.hidden_tag() }}
                        
                        <div class="mb-3">
                            {{ form.email.label(class="form-label") }}
                            {{ form.email(class="form-control", placeholder="example@email.com") }}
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
                            {% if form.password.errors %}
                                <div class="text-danger">
                                    {% for error in form.password.errors %}
                                        <small>{{ error }}</small>
                                    {% endfor %}
                                </div>
                            {% endif %}
                        </div>
                        
                        <div class="mb-3 form-check">
                            {{ form.remember_me(class="form-check-input") }}
                            {{ form.remember_me.label(class="form-check-label") }}
                        </div>
                        
                        <div class="d-grid">
                            {{ form.submit(class="btn btn-primary btn-lg") }}
                        </div>
                    </form>
                    
                    <hr>
                    <p class="text-center">
                        アカウントをお持ちでない方は 
                        <a href="{{ url_for('auth.register') }}">新規登録</a>
                    </p>
                </div>
            </div>
        </div>
    </div>
</div>

<style>
.card {
    box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
}

.btn-primary {
    background: linear-gradient(45deg, #007bff, #0056b3);
    border: none;
}

.btn-primary:hover {
    background: linear-gradient(45deg, #0056b3, #004085);
    transform: translateY(-1px);
}
</style>
{% endblock %}
```

### 3. ログイン処理の実装

```python
# app/routes/auth.py の login 関数（既存の確認・理解）
@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """ログイン処理"""
    # 既にログインしている場合はホームへ
    if current_user.is_authenticated:
        return redirect(url_for('main.home'))
    
    form = LoginForm()
    
    if form.validate_on_submit():
        # メールアドレスでユーザーを検索
        user = User.query.filter_by(email=form.email.data).first()
        
        # ユーザーが存在し、パスワードが正しい場合
        if user and user.check_password(form.password.data):
            # ログイン処理
            login_user(user, remember=form.remember_me.data)
            
            # ログイン後のリダイレクト処理
            next_page = request.args.get('next')
            if next_page and is_safe_url(next_page):
                return redirect(next_page)
            
            flash(f'👋 おかえりなさい、{user.name}さん！', 'success')
            return redirect(url_for('main.home'))
        else:
            flash('❌ メールアドレスまたはパスワードが正しくありません', 'error')
    
    return render_template('auth/login.html', form=form)
```

### 4. セキュアなリダイレクト機能

```python
# app/core/security.py
from urllib.parse import urlparse
from flask import request

def is_safe_url(target):
    """安全なURLかどうかをチェック"""
    ref_url = urlparse(request.host_url)
    test_url = urlparse(urljoin(request.host_url, target))
    return test_url.scheme in ('http', 'https') and ref_url.netloc == test_url.netloc
```

### 5. ログイン必須ページの保護

```python
# app/routes/main.py の例
from flask_login import login_required, current_user

@main_bp.route('/dashboard')
@login_required  # この装飾でログインが必須になる
def dashboard():
    """ダッシュボード（ログイン必須）"""
    return render_template('dashboard.html', user=current_user)

@main_bp.route('/profile')
@login_required
def profile():
    """プロフィールページ（ログイン必須）"""
    return render_template('profile.html', user=current_user)
```

### 6. Flask-Login の設定

```python
# app/__init__.py の設定確認
from flask_login import LoginManager

def create_app():
    app = Flask(__name__)
    
    # Flask-Login の設定
    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'  # ログインページのエンドポイント
    login_manager.login_message = 'この機能を使うにはログインが必要です'
    login_manager.login_message_category = 'info'
    
    @login_manager.user_loader
    def load_user(user_id):
        """ユーザーIDからユーザーオブジェクトを取得"""
        return User.query.get(int(user_id))
    
    return app
```

### 7. ユーザー情報の表示機能

```python
# ベーステンプレートでユーザー情報を表示
<!-- app/templates/base.html -->
<nav class="navbar navbar-expand-lg navbar-dark bg-primary">
    <div class="container">
        <a class="navbar-brand" href="{{ url_for('main.index') }}">
            📋 タスク管理アプリ
        </a>
        
        <div class="navbar-nav ms-auto">
            {% if current_user.is_authenticated %}
                <div class="dropdown">
                    <a class="nav-link dropdown-toggle" href="#" role="button" 
                       data-bs-toggle="dropdown">
                        👤 {{ current_user.display_name }}
                    </a>
                    <ul class="dropdown-menu">
                        <li><a class="dropdown-item" href="{{ url_for('main.profile') }}">
                            👤 プロフィール
                        </a></li>
                        <li><a class="dropdown-item" href="{{ url_for('main.dashboard') }}">
                            📊 ダッシュボード
                        </a></li>
                        <li><hr class="dropdown-divider"></li>
                        <li><a class="dropdown-item" href="{{ url_for('auth.logout') }}">
                            🚪 ログアウト
                        </a></li>
                    </ul>
                </div>
            {% else %}
                <a class="nav-link" href="{{ url_for('auth.login') }}">
                    🔑 ログイン
                </a>
                <a class="nav-link" href="{{ url_for('auth.register') }}">
                    👤 新規登録
                </a>
            {% endif %}
        </div>
    </div>
</nav>
```

---

## ポイント解説

### 1. 認証とセッション管理

ログインすると「セッション」という仕組みでログイン状態が保持されます：

```python
login_user(user, remember=form.remember_me.data)
```

**例え話**: 図書館の「貸出カード」のようなもの。一度提示すれば、その日は何度でも本を借りられます。

### 2. パスワード認証の仕組み

```python
if user and user.check_password(form.password.data):
    # 認証成功
```

1. メールアドレスでユーザーを検索
2. パスワードをハッシュ化して比較
3. 一致すればログイン成功

**例え話**: 銀行のATMと同じ。カード（メールアドレス）と暗証番号（パスワード）の両方が正しい時だけアクセス可能。

### 3. セキュアなリダイレクト

ログイン後のリダイレクト先を安全にチェックします：

```python
next_page = request.args.get('next')
if next_page and is_safe_url(next_page):
    return redirect(next_page)
```

**例え話**: タクシーに乗る時、運転手さんが「安全な場所か」を確認してから向かうようなもの。

### 4. @login_required デコレータ

```python
@login_required
def secret_page():
    return "この情報はログインした人だけが見られます"
```

**例え話**: 「会員証を見せてください」と入口で確認する警備員のようなもの。

---

## 今日の成果

以下の手順で動作確認をしてください：

### 動作確認手順

1. **サーバーを起動**
   ```bash
   task run
   ```

2. **ログイン機能をテスト**
   - `http://localhost:5000/auth/login` にアクセス
   - 昨日作成したアカウントでログイン
   - 正しい情報：ログイン成功
   - 間違った情報：エラーメッセージ表示

3. **ログイン状態の確認**
   - ナビゲーションバーに名前とメニューが表示される
   - ログイン後は再度ログインページにアクセスできない

4. **保護されたページのテスト**
   - ログアウト状態で保護されたページにアクセス
   - 自動的にログインページにリダイレクトされる

5. **Remember Me 機能のテスト**
   - 「ログイン状態を保持する」をチェックしてログイン
   - ブラウザを再起動してもログイン状態が保持される

### 期待される結果

- ✅ 正しい情報でログインできる
- ✅ 間違った情報でエラーメッセージが表示される  
- ✅ ログイン後、適切にリダイレクトされる
- ✅ 保護されたページがログイン必須になる
- ✅ Remember Me 機能が正常に動作する

---

## セキュリティベストプラクティス

### 1. パスワード攻撃対策
- 複数回の失敗でアカウントロック（今後実装予定）
- 強力なパスワードの推奨
- ハッシュ化による安全な保存

### 2. セッション管理
- セッションの適切な有効期限
- ログアウト時の完全なセッション削除
- セッションハイジャック対策

### 3. CSRF攻撃対策
- Flask-WTFによる自動CSRF保護
- フォームトークンの検証

---

## トラブルシューティング

### よくある問題と解決方法

#### 1. ログインできない
- メールアドレスとパスワードを再確認
- データベースにユーザーが正しく登録されているか確認

#### 2. ログイン後にエラー
- `login_manager.login_view` の設定を確認
- `user_loader` 関数が正しく実装されているか確認

#### 3. Remember Me が効かない
- ブラウザのCookie設定を確認
- SECRET_KEY が正しく設定されているか確認

---

## まとめ

- ログインフォームとパスワード認証を実装した
- Flask-Login によるセッション管理を学んだ
- セキュアなリダイレクト処理を理解した
- @login_required による認可制御を習得した

**明日予告**: いよいよ実用的な To-Do リスト機能を作成します！タスクの作成・表示・管理の基本を実装して、「実際に使えるアプリ」に進化させましょう！
