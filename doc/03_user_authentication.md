# Day 3: ユーザー認証機能の実装

## 今日のゴール

ユーザーのログイン・ログアウト機能を実装し、セッション管理の基本概念を理解する。

## なぜこれを学ぶのか？

ユーザー認証は、Webアプリケーションの「門番」のような役割を果たします。これは、あなたの家の玄関にある鍵と同じで、正しい鍵（ユーザー名とパスワード）を持つ人だけが中に入れるようにします。

また、一度ログインした後は「セッション」という仕組みで、その人が正当なユーザーであることを覚えておきます。これは、友人があなたの家を訪れた時に、一度確認すれば、その日の間は何度でも自由に出入りできるのと似ています。

## 実装内容

### 1. Flask-Loginの基本概念

Flask-Loginは、ユーザー認証を簡単に実装できるFlaskの拡張機能です。

#### 主要なコンポーネント

```python
# app/__init__.py の設定
from flask_login import LoginManager

login_manager = LoginManager()
login_manager.login_view = "user.login"  # ログインページのルート
login_manager.login_message = "このページにアクセスするにはログインが必要です。"
login_manager.login_message_category = "warning"
```

### 2. Userモデルの認証機能

現在のUserモデルには、Flask-Loginに必要な機能が実装されています：

```python
# app/models/user.py
from flask_login import UserMixin

class User(UserMixin, db.Model):
    # ...既存のフィールド...
    
    def set_password(self, password: str) -> None:
        """パスワードをハッシュ化して保存"""
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        """パスワードが正しいかチェック"""
        return check_password_hash(self.password_hash, password)
```

#### UserMixinが提供する機能

- `is_authenticated`: ユーザーが認証済みかどうか
- `is_active`: ユーザーがアクティブかどうか
- `is_anonymous`: 匿名ユーザーかどうか
- `get_id()`: ユーザーIDを取得

### 3. ユーザーローダー関数

Flask-Loginが、セッションからユーザーを復元するために使用する関数：

```python
# app/__init__.py
@login_manager.user_loader
def load_user(user_id: str) -> Optional[Any]:
    """セッションからユーザーIDを受け取り、Userオブジェクトを返す"""
    from app.models.user import User
    
    try:
        return User.query.get(int(user_id))
    except Exception:
        return None
```

### 4. ログインフォーム

現在のログインフォームの構造：

```python
# app/forms/user.py
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField, SubmitField
from wtforms.validators import DataRequired, Email

class LoginForm(FlaskForm):
    email = StringField('メールアドレス', validators=[DataRequired(), Email()])
    password = PasswordField('パスワード', validators=[DataRequired()])
    remember_me = BooleanField('ログイン状態を保持')
    submit = SubmitField('ログイン')
```

### 5. ログイン・ログアウトの実装

現在のログイン処理の流れ：

```python
# app/routes/user.py の一部
from flask_login import login_user, logout_user, login_required

@user_bp.route('/login', methods=['GET', 'POST'])
def login():
    """ログイン処理"""
    form = LoginForm()
    if form.validate_on_submit():
        # ユーザーをメールアドレスで検索
        user = User.query.filter_by(email=form.email.data).first()
        
        # パスワードをチェック
        if user and user.check_password(form.password.data):
            # ログイン処理
            login_user(user, remember=form.remember_me.data)
            flash('ログインしました。', 'success')
            
            # 元々アクセスしようとしていたページがあれば、そこにリダイレクト
            next_page = request.args.get('next')
            if not next_page or url_parse(next_page).netloc != '':
                next_page = url_for('main.home')
            return redirect(next_page)
        else:
            flash('メールアドレスまたはパスワードが間違っています。', 'error')
    
    return render_template('user/login.html', form=form)

@user_bp.route('/logout')
@login_required
def logout():
    """ログアウト処理"""
    logout_user()
    flash('ログアウトしました。', 'info')
    return redirect(url_for('main.home'))
```

### 6. セッション管理

Flask-Loginは、以下の方法でセッションを管理します：

1. **ログイン時**: ユーザーIDをセッションに保存
2. **リクエスト時**: セッションからユーザーIDを取得し、`load_user`関数でUserオブジェクトを復元
3. **ログアウト時**: セッションからユーザー情報を削除

### 7. テンプレートでの認証状態確認

テンプレートで現在のユーザー状態を確認：

```html
<!-- app/templates/base.html の一部 -->
{% if current_user.is_authenticated %}
    <p>こんにちは、{{ current_user.first_name }}さん！</p>
    <a href="{{ url_for('user.logout') }}">ログアウト</a>
{% else %}
    <a href="{{ url_for('user.login') }}">ログイン</a>
    <a href="{{ url_for('user.register') }}">新規登録</a>
{% endif %}
```

## ポイント解説

### 1. パスワードのセキュリティ

**重要**: パスワードは絶対に平文で保存してはいけません。

```python
# 悪い例（絶対にやってはいけない）
user.password = "plain_password"  # ❌

# 良い例
user.set_password("plain_password")  # ✅ ハッシュ化される
```

### 2. セッションの仕組み

1. **ユーザーがログイン** → サーバーがセッションIDを生成
2. **セッションIDをCookieとして送信** → ブラウザが保存
3. **次回のリクエスト時** → ブラウザがCookieを自動送信
4. **サーバーがセッションIDを確認** → ユーザーを特定

### 3. `@login_required`デコレータ

認証が必要なページに使用：

```python
@app.route('/protected')
@login_required
def protected_page():
    return "ログインユーザーのみアクセス可能"
```

### 4. CSRFプロテクション

フォームには自動的にCSRFトークンが追加され、セキュリティが強化されます：

```html
<form method="POST">
    {{ form.hidden_tag() }}  <!-- CSRFトークンが含まれる -->
    <!-- その他のフィールド -->
</form>
```

## 今日の成果

1. ユーザー認証の基本概念を理解しました
2. Flask-Loginの設定と使用方法を学習しました
3. セッション管理の仕組みを理解しました
4. セキュアなパスワード処理の重要性を学びました

## 動作確認

1. `poetry run python init_db.py` でデータベースを初期化
2. `poetry run python wsgi.py` でアプリケーションを起動
3. ブラウザで `http://127.0.0.1:5000` にアクセス
4. ユーザー登録・ログイン機能をテスト

## まとめ

- ユーザー認証は、正当なユーザーのみにアクセスを許可する重要な機能
- Flask-Loginを使用することで、セッション管理が自動化される
- パスワードは必ずハッシュ化して保存する
- CSRFプロテクションにより、セキュリティが強化される

## 更新履歴

- Day 3: 初版作成
