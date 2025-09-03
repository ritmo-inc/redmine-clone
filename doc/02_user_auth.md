# Day 2: ユーザー登録機能を作ろう

---

### 🎯 今日の学習目標

この1日の学習を完了すると、以下のスキルが身につきます：

| 学習目標 | 実務での活用場面 | 習得レベル |
|---------|---------------|----------|
| **Flask-WTFフォーム開発** | ユーザー入力画面の作成 | ✅ バリデーション付きフォームが作れる |
| **ユーザー認証システム** | 会員制サイト・管理画面開発 | ✅ 登録からログアウトまで完結実装 |
| **パスワードハッシュ化** | セキュアなWebアプリ開発 | ✅ 安全なパスワード保存が理解できる |
| **Flask-Login統合** | セッション管理システム | ✅ ログイン状態の維持・制御ができる |
| **テンプレート継承** | 効率的なHTML管理 | ✅ 共通レイアウトの再利用ができる |
| **Bootstrap UI設計** | 美しいWebインターフェース | ✅ プロレベルの画面デザインが作れる |

### 💼 実務での価値

**なぜユーザー認証を学ぶのか？**
- **すべてのWebサービス**で必須の機能（ECサイト、SNS、業務システム）
- **セキュリティの基礎**を実践で身につけられる
- **Flask開発の核心**（フォーム処理、セッション管理、テンプレート）を習得
- **チーム開発**で即戦力になる技術力が身につく

---

## 今日のゴール 🎯

**Web 画面からユーザー登録ができるようになる**

- 登録フォームが表示される
- 入力チェックが働く
- データベースに保存される
- 成功メッセージが出る

---

## なぜユーザー登録が必要？

タスク管理アプリは「誰のタスク」かを区別する必要があります。
まずは「自分のアカウント」を作れるようにしましょう。

### 📊 実装ステップ一覧

| パート | 内容 | ステップ数 | 所要時間 |
|--------|------|-----------|----------|
| **Part 1** | 最小限の登録画面 | 3ステップ | 15分 |
| **Part 2** | フォーム作成 | 1ステップ | 20分 |
| **Part 3** | フォームクラス | 5ステップ | 30分 |
| **Part 4** | ログイン機能 | 4ステップ | 25分 |
| **Part 5** | Flask-Login設定 | 5ステップ | 25分 |
| **Part 6** | HTMLテンプレート | 12ステップ | 60分 |
| **Part 7** | ベーステンプレート | 5ステップ | 25分 |
| **Part 8** | データベース初期化 | 3ステップ | 15分 |
| **合計** | - | **38ステップ** | **約215分** |

---

## Part 1: 最小限の登録画面を作る（15 分）

### Step 1.1: ルートを 1 つ作る（所要時間：5 分）

**このステップで学ぶこと**: ブラウザで`/register`にアクセスしたら文字が表示されるようにします

**なぜ必要？**: Web アプリは「URL」と「表示内容」を結びつける必要があります。これを「ルーティング」と呼びます。まずは最小限の仕組みを作って動作確認します。

**コードの仕組み解説**:

- `Blueprint`: 機能ごとにルートをまとめる仕組み（ユーザー関連を 1 つにまとめる）
- `@user_bp.route('/register')`: 「/register にアクセスされたら下の関数を実行」という意味
- `return "文字列"`: ブラウザに文字をそのまま表示する

```python
# filepath: app/routes/user.py
from flask import Blueprint

user_bp = Blueprint('user', __name__)

@user_bp.route('/register')
def register():
    return "登録画面（準備中）"
```

**確認方法**:

1. サーバーを起動: `task run`
2. ブラウザで `http://localhost:5000/register` にアクセス
3. 「登録画面（準備中）」と表示されれば OK

**よくあるエラー**:

- 「404 Not Found」→ Blueprint が登録されていない
- 解決方法: 後で app/**init**.py に登録します

---

### Step 1.2: HTML を返すようにする（所要時間：3 分）

**このステップで学ぶこと**: 文字列ではなく、きちんとした HTML ページを返すように変更します

**なぜ必要？**: 文字列だけでは見た目が悪く、フォームも作れません。HTML ファイルを読み込んで表示する仕組みに変更します。

**コードの仕組み解説**:

- `render_template()`: HTML ファイルを読み込んでブラウザに返す関数
- `'user/register.html'`: `templates/user/register.html`ファイルを指定
- Flask は自動で`templates/`フォルダを探してくれます

```python
# filepath: app/routes/user.py
from flask import Blueprint, render_template

user_bp = Blueprint('user', __name__)

@user_bp.route('/register')
def register():
    return render_template('user/register.html')
```

**確認方法**:

1. まだ HTML ファイルがないので、次の Step で作成します
2. この時点では動作しませんが、コードの準備ができました

---

### Step 1.3: 最小限の HTML を作る（所要時間：4 分）

**このステップで学ぶこと**: ユーザー登録ページの基本的な HTML ファイルを作成します

**なぜ必要？**: ブラウザに表示するには、HTML ファイルが必要です。まずは最小限の内容で表示確認をします。

**コードの仕組み解説**:

- `<!DOCTYPE html>`: 「これは HTML5 文書です」という宣言
- `<head>`: ページの設定情報（タイトルなど）
- `<body>`: 実際にブラウザに表示される内容

```html
<!-- filepath: app/templates/user/register.html -->
<!DOCTYPE html>
<html>
  <head>
    <title>登録</title>
  </head>
  <body>
    <h1>ユーザー登録</h1>
    <p>ここに登録フォームを作ります</p>
  </body>
</html>
```

**確認方法**:

1. ブラウザで `/register` にアクセス
2. 「ユーザー登録」というページが表示されれば OK

---

## Part 2: フォームを作る（20 分）

### Step 2.1: 入力欄を 1 つ追加（所要時間：5 分）

**このステップで学ぶこと**: HTML ページに名前を入力できる欄を追加します

**なぜ必要？**: Web アプリでユーザーから情報を受け取るには「フォーム」が必要です。まず 1 つの入力欄から始めて、フォームの基本を学びます。

**コードの仕組み解説**:

- `<form method="POST">`: データを送信するための枠組み（封筒のようなもの）
- `<label>`: 入力欄の説明文（「これは何を入力する欄か」を示す）
- `<input type="text">`: 文字を入力できる箱
- `name="name"`: この入力欄に「name」という名前をつける（後でサーバー側で識別するため）

```html
<!-- filepath: app/templates/user/register.html -->
<!-- 既存のコード -->
<body>
  <h1>ユーザー登録</h1>
  <form method="POST">
    <label>名前：</label>
    <input type="text" name="name" />
  </form>
</body>
<!-- 既存のコード -->
```

**確認方法**:

1. ブラウザで `/register` にアクセス
2. 名前の入力欄が表示されることを確認
3. 文字を入力できることを確認（まだ送信はできません）

### 📋 HTMLフォームの基本要素

| 要素 | タグ | 用途 | 属性例 |
|------|------|------|--------|
| フォーム枠 | `<form>` | 入力フォームの外枠 | `method="POST"` |
| ラベル | `<label>` | 入力欄の説明文 | `for="name"` |
| テキスト入力 | `<input type="text">` | 文字入力欄 | `name="username"` |
| メール入力 | `<input type="email">` | メールアドレス欄 | `required` |
| パスワード | `<input type="password">` | パスワード欄 | `minlength="8"` |
| 送信ボタン | `<button type="submit">` | フォーム送信 | `class="btn"` |

---

## Part 3: フォームクラスを作る（30分）

### Step 3.1: 最小限のフォームクラス作成（所要時間：3分）

**このステップで学ぶこと**: Flask-WTFを使って、送信ボタンだけの最小限フォームを作ります

**なぜ必要？**: HTMLの`<form>`タグだけでは、セキュリティやデータ検証が不十分です。Flask-WTFを使うと、CSRF攻撃防止や入力チェックが簡単にできます。

**コードの仕組み解説**:
- `FlaskForm`: フォームを作るための基本クラス（設計図の元になる部分）
- `SubmitField`: 送信ボタンを作る（「送信」と書かれたボタン）
- `class`を使う理由: フォームの部品を1つのまとまりとして管理できる

日常例：申込用紙のテンプレートを作るようなもの
- FlaskForm = 白紙の用紙
- SubmitField = 一番下にある「提出」ボタン

```python
# filepath: app/forms/user.py
from flask_wtf import FlaskForm
from wtforms import SubmitField

class RegistrationForm(FlaskForm):
    """ユーザー登録フォーム"""
    submit = SubmitField('登録')
```

**確認方法**:
1. ファイルを保存
2. Pythonで`from app.forms.user import RegistrationForm`が実行できるか確認
3. エラーが出なければOK

**よくあるエラー**: ModuleNotFoundError: No module named 'flask_wtf'
- 原因: Flask-WTFがインストールされていない
- 解決: `pip install flask-wtf`を実行

---

### Step 3.2: ユーザー名の入力欄を追加（所要時間：5分）

**このステップで学ぶこと**: フォームにユーザー名を入力する欄を追加します

**なぜ必要？**: ユーザーを識別するための一意な名前が必要です。これがログイン時のIDになります。

**コードの仕組み解説**:
- `StringField`: 1行のテキスト入力欄（文字を入力する箱）
- `validators`: 入力チェックのルール（空欄禁止、文字数制限など）
- `DataRequired`: 必須入力（空欄を許さない）
- `Length`: 文字数の最小・最大を指定

```python
# filepath: app/forms/user.py
from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField  # StringFieldを追加
from wtforms.validators import DataRequired, Length  # バリデータを追加

class RegistrationForm(FlaskForm):
    """ユーザー登録フォーム"""
    username = StringField('ユーザー名', validators=[
        DataRequired(message='ユーザー名は必須です'),
        Length(min=3, max=20, message='3～20文字で入力してください')
    ])
    submit = SubmitField('登録')
```

**確認方法**:
1. コードを保存
2. まだ画面では確認できません（次のPartで確認）
3. エラーが出なければOK

**よくあるエラー**: NameError: name 'StringField' is not defined
- 原因: importし忘れ
- 解決: `from wtforms import StringField`を追加

---

### Step 3.3: 表示名とメールアドレス欄を追加（所要時間：5分）

**このステップで学ぶこと**: 実名とメールアドレスの入力欄を追加します

**なぜ必要？**: 
- 表示名: 画面に表示する名前（本名やニックネーム）
- メール: パスワードリセットや通知のため

**コードの仕組み解説**:
- `EmailField`: メールアドレス専用の入力欄（@マークのチェック付き）
- `Email()`: メールアドレス形式をチェックするバリデータ

```python
# filepath: app/forms/user.py
from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField, EmailField  # EmailFieldを追加
from wtforms.validators import DataRequired, Length, Email  # Emailを追加

class RegistrationForm(FlaskForm):
    """ユーザー登録フォーム"""
    username = StringField('ユーザー名', validators=[
        DataRequired(message='ユーザー名は必須です'),
        Length(min=3, max=20, message='3～20文字で入力してください')
    ])
    
    name = StringField('表示名', validators=[
        DataRequired(message='表示名は必須です'),
        Length(min=1, max=50, message='50文字以下で入力してください')
    ])
    
    email = EmailField('メールアドレス', validators=[
        DataRequired(message='メールアドレスは必須です'),
        Email(message='正しいメール形式で入力してください')
    ])
    
    submit = SubmitField('登録')
```

**確認方法**:
1. コードにエラーがないか確認
2. 各フィールドが正しく定義されているか確認

---

### Step 3.4: パスワード欄を追加（所要時間：5分）

**このステップで学ぶこと**: パスワードと確認用パスワードの入力欄を追加します

**なぜ必要？**: アカウントを守るための秘密の文字列。確認欄は入力ミスを防ぐため。

**コードの仕組み解説**:
- `PasswordField`: パスワード入力欄（入力文字が●で隠れる）
- `EqualTo`: 他の欄と同じ値かチェック（確認用）
- 2つの欄を用意する理由: タイプミスでログインできなくなるのを防ぐ

```python
# filepath: app/forms/user.py
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, EmailField  # PasswordFieldを追加
from wtforms.validators import DataRequired, Length, Email, EqualTo  # EqualToを追加

class RegistrationForm(FlaskForm):
    """ユーザー登録フォーム"""
    username = StringField('ユーザー名', validators=[
        DataRequired(message='ユーザー名は必須です'),
        Length(min=3, max=20, message='3～20文字で入力してください')
    ])
    
    name = StringField('表示名', validators=[
        DataRequired(message='表示名は必須です'),
        Length(min=1, max=50, message='50文字以下で入力してください')
    ])
    
    email = EmailField('メールアドレス', validators=[
        DataRequired(message='メールアドレスは必須です'),
        Email(message='正しいメール形式で入力してください')
    ])
    
    password = PasswordField('パスワード', validators=[
        DataRequired(message='パスワードは必須です'),
        Length(min=6, message='6文字以上で入力してください')
    ])
    
    password2 = PasswordField('パスワード（確認）', validators=[
        DataRequired(message='確認用パスワードは必須です'),
        EqualTo('password', message='パスワードが一致しません')
    ])
    
    submit = SubmitField('登録')
```

**確認方法**:
1. すべてのフィールドが定義されているか確認
2. バリデータのメッセージが日本語になっているか確認

**よくあるエラー**: password2のEqualToが動作しない
- 原因: 比較対象のフィールド名が間違っている
- 解決: `EqualTo('password')`の'password'は上のフィールド名と完全一致させる

---

### Step 3.5: 重複チェック機能を追加（所要時間：7分）

**このステップで学ぶこと**: ユーザー名とメールアドレスが既に使われていないかチェックする機能を追加

**なぜ必要？**: 同じユーザー名やメールは1人しか使えないようにする必要があります。

**コードの仕組み解説**:
- `validate_フィールド名`: 特別な名前のメソッド（自動で呼ばれる）
- `ValidationError`: エラーを発生させる（「このユーザー名は使用済み」など）
- データベースを検索して重複をチェック

```python
# filepath: app/forms/user.py
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, EmailField
from wtforms.validators import DataRequired, Length, Email, EqualTo, ValidationError  # ValidationErrorを追加
from app.models.user import User  # Userモデルをインポート

class RegistrationForm(FlaskForm):
    """ユーザー登録フォーム"""
    username = StringField('ユーザー名', validators=[
        DataRequired(message='ユーザー名は必須です'),
        Length(min=3, max=20, message='3～20文字で入力してください')
    ])
    
    name = StringField('表示名', validators=[
        DataRequired(message='表示名は必須です'),
        Length(min=1, max=50, message='50文字以下で入力してください')
    ])
    
    email = EmailField('メールアドレス', validators=[
        DataRequired(message='メールアドレスは必須です'),
        Email(message='正しいメール形式で入力してください')
    ])
    
    password = PasswordField('パスワード', validators=[
        DataRequired(message='パスワードは必須です'),
        Length(min=6, message='6文字以上で入力してください')
    ])
    
    password2 = PasswordField('パスワード（確認）', validators=[
        DataRequired(message='確認用パスワードは必須です'),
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
```

**確認方法**:
1. コードにエラーがないか確認
2. validate_メソッドが正しく定義されているか確認

**よくあるエラー**: ImportError: cannot import name 'User'
- 原因: Userモデルがまだ作成されていない
- 解決: Day 1でUserモデルを作成済みか確認

---

### Step 3.6: ログインフォームを作成（所要時間：3分）

**このステップで学ぶこと**: ログイン用の簡単なフォームクラスを追加

**なぜ必要？**: 登録したユーザーがログインできるようにするため。登録フォームより簡単です。

**コードの仕組み解説**:
- 登録フォームと違い、ユーザー名とパスワードだけ
- 重複チェックは不要（既存ユーザーがログインするため）

```python
# filepath: app/forms/user.py
# ...既存のRegistrationFormクラスの後に追加...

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

**確認方法**:
1. 2つのクラス（RegistrationFormとLoginForm）が定義されているか確認
2. インポート文がすべて揃っているか確認

**よくあるエラー**: IndentationError
- 原因: クラスのインデント（字下げ）が間違っている
- 解決: classは左端から始める、中身は4文字分字下げ

### 📝 Flask-WTFフォームフィールド一覧

| フィールドタイプ | 用途 | バリデーター例 | HTMLタイプ |
|----------------|------|---------------|-----------|
| `StringField` | 短い文字入力 | `DataRequired()`, `Length(min=3, max=20)` | `text` |
| `EmailField` | メールアドレス | `DataRequired()`, `Email()` | `email` |
| `PasswordField` | パスワード | `DataRequired()`, `Length(min=8)` | `password` |
| `TextAreaField` | 長文入力 | `Length(max=500)` | `textarea` |
| `SelectField` | 選択肢から選ぶ | `DataRequired()` | `select` |
| `BooleanField` | チェックボックス | - | `checkbox` |
| `SubmitField` | 送信ボタン | - | `submit` |

---

## Part 4: 認証ルートの作成（35分）

### Step 4.1: 基本的な登録ルートを作る（所要時間：5分）

**このステップで学ぶこと**: `/register`にアクセスしたらフォームを表示するルートを作る

**なぜ必要？**: フォームクラスを作っただけでは画面に表示されません。URLとフォームを結びつける必要があります。

**コードの仕組み解説**:
- `methods=['GET', 'POST']`: GETは表示、POSTは送信を受け付ける
- `form = RegistrationForm()`: フォームクラスのインスタンスを作成
- `render_template`: HTMLにフォームを渡して表示

```python
# filepath: app/routes/user.py
from flask import Blueprint, render_template
from app.forms.user import RegistrationForm

user_bp = Blueprint('user', __name__)

@user_bp.route('/register', methods=['GET', 'POST'])
def register():
    """ユーザー登録画面"""
    form = RegistrationForm()
    return render_template('user/register.html', form=form)
```

**確認方法**:
1. サーバーを起動: `task run`
2. `/register`にアクセス
3. フォームが表示されるか確認（まだ動作しません）

**よくあるエラー**: TemplateNotFound
- 原因: HTMLテンプレートがまだない
- 解決: 次のPartでHTMLを作成します

---

### Step 4.2: ログイン判定を追加（所要時間：5分）

**このステップで学ぶこと**: ログイン済みユーザーのチェック機能を追加

**なぜ必要？**: ログインしている人が再度登録画面を見るのはおかしいので、ホームに転送します。

**コードの仕組み解説**:
- `current_user`: 現在ログインしているユーザー情報
- `is_authenticated`: ログインしているかTrue/False
- `redirect`: 別のページに移動させる
- `url_for`: URLを動的に生成（名前からURLを作る）

```python
# filepath: app/routes/user.py
from flask import Blueprint, render_template, redirect, url_for  # redirectとurl_forを追加
from flask_login import current_user  # current_userを追加
from app.forms.user import RegistrationForm

user_bp = Blueprint('user', __name__)

@user_bp.route('/register', methods=['GET', 'POST'])
def register():
    """ユーザー登録画面"""
    # ログイン済みならホームへ
    if current_user.is_authenticated:
        return redirect(url_for('main.home'))
    
    form = RegistrationForm()
    return render_template('user/register.html', form=form)
```

**確認方法**:
1. コードにエラーがないか確認
2. import文が正しく追加されているか確認

---

### Step 4.3: フォーム送信処理を追加（所要時間：7分）

**このステップで学ぶこと**: フォームが送信されたときの処理を追加

**なぜ必要？**: ユーザーが入力したデータを受け取り、正しいかチェックしてデータベースに保存する必要があります。

**コードの仕組み解説**:
- `validate_on_submit()`: 送信ボタンが押されて、入力が正しいかチェック
- `form.フィールド名.data`: ユーザーが入力した値を取得
- `User()`: 新しいユーザーオブジェクトを作成
- `set_password()`: パスワードを暗号化して保存

日常例：申込用紙の処理
- 記入内容をチェック→データベースに保存→完了通知

```python
# filepath: app/routes/user.py
from flask import Blueprint, render_template, redirect, url_for, flash  # flashを追加
from flask_login import current_user
from app import db  # データベース操作用
from app.models.user import User  # Userモデル
from app.forms.user import RegistrationForm

user_bp = Blueprint('user', __name__)

@user_bp.route('/register', methods=['GET', 'POST'])
def register():
    """ユーザー登録画面"""
    if current_user.is_authenticated:
        return redirect(url_for('main.home'))
    
    form = RegistrationForm()
    
    # フォームが送信されたとき
    if form.validate_on_submit():
        # ユーザーオブジェクトを作成
        user = User(
            username=form.username.data,
            name=form.name.data,
            email=form.email.data
        )
        # パスワードを暗号化して設定
        user.set_password(form.password.data)
        
        # データベースに保存
        db.session.add(user)
        db.session.commit()
        
        # 成功メッセージ
        flash(f'{user.name}さん、登録が完了しました！', 'success')
        return redirect(url_for('user.login'))
    
    return render_template('user/register.html', form=form)
```

**確認方法**:
1. コードが正しく記述されているか確認
2. if文のインデントが正しいか確認

**よくあるエラー**: OperationalError: no such table: user
- 原因: データベーステーブルがまだ作成されていない
- 解決: 後のステップでデータベースを初期化

---

### Step 4.4: ログイン機能を追加（所要時間：8分）

**このステップで学ぶこと**: ログイン画面とログイン処理を実装

**なぜ必要？**: 登録したユーザーがアプリを使えるように、ログイン機能が必要です。

**コードの仕組み解説**:
- `LoginForm`: ログイン用のフォーム
- `query.filter_by()`: データベースからユーザーを検索
- `check_password()`: パスワードが正しいか確認
- `login_user()`: セッションにログイン情報を保存

```python
# filepath: app/routes/user.py
# ...既存のimportとregister関数の後に追加...

from flask_login import login_user  # login_userを追加
from app.forms.user import RegistrationForm, LoginForm  # LoginFormを追加

@user_bp.route('/login', methods=['GET', 'POST'])
def login():
    """ログイン画面"""
    # ログイン済みならホームへ
    if current_user.is_authenticated:
        return redirect(url_for('main.home'))
    
    form = LoginForm()
    
    # フォームが送信されたとき
    if form.validate_on_submit():
        # ユーザー名でユーザーを検索
        user = User.query.filter_by(username=form.username.data).first()
        
        # ユーザーが存在し、パスワードが正しい場合
        if user and user.check_password(form.password.data):
            login_user(user)  # ログイン処理
            flash(f'{user.name}さん、お帰りなさい！', 'success')
            return redirect(url_for('main.home'))
        
        # ログイン失敗
        flash('ユーザー名またはパスワードが違います', 'danger')
    
    return render_template('user/login.html', form=form)
```

**確認方法**:
1. login関数が正しく定義されているか確認
2. import文が更新されているか確認

---

### Step 4.5: ログアウト機能を追加（所要時間：5分）

**このステップで学ぶこと**: ログアウト機能を実装

**なぜ必要？**: アプリを使い終わったらログアウトできるようにし、セキュリティを保ちます。

**コードの仕組み解説**:
- `@login_required`: ログインしていないとアクセスできない
- `logout_user()`: セッションからログイン情報を削除

```python
# filepath: app/routes/user.py
# ...既存のimportに追加...

from flask_login import login_user, logout_user, login_required  # logout_userとlogin_requiredを追加

# ...既存のregisterとlogin関数の後に追加...

@user_bp.route('/logout')
@login_required  # ログイン必須

def logout():
    """ログアウト処理"""
    flash('ログアウトしました', 'info')
    logout_user()  # ログアウト
    return redirect(url_for('main.home'))
```

**確認方法**:
1. logout関数が正しく定義されているか確認
2. `@login_required`デコレータが付いているか確認

**よくあるエラー**: デコレータの位置が間違っている
- 原因: `@login_required`はdefの直前に書く
- 解決: デコレータとdefの間に空行を入れない

---

### Step 4.6: プロフィールページを追加（所要時間：5分）

**このステップで学ぶこと**: ログインユーザーのプロフィールページを作成

**なぜ必要？**: ユーザーが自分の情報を確認できるページがあると便利です。

```python
# filepath: app/routes/user.py
# ...既存のregister, login, logout関数の後に追加...

@user_bp.route('/profile')
@login_required
def profile():
    """プロフィール表示"""
    return render_template('user/profile.html', title='プロフィール')
```

**確認方法**:
1. すべてのルート関数が定義されたか確認
2. 次のPartでHTMLテンプレートを作成します

### 🔐 ユーザー認証のルート（URL）一覧

| URL | メソッド | 機能 | ログイン要否 | リダイレクト先 |
|-----|---------|------|-------------|--------------|
| `/register` | GET | 登録フォーム表示 | 不要 | - |
| `/register` | POST | 登録処理 | 不要 | `/login` |
| `/login` | GET | ログインフォーム表示 | 不要 | - |
| `/login` | POST | ログイン処理 | 不要 | `/profile` |
| `/logout` | GET | ログアウト処理 | 必要 | `/login` |
| `/profile` | GET | プロフィール表示 | 必要 | - |

---

## Part 5: Flask-Loginの設定（20分）

### Step 5.1: LoginManagerの基本設定（所要時間：5分）

**このステップで学ぶこと**: Flask-Loginをアプリに組み込む最小限の設定を追加

**なぜ必要？**: Flask-Loginは「今誰がログインしているか」を管理するライブラリです。これを設定しないとログイン機能が動きません。

**コードの仕組み解説**:
- `LoginManager()`: ログイン管理の中心オブジェクト
- `init_app()`: Flaskアプリと連携させる
- `login_view`: ログインが必要なときの移動先

日常例：入館管理システム
- LoginManager = 入館管理の受付
- login_view = IDカード発行窓口の場所

```python
# filepath: app/__init__.py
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
    login_manager.login_view = 'user.login'  # ログインページのURL
    
    return app
```

**確認方法**:
1. コードにエラーがないか確認
2. login_managerが正しく初期化されているか確認

**よくあるエラー**: NameError: name 'LoginManager' is not defined
- 原因: Flask-Loginがインストールされていない
- 解決: `pip install flask-login`を実行

---

### Step 5.2: メッセージ設定を追加（所要時間：3分）

**このステップで学ぶこと**: ログインが必要な時のメッセージを設定

**なぜ必要？**: ログインしていないユーザーが制限ページにアクセスしたとき、わかりやすい説明を表示します。

**コードの仕組み解説**:
- `login_message`: 表示するメッセージ内容
- `login_message_category`: メッセージの種類（warning=警告、info=情報）

```python
# filepath: app/__init__.py
# ...既存のコード...
    login_manager.init_app(app)
    login_manager.login_view = 'user.login'
    login_manager.login_message = 'このページを見るにはログインが必要です'  # 追加
    login_manager.login_message_category = 'warning'  # 追加
    
    return app
```

**確認方法**:
1. メッセージが日本語になっているか確認
2. categoryが'warning'に設定されているか確認

---

### Step 5.3: ユーザーローダー関数を追加（所要時間：7分）

**このステップで学ぶこと**: ユーザーIDからユーザー情報を取得する関数を設定

**なぜ必要？**: Flask-Loginは「ユーザーID」だけを保存しています。そのIDから実際のユーザー情報を取得する方法を教える必要があります。

**コードの仕組み解説**:
- `@login_manager.user_loader`: 特殊なデコレータ（この関数を使うよう指示）
- `User.query.get()`: IDでユーザーをデータベースから取得
- `int(user_id)`: 文字列を数値に変換

日常例：会員カードの番号から会員情報を取得
- user_id = 会員番号
- User.query.get = 会員データベースで検索

```python
# filepath: app/__init__.py
# ...既存のコード...
    login_manager.login_message = 'このページを見るにはログインが必要です'
    login_manager.login_message_category = 'warning'
    
    @login_manager.user_loader
    def load_user(user_id):
        """ユーザーIDからユーザーオブジェクトを取得"""
        from app.models.user import User
        return User.query.get(int(user_id))
    
    return app
```

**確認方法**:
1. 関数が正しく定義されているか確認
2. importがcreate_app関数内にあることを確認

**よくあるエラー**: 循環インポートエラー
- 原因: ファイル同士がお互いにimportし合っている
- 解決: Userのimportを関数内に置く（上記の通り）

---

### Step 5.4: Blueprintを登録（所要時間：5分）

**このステップで学ぶこと**: 作成したルートをアプリに登録

**なぜ必要？**: Blueprintは作っただけでは動きません。Flaskアプリに「このBlueprintを使う」と登録する必要があります。

**コードの仕組み解説**:
- `register_blueprint()`: Blueprintをアプリに結びつける
- main_bp: ホームページ等の一般ページ
- user_bp: ユーザー関連ページ

```python
# filepath: app/__init__.py
# ...既存のコード...
    @login_manager.user_loader
    def load_user(user_id):
        from app.models.user import User
        return User.query.get(int(user_id))
    
    # Blueprintの登録
    from app.routes.main import main_bp
    from app.routes.user import user_bp
    app.register_blueprint(main_bp)
    app.register_blueprint(user_bp)
    
    return app
```

**確認方法**:
1. 2つのBlueprintが登録されているか確認
2. import文が正しいか確認

**よくあるエラー**: ImportError: cannot import name 'main_bp'
- 原因: main.pyファイルがまだ作成されていない
- 解決: Day 1でmain.pyを作成済みか確認

---

## Part 6: 登録画面テンプレートの作成（50分）

### Step 6.1: 基本HTMLページ作成（所要時間：5分）

**このステップで学ぶこと**: テンプレート継承を使って最小限のHTMLページを作成する

**なぜ必要？**: HTMLを1から書くと大変なので、共通レイアウト（ヘッダーやナビゲーション）を再利用できるテンプレート継承という仕組みを使います。

**コードの仕組み解説**:
- `{% extends "base.html" %}`: 基本レイアウトファイルを継承（コピーして使う）
- `{% block content %}`: この部分だけ自分用にカスタマイズできる領域
- `{% endblock %}`: カスタマイズ領域の終わり

日常例：年賀状テンプレートのようなもの
- base.html = 年賀状の基本デザイン（枠や装飾）
- block content = 自分で書くメッセージ部分

```html
<!-- filepath: app/templates/user/register.html -->
{% extends "base.html" %}
{% block content %}
<h1>ユーザー登録</h1>
<p>ここに登録フォームを作成します</p>
{% endblock %}
```

**確認方法**:
1. サーバーを起動: `task run`
2. `/register`にアクセス
3. 「ユーザー登録」というタイトルが表示されればOK

**よくあるエラー**: TemplateNotFound: base.html
- 原因: ベーステンプレートがまだ作成されていない
- 解決: 後のStepでbase.htmlを作成します

---

### Step 6.2: カード形式の枠作成（所要時間：5分）

**このステップで学ぶこと**: Bootstrapのカードコンポーネントで美しい枠を作る

**なぜ必要？**: ただのテキストよりも、カード形式にすることで見た目が美しく、プロっぽいWebアプリに見えます。

**コードの仕組み解説**:
- `<div class="row justify-content-center">`: 画面中央に配置する仕組み
- `<div class="col-md-6">`: 画面幅の半分（6/12）を使用
- `<div class="card">`: Bootstrap のカード（四角い枠）
- `<div class="card-header">`: カードの上部（タイトル部分）

```html
<!-- filepath: app/templates/user/register.html -->
{% extends "base.html" %}
{% block content %}
<div class="row justify-content-center">
  <div class="col-md-6">
    <div class="card">
      <div class="card-header">
        <h4 class="mb-0">👤 ユーザー登録</h4>
      </div>
      <div class="card-body">
        <p>ここにフォームを作成します</p>
      </div>
    </div>
  </div>
</div>
{% endblock %}
```

**確認方法**:
1. ページをリロード
2. 中央に四角い枠が表示される
3. 上部に「👤 ユーザー登録」が表示されればOK

---

### Step 6.3: フォーム開始タグ追加（所要時間：5分）

**このステップで学ぶこと**: HTMLフォームの基本構造を作成する

**なぜ必要？**: ユーザーがデータを入力して送信できるようにするため。また、セキュリティ対策（CSRF攻撃防止）も同時に設定します。

**コードの仕組み解説**:
- `<form method="POST">`: POST方式でデータを送信（URLに情報が表示されない安全な方法）
- `{{ form.hidden_tag() }}`: CSRF攻撃を防ぐための隠しタグ（必須）
- Flask-WTFが自動でセキュリティトークンを生成

日常例：郵便物の送り方
- GET = ハガキ（内容が誰でも見える）
- POST = 封筒（中身が見えない）
- hidden_tag = 差出人の印鑑（偽造防止）

```html
<!-- filepath: app/templates/user/register.html -->
{% extends "base.html" %}
{% block content %}
<div class="row justify-content-center">
  <div class="col-md-6">
    <div class="card">
      <div class="card-header">
        <h4 class="mb-0">👤 ユーザー登録</h4>
      </div>
      <div class="card-body">
        <form method="POST">
          {{ form.hidden_tag() }}
          <p>ここに入力欄を追加します</p>
        </form>
      </div>
    </div>
  </div>
</div>
{% endblock %}
```

**確認方法**:
1. ブラウザの開発者ツール（F12）を開く
2. HTMLソースで`<input type="hidden"`が自動生成されているか確認
3. フォームタグが正しく配置されているかを確認

**よくあるエラー**: CSRF token missing
- 原因: `{{ form.hidden_tag() }}`の記述忘れ
- 解決: 必ずformタグ内の最初に記述する

---

### Step 6.4: 1つ目の入力欄（ユーザー名）追加（所要時間：8分）

**このステップで学ぶこと**: ユーザー名の入力欄をエラー表示付きで作成

**なぜ必要？**: まず1つの入力欄で仕組みを理解してから、他の欄を追加していきます。エラー表示も同時に実装して、ユーザーに親切な画面にします。

**コードの仕組み解説**:
- `{{ form.username.label(class="form-label") }}`: 「ユーザー名」というラベルを表示
- `{{ form.username(class="form-control") }}`: 入力欄（Bootstrapできれいにスタイル）
- `{% if form.username.errors %}`: エラーがある場合のみエラーを表示
- `text-danger`: Bootstrap の赤文字スタイル

```html
<!-- filepath: app/templates/user/register.html -->
{% extends "base.html" %}
{% block content %}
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
            {{ form.username.label(class="form-label") }}
            {{ form.username(class="form-control") }}
            {% if form.username.errors %}
            <div class="text-danger">
              {% for error in form.username.errors %}
              <small>{{ error }}</small>
              {% endfor %}
            </div>
            {% endif %}
          </div>
          
        </form>
      </div>
    </div>
  </div>
</div>
{% endblock %}
```

**確認方法**:
1. ページをリロード
2. 「ユーザー名」のラベルと入力欄が表示される
3. 入力欄に文字を入力できるか確認
4. 空欄で送信してエラーが表示されるか後で確認

---

### Step 6.5: 表示名の入力欄追加（所要時間：4分）

**このステップで学ぶこと**: 2つ目の入力欄（表示名）を追加

**なぜ必要？**: ユーザー名（ID）とは別に、画面に表示する名前を設定できるようにします。同じパターンなので、慣れるために追加します。

```html
<!-- filepath: app/templates/user/register.html -->
<!-- ...既存のコード... -->
          <div class="mb-3">
            {{ form.username.label(class="form-label") }}
            {{ form.username(class="form-control") }}
            {% if form.username.errors %}
            <div class="text-danger">
              {% for error in form.username.errors %}
              <small>{{ error }}</small>
              {% endfor %}
            </div>
            {% endif %}
          </div>
          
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
<!-- ...既存のコード... -->
```

**確認方法**:
1. ページリロードで2つの入力欄が表示される
2. 両方に入力できるか確認

---

### Step 6.6: メールアドレス入力欄追加（所要時間：4分）

**このステップで学ぶこと**: 3つ目の入力欄（メール）を追加

**なぜ必要？**: パスワード忘れ時の連絡先として必要。HTML5のメール形式チェックも働きます。

```html
<!-- filepath: app/templates/user/register.html -->
<!-- ...既存のname欄の後に追加... -->
          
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
```

**確認方法**:
1. 3つの入力欄が表示される
2. メール欄に「@」マークを含まない文字を入力すると、ブラウザが自動で警告を出すか確認

---

### Step 6.7: パスワード入力欄追加（所要時間：4分）

**このステップで学ぶこと**: 4つ目の入力欄（パスワード）を追加

**なぜ必要？**: ログインに使う秘密の文字列。入力時に●●●で表示されるようになります。

```html
<!-- filepath: app/templates/user/register.html -->
<!-- ...既存のemail欄の後に追加... -->
          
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
```

**確認方法**:
1. パスワード欄に入力すると文字が●で隠される
2. 6文字未満で送信するとエラーが表示される（後で確認）

---

### Step 6.8: パスワード確認欄追加（所要時間：4分）

**このステップで学ぶこと**: 5つ目の入力欄（パスワード確認）を追加

**なぜ必要？**: パスワード入力時のタイプミスを防ぐため。2回同じパスワードを入力してもらい、一致するかチェックします。

```html
<!-- filepath: app/templates/user/register.html -->
<!-- ...既存のpassword欄の後に追加... -->
          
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
```

**確認方法**:
1. 5つの入力欄が全て表示される
2. 2つのパスワード欄に異なる内容を入力して送信すると、エラーが出るか後で確認

---

### Step 6.9: 送信ボタン追加（所要時間：3分）

**このステップで学ぶこと**: フォームを送信するボタンを追加

**なぜ必要？**: 入力した情報をサーバーに送信するため。Bootstrap でスタイリングしてきれいなボタンにします。

**コードの仕組み解説**:
- `{{ form.submit(class="btn btn-primary") }}`: 送信ボタン（青色の Bootstrapスタイル）
- `d-grid`: ボタンを横幅いっぱいに表示

```html
<!-- filepath: app/templates/user/register.html -->
<!-- ...既存のpassword2欄の後に追加... -->
          
          <div class="d-grid">
            {{ form.submit(class="btn btn-primary") }}
          </div>
        </form>
```

**確認方法**:
1. 青色の「登録」ボタンが表示される
2. ボタンが横幅いっぱいに表示される
3. クリックするとフォームが送信される（エラーでもOK）

---

### Step 6.10: ログインリンク追加（所要時間：5分）

**このステップで学ぶこと**: 既存ユーザー向けのログインページへのリンクを追加

**なぜ必要？**: 既にアカウントを持っているユーザーが、間違って登録ページに来た場合の誘導リンクです。ユーザビリティ向上のため。

**コードの仕組み解説**:
- `card-footer`: カードの下部エリア
- `text-center`: 中央寄せ
- `text-muted`: グレー色のテキスト
- `{{ url_for('user.login') }}`: ログインページのURLを動的生成

```html
<!-- filepath: app/templates/user/register.html -->
<!-- ...既存の</form>の後、</div>の前に追加... -->
        </form>
      </div>
      <div class="card-footer text-center">
        <small class="text-muted">
          既にアカウントをお持ちですか？
          <a href="{{ url_for('user.login') }}">ログイン</a>
        </small>
      </div>
    </div>
<!-- ...既存のコード... -->
```

**確認方法**:
1. カード下部にグレーのテキストが表示される
2. 「ログイン」リンクをクリックするとログインページに移動する（まだ作成前なのでエラーでもOK）
3. 完成した登録フォームの全体を確認

**よくあるエラー**: BuildError: Could not build url for endpoint 'user.login'
- 原因: ログインルートがまだ作成されていない
- 解決: 前のPartでlogin関数を作成済みか確認

---

**Part 6完成！** 次はPart 7でベーステンプレートを作成します。

---

## Part 7: ログインテンプレートの作成（20分）

### Step 7.1: 基本的なログインページ作成（所要時間：8分）

**このステップで学ぶこと**: 登録ページをベースに、よりシンプルなログインページを作成

**なぜ必要？**: 登録したユーザーがアプリにアクセスするためのログインページです。登録ページより項目が少ないので簡単です。

**コードの仕組み解説**:
- 登録ページと基本構造は同じ
- 必要な項目はユーザー名とパスワードのみ
- 登録ページへの誘導リンクも追加

```html
<!-- filepath: app/templates/user/login.html -->
{% extends "base.html" %}
{% block content %}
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
            {{ form.username.label(class="form-label") }}
            {{ form.username(class="form-control") }}
            {% if form.username.errors %}
            <div class="text-danger">
              {% for error in form.username.errors %}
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
          
          <div class="d-grid">
            {{ form.submit(class="btn btn-primary") }}
          </div>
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

**確認方法**:
1. `/login`にアクセス
2. ユーザー名とパスワードの2項目のみ表示される
3. 「ユーザー登録」リンクで登録ページに移動できる

**よくあるエラー**: 同じエラーパターンは登録ページと同様

---

### Step 7.2: プロフィールページ作成（所要時間：12分）

**このステップで学ぶこと**: ログイン後にユーザー情報を表示するプロフィールページを作成

**なぜ必要？**: ログイン成功後の確認ページとして、また、ユーザーが自分の情報を確認できるページとして必要です。

**コードの仕組み解説**:
- `current_user`: 現在ログインしているユーザー情報
- `current_user.name`: そのユーザーの表示名
- フォームは使わず、情報表示のみ

```html
<!-- filepath: app/templates/user/profile.html -->
{% extends "base.html" %}
{% block content %}
<div class="row justify-content-center">
  <div class="col-md-8">
    <div class="card">
      <div class="card-header">
        <h4 class="mb-0">👤 プロフィール</h4>
      </div>
      <div class="card-body">
        <div class="row">
          <div class="col-md-4">
            <strong>ユーザー名:</strong>
          </div>
          <div class="col-md-8">
            {{ current_user.username }}
          </div>
        </div>
        <hr>
        <div class="row">
          <div class="col-md-4">
            <strong>表示名:</strong>
          </div>
          <div class="col-md-8">
            {{ current_user.name }}
          </div>
        </div>
        <hr>
        <div class="row">
          <div class="col-md-4">
            <strong>メールアドレス:</strong>
          </div>
          <div class="col-md-8">
            {{ current_user.email }}
          </div>
        </div>
        <hr>
        <div class="row">
          <div class="col-md-4">
            <strong>登録日:</strong>
          </div>
          <div class="col-md-8">
            {{ current_user.created_at.strftime('%Y年%m月%d日') if current_user.created_at else '不明' }}
          </div>
        </div>
      </div>
      <div class="card-footer">
        <a href="{{ url_for('main.home') }}" class="btn btn-secondary">ホームに戻る</a>
        <a href="{{ url_for('user.logout') }}" class="btn btn-outline-danger">ログアウト</a>
      </div>
    </div>
  </div>
</div>
{% endblock %}
```

**確認方法**:
1. ログイン後に`/profile`にアクセス
2. ログインユーザーの情報が表示される
3. ホームとログアウトボタンが動作する

**よくあるエラー**: AttributeError: 'AnonymousUserMixin' object has no attribute 'name'
- 原因: ログインしていない状態でプロフィールページにアクセス
- 解決: ルート関数に`@login_required`が設定されているか確認


### 🛠️ トラブルシューティング

| エラー種別 | エラーメッセージ | 原因 | 解決方法 |
|-----------|---------------|------|----------|
| **インポートエラー** | | | |
| ModuleNotFoundError | `No module named 'flask_wtf'` | ライブラリ未インストール | `pip install flask-wtf` |
| ImportError | `cannot import name 'LoginManager'` | Flask-Login未インストール | `pip install flask-login` |
| **フォームエラー** | | | |
| ValidationError | `Invalid email address` | メール形式が不正 | `@`を含む正しいメール形式に |
| ValidationError | `Passwords must match` | パスワード不一致 | 同じパスワードを2回入力 |
| **データベースエラー** | | | |
| IntegrityError | `UNIQUE constraint failed` | ユーザー名重複 | 別のユーザー名を使用 |
| OperationalError | `no such table: users` | テーブル未作成 | `python init_db.py`を実行 |
| **ルートエラー** | | | |
| 404 Not Found | ページが見つからない | ルート未登録 | Blueprint登録を確認 |
| 401 Unauthorized | 認証が必要 | ログインしていない | `/login`でログイン |
| **テンプレートエラー** | | | |
| TemplateNotFound | `template not found` | HTMLファイルがない | templates/フォルダを確認 |
| UndefinedError | `'form' is undefined` | 変数未渡し | render_templateの引数確認 |

---

## Part 8: サイト全体レイアウトの作成（40分）

### Step 8.1: HTML5基本構造作成（所要時間：5分）

**このステップで学ぶこと**: サイト全体の土台となるベースHTMLを作成

**なぜ必要？**: 各ページで共通して使える基本的なHTML構造を作ります。これがあることで、各ページで同じコードを繰り返す必要がなくなります。

**コードの仕組み解説**:
- `<!DOCTYPE html>`: この文書はHTML5ですとブラウザに告知
- `lang="ja"`: 日本語サイトであることを指定
- `meta charset="UTF-8"`: 日本語の文字を正しく表示しため
- `meta name="viewport"`: スマホでも美しく表示されるように設定

```html
<!-- filepath: app/templates/base.html -->
<!DOCTYPE html>
<html lang="ja">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>{% if title %}{{ title }}{% else %}TaskMaster Pro{% endif %}</title>
  </head>
  <body>
    <h1>TaskMaster Pro</h1>
    {% block content %}{% endblock %}
  </body>
</html>
```

**確認方法**:
1. 登録ページにアクセス
2. ページタイトルが「TaskMaster Pro」になっているか確認
3. 登録フォームの上に「TaskMaster Pro」のタイトルが表示される

---

### Step 8.2: Bootstrap CSSの読み込み（所要時間：5分）

**このステップで学ぶこと**: Bootstrapフレームワークを読み込んで美しいデザインにする

**なぜ必要？**: CSSを1から書くのは大変なので、Bootstrapという有名なデザインフレームワークを使います。これでプロっぽい外見になります。

**コードの仕組み解説**:
- CDN: Content Delivery Networkの略で、インターネットからBootstrapを読み込み
- `rel="stylesheet"`: スタイルシートであることを指定
- 自分でBootstrapをダウンロードする必要がない

日常例：コンビニのコピー機のようなもの
- CDN = コピー機のサービス
- Bootstrap = きれいなテンプレート集

```html
<!-- filepath: app/templates/base.html -->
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
  </head>
  <body>
    <div class="container">
      <h1 class="text-center mt-4">🚀 TaskMaster Pro</h1>
      {% block content %}{% endblock %}
    </div>
  </body>
</html>
```

**確認方法**:
1. ページをリロード
2. フォントやボタンのデザインがきれいになったか確認
3. タイトルが中央寄せで表示される

---

### Step 8.3: ナビゲーションバーの基本構造（所要時間：8分）

**このステップで学ぶこと**: サイト上部にナビゲーションメニューを作成

**なぜ必要？**: ユーザーがサイト内を移動しやすくするためのメニューです。ホームやログイン・ログアウトボタンを置きます。

**コードの仕組み解説**:
- `navbar`: Bootstrapのナビゲーションバー
- `navbar-dark bg-primary`: 青い背景のナビバー
- `navbar-brand`: サイト名やロゴ部分
- `container`: 中央寄せでコンテンツを配置

```html
<!-- filepath: app/templates/base.html -->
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
  </head>
  <body>
    <nav class="navbar navbar-expand-lg navbar-dark bg-primary">
      <div class="container">
        <a class="navbar-brand" href="{{ url_for('main.home') }}">
          🚀 TaskMaster Pro
        </a>
        <ul class="navbar-nav ms-auto">
          <li class="nav-item">
            <a class="nav-link" href="{{ url_for('main.home') }}">ホーム</a>
          </li>
        </ul>
      </div>
    </nav>

    <main class="container mt-4">
      {% block content %}{% endblock %}
    </main>
  </body>
</html>
```

**確認方法**:
1. ページ上部に青いナビバーが表示される
2. ロケットマークと「TaskMaster Pro」が左上に表示
3. 「ホーム」リンクが右上に表示
4. サイト名をクリックするとホームページに移動

---

### Step 8.4: ログイン状態に応じたメニュー（所要時間：12分）

**このステップで学ぶこと**: ログインしているかどうかでメニューを変える

**なぜ必要？**: ログイン前は「ログイン」「登録」ボタンを表示し、ログイン後は「ユーザー名」「ログアウト」ボタンを表示する必要があります。

**コードの仕組み解説**:
- `{% if current_user.is_authenticated %}`: ログインしている場合
- `{% else %}`: ログインしていない場合
- `{% endif %}`: if文の終わり
- `{{ current_user.name }}`: ログインユーザーの名前

日常例：コンビニのアプリのようなもの
- ログイン前 = 「新規登録」「ログイン」ボタン
- ログイン後 = 「田中さん」「ログアウト」ボタン

```html
<!-- filepath: app/templates/base.html -->
<!-- ...既存のナビバー部分を更新... -->
    <nav class="navbar navbar-expand-lg navbar-dark bg-primary">
      <div class="container">
        <a class="navbar-brand" href="{{ url_for('main.home') }}">
          🚀 TaskMaster Pro
        </a>
        <ul class="navbar-nav ms-auto">
          <li class="nav-item">
            <a class="nav-link" href="{{ url_for('main.home') }}">ホーム</a>
          </li>
          {% if current_user.is_authenticated %}
          <li class="nav-item">
            <a class="nav-link" href="{{ url_for('user.profile') }}">
              {{ current_user.name }}さん
            </a>
          </li>
          <li class="nav-item">
            <a class="nav-link" href="{{ url_for('user.logout') }}">
              ログアウト
            </a>
          </li>
          {% else %}
          <li class="nav-item">
            <a class="nav-link" href="{{ url_for('user.login') }}">
              ログイン
            </a>
          </li>
          <li class="nav-item">
            <a class="nav-link" href="{{ url_for('user.register') }}">登録</a>
          </li>
          {% endif %}
        </ul>
      </div>
    </nav>
<!-- ...既存のコード... -->
```

**確認方法**:
1. ログアウト状態でアクセス→「ログイン」「登録」ボタンが表示
2. ユーザー登録してログイン→「名前さん」「ログアウト」ボタンが表示
3. 各リンクが正しく動作する

---

### Step 8.5: フラッシュメッセージ表示（所要時間：7分）

**このステップで学ぶこと**: 成功メッセージやエラーメッセージを表示する機能を追加

**なぜ必要？**: ユーザーに「登録成功」「ログイン成功」などのメッセージを表示して、操作結果を分かりやすくします。

**コードの仕組み解説**:
- `get_flashed_messages()`: Flaskが保存しているメッセージを取得
- `with_categories=true`: メッセージの種類（success, dangerなど）も一緒に取得
- `alert-dismissible`: ×ボタンでメッセージを消せる
- `btn-close`: メッセージを閉じるボタン

```html
<!-- filepath: app/templates/base.html -->
<!-- ...既存の<main>タグ内の最初に追加... -->
    <main class="container mt-4">
      <!-- フラッシュメッセージの表示 -->
      {% with messages = get_flashed_messages(with_categories=true) %}
      {% if messages %}
        {% for category, message in messages %}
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
        {% endfor %}
      {% endif %}
      {% endwith %}
      
      {% block content %}{% endblock %}
    </main>
```

**確認方法**:
1. ユーザー登録を実行
2. 成功時に緑色のメッセージが表示される
3. ×ボタンでメッセージを消すことができる
4. エラー時に赤色のメッセージが表示される

---

### Step 8.6: JavaScript読み込みと完成（所要時間：3分）

**このステップで学ぶこと**: BootstrapのJavaScript機能（メッセージ閉じるなど）を有効化

**なぜ必要？**: フラッシュメッセージの×ボタンや、レスポンシブメニューのハンバーガーメニューなどが動作するようになります。

```html
<!-- filepath: app/templates/base.html -->
<!-- ...既存の</body>の前に追加... -->
    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
  </body>
</html>
```

**確認方法**:
1. フラッシュメッセージの×ボタンが動作する
2. スマホでアクセスしてメニューが正しく表示される
3. サイト全体のデザインが統一されている

**Part 8完成！** 次はPart 9でデータベース初期化を改善します。

---

## Part 9: データベースの準備（20分）

### Step 9.1: 初期化スクリプトの理解（所要時間：8分）

**このステップで学ぶこと**: データベースを初期化するスクリプトを作成し、各行の意味を理解する

**なぜ必要？**: Userモデルで定義したテーブルを実際のデータベースファイルに作成する必要があります。この作業を自動化するスクリプトを作ります。

**コードの仕組み解説**:
- `from app import create_app, db`: 作成したFlaskアプリとデータベースオブジェクトをインポート
- `app = create_app()`: アプリケーションを初期化
- `with app.app_context()`: Flaskアプリの環境を作って、その中でデータベース操作を実行
- `db.create_all()`: モデルからテーブルを作成

日常例：設計図を元に家を建てるようなもの
- Userモデル = 家の設計図
- db.create_all() = 設計図を元に実際の家を建設
- app_context = 建設現場の環境整備

```python
# filepath: init_db.py
from app import create_app, db

# Flaskアプリケーションを作成
app = create_app()

# アプリケーションコンテキスト内でデータベース操作を実行
with app.app_context():
    # Userモデルに基づいてテーブルを作成
    db.create_all()
    print("データベーステーブルを作成しました")
```

**確認方法**:
1. コードの各行の意味を理解
2. コメントを読んで処理の流れを把握
3. まだ実行はしない（次のStepで実行）

**よくあるエラー**: ImportError: cannot import name 'create_app'
- 原因: app/__init__.pyのcreate_app関数がまだ作成されていない
- 解決: 前のPartでcreate_app関数を作成済みか確認

---

### Step 9.2: スクリプト実行とテーブル確認（所要時間：7分）

**このステップで学ぶこと**: 作成したスクリプトを実行して、データベースファイルが作成されることを確認

**なぜ必要？**: スクリプトを作っただけではデータベースは作成されません。実際に実行して、テーブルが正しく作成されるか確認します。

**コードの仕組み解説**:
- `python init_db.py`: Pythonでスクリプトを実行
- 成功するとメッセージが表示される
- `site.db`ファイルがプロジェクトルートに作成される

**実行方法**:
```bash
# ターミナルで実行
python init_db.py
```

**確認方法**:
1. ターミナルで`python init_db.py`を実行
2. 「データベーステーブルを作成しました」メッセージが表示される
3. プロジェクトフォルダに`site.db`ファイルが作成される
4. ファイルサイズが0バイト以上であることを確認

**よくあるエラー**: sqlite3.OperationalError: table user already exists
- 原因: 既にテーブルが作成されている
- 解決: `site.db`ファイルを削除してから再実行

---

### Step 9.3: アプリ起動と完全動作テスト（所要時間：5分）

**このステップで学ぶこと**: サーバーを起動して、ユーザー登録からログインまでの全機能をテスト

**なぜ必要？**: これまで作成した全ての機能が連携して正しく動作するか、最終確認を行います。これがDay 2のゴールです。

**コードの仕組み解説**:
- `task run` または `python run.py`: サーバーを起動
- ブラウザで各ページをテスト
- ユーザー登録→ログイン→プロフィール確認→ログアウトの一連の流れを確認

**動作テスト手順**:

1. **サーバー起動**
   ```bash
   task run
   ```

2. **ユーザー登録テスト**
   - `http://localhost:5000/register`にアクセス
   - 全項目を入力して登録
   - 「登録が完了しました」メッセージを確認

3. **ログインテスト**
   - 登録したユーザー名とパスワードでログイン
   - 「お帰りなさい」メッセージを確認
   - ナビバーに「名前さん」と表示されることを確認

4. **プロフィールページテスト**
   - ナビバーの「名前さん」リンクをクリック
   - 登録した情報が正しく表示されることを確認

5. **ログアウトテスト**
   - 「ログアウト」ボタンをクリック
   - 「ログアウトしました」メッセージを確認
   - ナビバーが「ログイン」「登録」ボタンに戻ることを確認

**確認方法**:
1. 上記の5ステップが全て正常に動作する
2. エラーが発生しない
3. フラッシュメッセージが正しく表示される
4. ナビゲーションがスムーズに動作する

**よくあるエラー**: Internal Server Error
- 原因: 設定ファイルのimportエラーやテンプレートファイルの不備
- 解決: ターミナルのエラーメッセージを確認して原因を特定

**🎉 Day 2 完成！🎉**

お疑れ様でした！これでユーザー認証機能付きのWebアプリケーションが完成しました。明日からはいよいよタスク管理機能を実装していきます！

---

---

## 重要なポイント解説 💡

### 1. パスワードハッシュ化とは

**パスワードハッシュ化**は、パスワードを一方向暗号化して保存する重要なセキュリティ技術です。

- **元のパスワードは復元不可能**: ハッシュ化されたデータから元のパスワードを知ることはできません
- **毎回違う結果**: 同じパスワードでも毎回異なるハッシュ値が生成されます（ソルト付き）
- **安全性**: データベースが漏洩してもパスワードは守られます

日常例：印鑑のようなもの。印鑑から判子の文字は分からないが、照合はできる

### 2. Flask-Loginの役割

**Flask-Login**は、「今誰がログインしているか」を管理するライブラリです。

- **セッション管理**: ブラウザを閉じるまでログイン状態を維持
- **自動判定**: `current_user`で現在のユーザー情報を取得
- **アクセス制御**: `@login_required`で未ログインユーザーをブロック

日常例：入館証のようなもの。一度受付を通れば、館内では身分証明不要

### 3. フォームバリデーション

**バリデーション**は、入力データの妥当性をチェックする機能です。

- **必須チェック**: 空欄を許さない
- **形式チェック**: メールアドレス形式、パスワード長さなど
- **重複チェック**: 同じユーザー名やメールの登録を防ぐ
- **ユーザビリティ**: エラーメッセージで修正箇所を案内

日常例：申込用紙の記入チェック。不備があれば受付で修正を依頼

### 4. テンプレート継承

**テンプレート継承**は、共通レイアウトを効率的に使い回す仕組みです。

- **base.html**: サイト全体の基本構造
- **個別ページ**: `{% extends "base.html" %}`で基本構造を継承
- **カスタマイズ**: `{% block content %}`で必要な部分だけ変更

日常例：年賀状テンプレート。基本デザインは同じで、メッセージ部分だけ変更

---

## 今日の成果確認 ✅

### 完成した機能一覧
- ✅ ユーザー登録（バリデーション付き）
- ✅ ログイン・ログアウト
- ✅ プロフィール表示
- ✅ セキュアなパスワード保存
- ✅ レスポンシブなWebデザイン
- ✅ フラッシュメッセージ表示

### 動作確認手順

1. **データベース初期化**
   ```bash
   python init_db.py
   ```
   ※「データベーステーブルを作成しました」メッセージを確認

2. **サーバー起動**
   ```bash
   task run
   # または python run.py
   ```

3. **ブラウザでテスト**
   - ユーザー登録: `http://localhost:5000/register`
   - ログイン: `http://localhost:5000/login`
   - プロフィール: `http://localhost:5000/profile`

4. **機能テスト**
   - 新規ユーザー登録 → 成功メッセージ表示
   - 登録したアカウントでログイン → ナビメニュー変化
   - プロフィールページで情報確認
   - ログアウト → 元のメニューに戻る

---

## トラブルシューティング 🔧

### よくあるエラーと解決法

**1. ImportError: cannot import name 'create_app'**
- 原因: app/__init__.py の create_app 関数が未定義
- 解決: Part 5の内容を確認して関数を作成

**2. TemplateNotFound: base.html**
- 原因: base.html テンプレートが未作成
- 解決: Part 8の内容でbase.htmlを作成

**3. CSRF token missing**
- 原因: フォームに {{ form.hidden_tag() }} が未記入
- 解決: 全てのフォームの最初に追加

**4. Internal Server Error**
- 原因: 設定ミスやインポートエラー
- 解決: ターミナルのエラーメッセージを確認

### 困ったときの確認ポイント
1. 🔍 **ファイル保存**: 編集したファイルが保存されているか
2. 🔍 **インデント**: Pythonのインデント（スペース4つ）は正しいか
3. 🔍 **タイポ**: 変数名やファイル名に誤字はないか
4. 🔍 **パス**: ファイルパスは正しく指定されているか

---

## 次回予告：Day 3 🚀

明日はいよいよ**タスク管理機能**を実装します！

### 予定している機能
- ✨ タスク作成・編集・削除
- ✨ 優先度とステータス管理
- ✨ 期限設定と通知
- ✨ ユーザー専用タスク一覧

今日作ったユーザー認証機能があるおかげで、各ユーザーが自分専用のタスクを管理できるようになります。

---

### 🧠 理解度チェック（5分）

以下の質問に答えて、今日の学習内容を確認しましょう：

| 質問 | 回答欄 | 解答例 |
|------|--------|--------|
| パスワードを安全に保存する仕組みは？ | _____________ | ハッシュ化 |
| Flask-WTFで必須入力をチェックするバリデータは？ | _____________ | DataRequired() |
| ログイン状態を管理するFlask拡張は？ | _____________ | Flask-Login |
| テンプレートで基本レイアウトを継承する記述は？ | _____________ | {% extends "base.html" %} |
| ユーザー名の重複をチェックするメソッド名は？ | _____________ | validate_username |

### ✅ セルフチェックリスト

今日の学習で以下ができるようになったかチェック：
- [ ] Flask-WTFフォームクラスを定義できる
- [ ] バリデーション付きの入力欄を作成できる
- [ ] ユーザー登録機能を実装できる
- [ ] ログイン・ログアウト機能を実装できる
- [ ] パスワードのハッシュ化の仕組みを理解できた
- [ ] Flask-Loginの設定ができる
- [ ] テンプレート継承でHTMLを効率化できる
- [ ] Bootstrapで美しいUIを作成できる
- [ ] フラッシュメッセージでユーザビリティを向上できる
- [ ] 明日のタスク管理機能実装が楽しみになった

**実務レベル到達度**: 今日の内容で、基本的な会員制Webサイトが作れるレベルに到達しました！

**お疲れさまでした！** 🎉
しっかり休んで、明日もがんばりましょう！
