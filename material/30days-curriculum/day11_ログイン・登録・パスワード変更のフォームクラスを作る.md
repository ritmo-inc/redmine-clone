# Day 11: フォームクラスを作る（ログイン・登録・パスワード変更）

昨日は `User` クラスにパスワードを確かめるメソッドを足し、ログインの状態を覚える部品をアプリにつなぎました。ただしログインの画面はまだありません。画面を作る前に決めておくことがあります。ブラウザから何が届き、それをどう確かめるかです。

今日はその決まりを 3 つのクラスに書きます。ログイン・ユーザー登録・パスワード変更の 3 つです。画面は Day 12 と Day 13 で作ります。今日は `flask shell` の中でブラウザの送信をまねて、クラスが入力をどう判定するかを見ます。

## 今日のゴール

Day 11 を終えると `app/forms/user.py` にフォームクラスが 3 つできます。`flask shell` でブラウザの送信をまねて、正しい入力なら `True`、間違った入力なら欄ごとのエラーの文が返ることを確かめられるようになります。

![登録のフォームが 4 つの欄のエラーを返した結果](./screenshots/day11/flask-shell.png)

- [ ] `app/forms/user.py` にログイン・登録・パスワード変更のフォームクラスを書く
- [ ] `flask shell` で送信をまねて、`request.form` に入った値とフォームの判定の結果を見る
- [ ] `flask run --debug` でトップページが今までどおり出ることを確かめる
- [ ] 今日の変更を commit にする

## なぜこれをやるのか

ブラウザの入力欄からは、どんな値でも届きます。空のメールアドレスも、`@` の無い `taro` も、3 文字のパスワードも届きます。登録の画面なら、もう使われている名前も届きます。届いた値をそのまま表に入れると、ログインできないユーザーや同じ名前のユーザーができてしまいます。

だから値を表へ入れる前に確かめます。画面ごとに確かめる処理を書けば、「メールアドレスの形か」の確かめがログインと登録の 2 か所で要ります。そこで「どんな欄があり、それぞれが何を満たせばよいか」をクラスに 1 回だけ書きます。このクラスをフォームクラスと呼びます。

```mermaid
flowchart LR
    A["ブラウザの入力欄"] -->|POST で送る| B["request.form<br>（届いた値の一覧）"]
    B --> C["フォームクラス<br>LoginForm など"]
    C -->|全部の欄が決まりを満たす| D["True<br>表に入れてよい"]
    C -->|満たさない欄がある| E["False と<br>欄ごとのエラーの文"]
```

今日作って試すのは B から E です。A の画面は Day 12 で作ります。

### 新しく学ぶ概念

| 概念 | 読み方 | 役割 | 例え |
|------|--------|------|------|
| HTML のフォーム | エイチティーエムエル・フォーム | `<form>` の中の入力欄（`<input>`・`<select>`・`<textarea>`）に打った値を、ボタンを押したときにまとめてサーバーへ送る。値には入力欄の `name` 属性の名前が付く | 役所の申込書。「氏名」「住所」の欄に書いて窓口に出すと、欄の名前と書いた中身が組になって届く |
| `request` | リクエスト | ブラウザから届いた 1 回分のリクエスト（Day 3 で見たブラウザからの頼み。店に届く 1 回分の注文にあたる）を、Flask が Python で読める形にしたもの。`request.form` に送られてきた入力、`request.args` に URL の `?` の後ろの値が入る | 窓口で受け取った申込書そのもの |
| Flask-WTF のフォームクラス | フラスク・ダブリューティーエフ | 欄の名前・欄の種類・欄が満たす決まり（バリデータ）をクラスに書く。`validate()` で全部の欄をまとめて確かめ、だめな欄の理由を `errors` に並べる | 申込書の点検表。窓口の人は表に沿って全部の欄を見て、書き直しが要る欄に付箋を貼る |

## 実装ステップ一覧

| ステップ | 作業内容 | 所要時間 |
|---------|---------|---------|
| Step 1 | 3 つのフォームクラスを書く | 38分 |
| Step 2 | flask shell で送信をまねて、フォームの判定の結果とエラーを見る | 15分 |
| Step 3 | flask run で画面を開いて確かめる | 10分 |
| Step 4 | git add と git commit でこの Day の終わりを残す | 3分 |

**合計時間**: 約 66 分です。

表の分は手を動かす時間です。今日は写すコードが 86 行あり、説明を読む時間も長くなります。エラーを直す時間と合わせて 40 分ほどを足してください。全部で約 106 分です。

### Step 1: 3つのフォームクラスを書く（38分）

`app/forms/user.py` を作り、ログイン・登録・パスワード変更の 3 つのフォームの欄と決まりを書きます。3 つの画面は Day 12 と Day 13 で作り、どの画面も今日のクラスを読み込んで使います。

#### ファイルを作る場所

VS Code の左の一覧で `app` を右クリックし、`New Folder...` を選んで `forms` と打ちます。次に `forms` を右クリックし、`New File...` を選んで `user.py` と打ちます。

```text
redmine-clone/
├── app/
│   ├── __init__.py
│   ├── forms/          ← 今作る
│   │   └── user.py     ← 今作る
│   ├── models/
│   ├── routes/
│   └── templates/
├── config.py
└── pyproject.toml など
```

`forms` フォルダには `__init__.py` を作りません。`app/routes` と同じく、`__init__.py` の無いフォルダも `import` で読み込めます。ファイルの名前の `user` は、ユーザーにかかわるフォームをまとめる置き場という意味です。プロジェクトとタスクのフォームは、後の Day で別のファイルに書きます。

#### 1 つ目のブロック: 読み込む部品とログインのフォーム

作った `user.py` に次の内容を書きます。1 行目の `# filepath:` の行は打ちません。

```python
# filepath: app/forms/user.py
from flask_wtf import FlaskForm
from wtforms import BooleanField, EmailField, PasswordField, StringField, SubmitField
from wtforms.validators import (
    DataRequired,
    Email,
    EqualTo,
    Length,
    ValidationError,
)

from app import db
from app.models.user import User


class LoginForm(FlaskForm):

    email = EmailField("メールアドレス", validators=[DataRequired(), Email()])
    password = PasswordField("パスワード", validators=[DataRequired()])
    remember = BooleanField("ログインを記憶する")
```

書いたら Ctrl+S（macOS は Command+S）で保存します。`class LoginForm(FlaskForm):` の下は空行を 1 行あけてから欄を書きます。

先頭の 12 行は部品の読み込みです。Flask-WTF は Day 3 の `poetry install` で入っています。WTForms（ダブリューティーフォームズ）は Flask-WTF が中で使っている部品で、欄の種類と決まりはこちらの名前で読み込みます。

| 読み込むもの | 何に使うか |
|-------------|-----------|
| `FlaskForm` | フォームクラスの親クラス |
| `BooleanField`・`EmailField`・`PasswordField`・`StringField`・`SubmitField` | 欄の種類。チェックボックス・メールアドレス・パスワード・ふつうの文字・送信ボタン |
| `DataRequired`・`Email`・`EqualTo`・`Length` | 欄の値が満たす決まり（バリデータ） |
| `ValidationError` | 自分で書いた決まりを満たさないときに起こすエラー |
| `db`・`User` | 登録のフォームで、同じ名前のユーザーが表にいないかを探す |

`from wtforms.validators import (` の行は、読み込む名前が多いので `(` と `)` で囲み、1 行に 1 つずつ並べた形です。`EqualTo`・`ValidationError`・`db` などは、この Step の後半のブロックで使います。VS Code はまだ使っていない名前を薄い色で出すことがありますが、そのまま進みます。

#### クラスの中の 1 行が入力欄 1 つになる

`class LoginForm(FlaskForm):` の括弧の中の `FlaskForm` は親クラスです。括弧の中にクラスを書くと、そのクラスの属性とメソッドを引き継いだクラスになります。これを継承と呼びます。`LoginForm` は自分では 3 行しか書いていません。それでも、届いた値を欄に入れる処理と、全部の欄を確かめる `validate()` を `FlaskForm` から引き継いで持っています。

`email` の行を部分に分けて読みます。

| 部分 | 意味 |
|------|------|
| `email =` | 欄の名前。HTML の入力欄の `name="email"` になり、届いた値もこの名前で探す |
| `EmailField` | 欄の種類。メールアドレスを打つ欄になる |
| `"メールアドレス"` | 画面で欄の横に出す見出し（ラベル） |
| `validators=[…]` | この欄が満たす決まりのリスト。左から順に確かめる |
| `DataRequired()` | 空ではないこと。空ならここで止まり、右の決まりは確かめない |
| `Email()` | `taro@example.com` のようなメールアドレスの形であること |

`password` の欄は `PasswordField` です。画面では打った文字が `●` で隠れます。`remember` は `BooleanField`（チェックボックス）で、`validators` がありません。決まりの無い欄は、チェックの有無にかかわらず通ります。ログインのフォームには送信ボタンの欄を書いていません。ログインのボタンは Day 12 の画面のテンプレートに直接書きます。

#### 2 つ目のブロック: 登録のフォームの前半

ログインのフォームの下に、登録のフォームを足します。

```python
# filepath: app/forms/user.py
# ◆ LoginForm の後に追加
class RegistrationForm(FlaskForm):

    name = StringField(
        "ユーザー名",
        # 検証の前に前後の空白を落とす。保存する値と同じ値で長さと重複を見るため
        filters=[lambda value: (value or "").strip()],
        validators=[DataRequired(), Length(min=2, max=50)],
        render_kw={"placeholder": "ユーザー名を入力"},
    )
    email = StringField(
        "メールアドレス",
        # 小文字にすると長くなる文字もあるので、小文字にしてから長さを数える
        filters=[lambda value: (value or "").strip().lower()],
        validators=[DataRequired(), Email(), Length(max=120)],
        render_kw={"placeholder": "メールアドレスを入力"},
    )
```

`# ◆ LoginForm の後に追加` は「`LoginForm` のクラスの最後の行の下に足す」という印で、打ちません。`remember = …` の行と `class RegistrationForm` の行の間は空行を 2 行にします。`class` の行の下は、ログインのフォームと同じく空行を 1 行あけます。

1 つの欄の行が長くなったので、`StringField(` の括弧の中を 1 行に 1 つずつ並べました。括弧が閉じるまでは改行しても 1 行の続きとして読まれます。

| 新しく出たもの | 意味 |
|---------------|------|
| `Length(min=2, max=50)` | 2 文字以上 50 文字以下であること |
| `Length(max=120)` | 120 文字以下であること。`min=` を書かなければ、下の限りは決めない |
| `filters=[…]` | 届いた値を、決まりで確かめる前に作り直す処理の並び。作り直した値が `form.name.data` に入る |
| `lambda value: …` | 名前を付けない小さな関数。`value` を受け取り、`:` の右の式の結果を返す |
| `(value or "")` | 欄が送られてこなかったとき `value` は `None` になる。そのときは空の文字に代える |
| `render_kw={"placeholder": "…"}` | 画面の入力欄に HTML の属性を足す。`placeholder` は空の欄に薄く出る見本の文字 |

登録のフォームのメールアドレスは `EmailField` ではなく `StringField` です。2 つの違いは、画面の入力欄の `type` だけです。`EmailField` は `type="email"` になり、ブラウザが送る前に形を確かめます。ただしブラウザの確かめは、送る人が外すこともできます。だからどちらの欄にも `Email()` を付け、サーバーの側でも必ず確かめます。

メールアドレスの `Length(max=120)` は、Day 8 の `User` の `email` 列が `db.String(120)` だからです。形の合った長いメールアドレスは `Email()` を通ります。そのまま表に入れると列の長さを超えます。公開に使うデータベース（Day 12 で準備する PostgreSQL）は、保存の時点でエラーを出します。フォームで 120 文字を超える値を断っておけば、表へ入れる前に、どの欄が長すぎたかを画面で知らせられます。

`filters` を付けるのは、確かめる値と表に入れる値を同じにするためです。Day 13 の登録の処理は、名前の前後の空白を落とし、メールアドレスを小文字にしてから表に入れます。`filters` が無いと、`Taro ` と最後に空白を付けた名前は、表にいる `Taro` と別の名前として重複の確かめを通ります。保存するときに空白が落ちて同じ名前になり、表の「同じ名前は 1 人だけ」の決まりに当たって 500 のエラーになります。メールアドレスの `İ` のように、小文字にすると 2 文字に増える文字もあります。小文字にしてから長さを数えれば、120 文字を超える値を画面で断れます。

#### 3 つ目のブロック: パスワード・確認用のパスワード・送信ボタン

`email` の欄の下に 3 つの欄を足します。

```python
# filepath: app/forms/user.py
# ◆ RegistrationForm.email の後に追加
    password = PasswordField(
        "パスワード",
        validators=[
            DataRequired(),
            Length(min=8, message="パスワードは最低8文字以上必要です"),
        ],
        render_kw={"placeholder": "パスワードを入力"},
    )
    password_confirm = PasswordField(
        "パスワードを確認",
        validators=[
            DataRequired(),
            EqualTo("password", message="パスワードが一致しません"),
        ],
        render_kw={"placeholder": "パスワードを再入力"},
    )
    submit = SubmitField("登録")
```

`# ◆ RegistrationForm.email の後に追加` は「`RegistrationForm` の中の `email` の欄の下に足す」という印です。`クラス名.欄の名前` でクラスの中の 1 つの欄を指します。`email` の欄の最後の `)` のすぐ下に、空行をあけずに `password` の行を書きます。

`message="…"` は、決まりを満たさないときのエラーの文です。書かなければ `Field must be at least 8 characters long.` のような英語の文になります。

`EqualTo("password", …)` は「`password` という名前の欄と同じ値であること」という決まりです。打ち間違えたパスワードで登録すると、本人も次からログインできません。同じものを 2 回打たせて、食い違えば登録させないようにします。`"password"` は欄の名前を文字で書いたもので、上の `password = …` の名前と 1 字でも違えば比べる相手が見つかりません。

`SubmitField("登録")` は送信ボタンの欄です。`"登録"` がボタンの文字になります。

#### 4 つ目のブロック: 使われている名前とメールアドレスを断る

最後に、同じ名前やメールアドレスのユーザーがすでに表にいないかを確かめるメソッドを 2 つ足します。

```python
# filepath: app/forms/user.py
# ◆ RegistrationForm を置き換え
    # ...
    submit = SubmitField("登録")

    def validate_email(self, email: StringField) -> None:
        if email.data:
            user = db.session.execute(
                db.select(User).filter_by(email=email.data.strip().lower())
            ).scalar_one_or_none()
            if user:
                raise ValidationError("このメールアドレスは既に登録されています。")

    def validate_name(self, name: StringField) -> None:
        if name.data:
            user = db.session.execute(
                db.select(User).filter_by(name=name.data)
            ).scalar_one_or_none()
            if user:
                raise ValidationError("このユーザー名は既に使用されています。")
```

`# ◆ RegistrationForm を置き換え` と省略記号 `# ...` は Day 7 と同じ使い方で、どちらも打ちません。`# ...` は `class RegistrationForm` の行から `password_confirm` の欄の最後の `)` までを今のまま残す印です。`submit = …` は今あるファイルの行で、足す場所の目印です。その下に空行を 1 行入れ、`def validate_email` から最後の行までを足します。

ここで使っている探し方は Day 9 の `flask shell` で試した形と同じです。`db.select(User).filter_by(…)` で条件を組み立て、`scalar_one_or_none()` で 1 人か `None` を受け取ります。

`validate_email` と `validate_name` は、どこからも呼んでいません。WTForms には「`validate_` の後ろに欄の名前を付けたメソッドは、`validate()` が自動で呼ぶ」という決まりがあります。呼ばれるときは、引数にその欄が渡されます。

```mermaid
flowchart LR
    A["form.validate()"] --> B["欄ごとに validators<br>DataRequired・Email など"]
    B --> C["validate_email(email)<br>validate_name(name)"]
    C -->|ValidationError を起こした| D["その欄の errors に<br>文を入れる"]
    C -->|何も起こさなかった| E["その欄は通る"]
```

`raise ValidationError("…")` の `raise` は、エラーをわざと起こす Python の書き方です。このエラーはアプリを止めません。`validate()` が受け取り、エラーの文をその欄の `errors` に入れます。

`if email.data:` は、空の欄なら表を探さずに抜けるための行です。空の欄は `DataRequired()` が先に断っています。`email.data.strip().lower()` は、前後の空白を取って小文字にしてから探す書き方です。`Taro@Example.com` と打っても、表の `taro@example.com` が見つかります。

#### 5 つ目のブロック: パスワード変更のフォーム

登録のフォームの下に、パスワード変更のフォームを足します。

```python
# filepath: app/forms/user.py
# ◆ RegistrationForm の後に追加
class PasswordChangeForm(FlaskForm):

    current_password = PasswordField("現在のパスワード", validators=[DataRequired()])
    new_password = PasswordField(
        "新しいパスワード",
        validators=[
            DataRequired(),
            Length(min=8, message="パスワードは8文字以上で設定してください"),
        ],
    )
    new_password_confirm = PasswordField(
        "新しいパスワード（確認）",
        validators=[
            DataRequired(),
            EqualTo("new_password", message="パスワードが一致しません"),
        ],
    )
    submit = SubmitField("パスワードを変更")
```

`validate_name` の最後の行と `class PasswordChangeForm` の行の間は空行を 2 行にします。

欄は 3 つです。新しいパスワードの 2 つの欄は、登録のフォームと同じ決まり（8 文字以上・2 回打って一致）です。`current_password` には空でないことしか決まりがありません。今のパスワードが合っているかは、ログインしている本人のパスワードと比べないと分からないからです。その比べ方は昨日の `check_password_hash` で、パスワード変更の画面の処理の中に書きます（Day 13）。

#### できあがったファイル

5 つのブロックを書き終えると、ファイルは次の並びになります。

```mermaid
flowchart TB
    I["import の並び（1〜12 行目）"] --> L["LoginForm<br>email・password・remember"]
    L --> R["RegistrationForm<br>name・email・password・password_confirm・submit<br>validate_email・validate_name"]
    R --> P["PasswordChangeForm<br>current_password・new_password・new_password_confirm・submit"]
```

VS Code の右下に `Ln 86` と出る位置が最後の行です。最後の行の下に空行が 1 行あっても構いません。

#### 確認方法

`redmine-clone` の中で `flask shell` を開き、3 つのクラスを読み込みます。

```text
poetry run flask shell
```

```text
>>> from app.forms.user import LoginForm, RegistrationForm, PasswordChangeForm
>>> LoginForm.remember
<UnboundField(BooleanField, ('ログインを記憶する',), {})>
>>> PasswordChangeForm.submit
<UnboundField(SubmitField, ('パスワードを変更',), {})>
```

1 行目の `import` が何も出さずに終われば、ファイルは Python として読めています。`UnboundField`（まだどの送信にも結び付いていない欄）は、クラスに書いた欄の設計図の状態です。`LoginForm()` のようにフォームを作ったときに、届いた値と結び付いた本物の欄になります。それを次の Step で見ます。確かめたら `exit()` で閉じます。

#### 確認ポイント

- `from app.forms.user import LoginForm, RegistrationForm, PasswordChangeForm` がエラーを出さない
- `PasswordChangeForm.submit` が `<UnboundField(SubmitField, ('パスワードを変更',), {})>` を返す

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `ImportError: cannot import name 'PasswordChangeForm' from 'app.forms.user'` | 5 つ目のブロックを書いていないか、クラスの名前を打ち間違えた | 5 つ目のブロックの `class PasswordChangeForm(FlaskForm):` の行と見比べる |
| `ImportError: cannot import name 'FlaskFrom' from 'flask_wtf'` | `FlaskForm` の綴りが違う（`Form` を `From` と打つ間違いが多い） | 1 行目を `from flask_wtf import FlaskForm` に直す |
| `IndentationError: unexpected indent` | 欄の行の先頭の空白が 4 つではない | 欄の行の先頭を空白 4 つにそろえる |
| `ModuleNotFoundError: No module named 'app.forms'` | `forms` フォルダを `app` の外に作ったか、名前が `form` になっている | `app` の中に `forms` の名前で作り直し、`user.py` を中へ移す |

### Step 2: flask shell で送信をまねて、フォームの判定の結果とエラーを見る（15分）

ブラウザからの送信をまねて、Step 1 のクラスが入力をどう判定するかを見ます。画面はまだ無いので、`flask shell` の中に「ブラウザからリクエストが 1 回届いている最中」の状態を作って試します。この Step ではファイルを変えません。

#### 送信を待つ状態を作り、入力欄の HTML を見る

`redmine-clone` の中で `poetry run flask shell` を打ち、`>>>` の後ろを 1 行ずつ打ちます。

```text
>>> from app.forms.user import LoginForm, RegistrationForm
>>> ctx = app.test_request_context()
>>> ctx.push()
>>> form = LoginForm()
>>> form.email()
Markup('<input id="email" name="email" required type="email" value="">')
>>> form.email.label()
Markup('<label for="email">メールアドレス</label>')
>>> form.password()
Markup('<input id="password" name="password" required type="password" value="">')
>>> form.remember()
Markup('<input id="remember" name="remember" type="checkbox" value="y">')
>>> ctx.pop()
```

`app.test_request_context()` は、ブラウザからリクエストが届いている最中の状態（リクエストコンテキスト）を作ります。`ctx.push()` でその状態に入り、`ctx.pop()` で抜けます。フォームクラスは作られるときに「今届いているリクエスト」から値を読むので、この状態の中でしか作れません。

`form.email()` は、`email` の欄を HTML の入力欄の形の文字にして返します。`Markup(…)` は「HTML としてそのまま画面に出してよい文字」という印です。画面のテンプレートに `{{ form.email() }}` と書くと、この `<input …>` が画面に出ます。ログインの画面のテンプレートは Day 12 で書きます。

| 出てきた属性 | どこから来たか |
|-------------|---------------|
| `name="email"` | クラスに書いた欄の名前 `email =` |
| `type="email"` | 欄の種類 `EmailField`。`PasswordField` は `type="password"` |
| `required` | `DataRequired()`。ブラウザは空のまま送らせない |
| `<label for="email">メールアドレス</label>` | クラスに書いた見出し `"メールアドレス"` |

ここで出た部品を `<form>` で囲むと、ログインの画面の入力部分になります。次の HTML は読むだけで、打ちません。

```text
<form method="post">
  <label for="email">メールアドレス</label>
  <input id="email" name="email" required type="email" value="">
  <input id="password" name="password" required type="password" value="">
  <button type="submit">ログイン</button>
</form>
```

`method="post"` は、ボタンを押したときに POST で送るという意味です。ブラウザは `name` 属性の名前と打った値を組にして送ります。`name` の付いていない入力欄の値は送られません。クラスの欄の名前がそのまま `name` 属性になるので、送る側と受け取る側の名前が食い違うことはありません。

#### POST で届いた値をフォームに読ませる

次は、メールアドレスとパスワードを打ってボタンを押したときのリクエストをまねます。

```text
>>> data = {"email": "taro@example.com", "password": "secret"}
>>> ctx = app.test_request_context(method="POST", data=data)
>>> ctx.push()
>>> from flask import request
>>> request.method
'POST'
>>> request.form
ImmutableMultiDict([('email', 'taro@example.com'), ('password', 'secret')])
>>> request.form["email"]
'taro@example.com'
>>> form = LoginForm()
>>> form.validate()
False
>>> form.errors
{'csrf_token': ['The CSRF token is missing.']}
```

`method="POST", data=data` で「POST で、この値が送られてきた」リクエストを作りました。`request` は、今届いているリクエストの中身を読むための名前です。`request.form` に送られてきた入力の一覧が入っています。`ImmutableMultiDict`（書き換えられない辞書の一種）も、ふつうの辞書と同じく `["email"]` で値を取り出せます。

値はそろっているのに `validate()` は `False` でした。`csrf_token`（合言葉の見えない欄）が無いと断られています。CSRF（シーサーフ）は、別のサイトの画面から勝手にフォームを送らせる攻撃の名前です。`FlaskForm` は、自分のアプリの画面から送られたことを示す合言葉を、どのフォームにも自動で足します。合言葉は画面を開いたときに作られるので、画面を通っていない今のリクエストには入っていません。合言葉がどう攻撃を防ぐのかは、画面を作る Day 12 で扱います。

`flask shell` で試すときだけ、`meta={"csrf": False}` を渡して合言葉の確かめを外します。

```text
>>> form = LoginForm(meta={"csrf": False})
>>> form.email.data
'taro@example.com'
>>> form.remember.data
False
>>> form.validate_on_submit()
True
>>> ctx.pop()
```

`form.email.data` に、`request.form` の `email` の値が入りました。フォームは `request.form` から、自分の欄の名前と同じ名前の値を拾います。`remember` は送られていないので `False` です。チェックボックスはチェックを外したまま送ると、値そのものが届きません。

`validate_on_submit()` は、リクエストが POST のときだけ `validate()` を呼んで結果を返します。GET（画面を開いただけ）なら確かめずに `False` を返します。Day 12 からのビュー関数はこちらを使います。1 つの関数で「画面を開いた」と「ボタンを押した」の両方を受け、ボタンを押したときだけ中身を確かめられるからです。

#### 間違った入力を送る

`@` の無いメールアドレスと空のパスワードを送ります。

```text
>>> data = {"email": "taro", "password": ""}
>>> ctx = app.test_request_context(method="POST", data=data)
>>> ctx.push()
>>> form = LoginForm(meta={"csrf": False})
>>> form.validate_on_submit()
False
>>> form.errors
{'email': ['Invalid email address.'], 'password': ['This field is required.']}
>>> form.email()
Markup('<input id="email" name="email" required type="email" value="taro">')
>>> ctx.pop()
```

`form.errors` は、欄の名前ごとにエラーの文のリストを並べた辞書です。`email` は `Email()` に、`password` は `DataRequired()` に断られました。`message=` を書いていない決まりなので、文は英語です。

最後の `form.email()` の `value="taro"` に注目します。エラーで画面を出し直すとき、打った値が入力欄に残ります。利用者は全部を打ち直さずに、間違えた欄だけを直せます。

```mermaid
sequenceDiagram
    participant B as ブラウザ
    participant F as LoginForm
    B->>F: POST email=taro, password=（空）
    F->>F: validate_on_submit()
    F-->>B: False と form.errors<br>打った taro は欄に残す
    B->>F: 直して POST し直す
    F-->>B: True
```

#### 登録のフォームで、表を探す決まりを確かめる

同じ `flask shell` で続けます。先に `taro` を表に入れておき、同じ名前で登録を試みます。パスワードもわざと短く、確認用と食い違うように打ちます。`data = {` の行は途中で Enter を押すと `...` が出ます。続きを打って Enter を押します。

```text
>>> taro = User(name="taro", email="taro@example.com")
>>> taro.set_password("password123")
>>> db.session.add(taro)
>>> db.session.commit()
>>> data = {"name": "taro", "email": "Taro@Example.com",
...         "password": "abc", "password_confirm": "abd"}
>>> ctx = app.test_request_context(method="POST", data=data)
>>> ctx.push()
>>> form = RegistrationForm(meta={"csrf": False})
>>> form.validate_on_submit()
False
>>> form.errors
{'name': ['このユーザー名は既に使用されています。'], 'email': ['このメールアドレスは既に登録されています。'], 'password': ['パスワードは最低8文字以上必要です'], 'password_confirm': ['パスワードが一致しません']}
>>> ctx.pop()
>>> db.session.delete(taro)
>>> db.session.commit()
```

`set_password` は、昨日 `User` に足したメソッドです。パスワードを戻せない形に変えて `password_hash` に入れます。

4 つの欄が、それぞれ別の決まりで断られました。

| 欄 | 断った決まり |
|----|-------------|
| `name` | `validate_name` が表で `taro` を見つけた |
| `email` | `validate_email` が小文字に直した `taro@example.com` を表で見つけた |
| `password` | `Length(min=8, …)`。`abc` は 3 文字 |
| `password_confirm` | `EqualTo("password", …)`。`abc` と `abd` が違う |

1 つの欄が断られても、`validate()` は残りの欄も全部確かめます。利用者は 1 回の送信で、直す欄を全部知ることができます。最後の 2 行で `taro` を消し、表を空に戻しました。

#### URL の ? の後ろの値を読む

`request` には `request.form` のほかに `request.args` があります。`http://127.0.0.1:5000/?page=2` の `?` の後ろ（クエリ文字列）の値が入ります。後の Day のタスクの一覧では、絞り込みの条件をここから読みます。

```text
>>> ctx = app.test_request_context("/?page=2&status=open&status=done&project=abc")
>>> ctx.push()
>>> request.method
'GET'
>>> request.args
ImmutableMultiDict([('page', '2'), ('status', 'open'), ('status', 'done'), ('project', 'abc')])
>>> request.args.get("page")
'2'
>>> request.args.get("page", type=int)
2
>>> print(request.args.get("project", type=int))
None
>>> request.args.get("status")
'open'
>>> request.args.getlist("status")
['open', 'done']
>>> LoginForm(meta={"csrf": False}).validate_on_submit()
False
>>> ctx.pop()
```

確かめたら `exit()` で閉じます。

| 書き方 | 返すもの |
|--------|---------|
| `request.args.get("page")` | 文字の `'2'`。URL から届く値は全部文字 |
| `request.args.get("page", type=int)` | 数の `2`。`int` に変えられない `abc` なら、エラーにせず `None` |
| `request.args.getlist("status")` | 同じ名前で複数届いた値の全部のリスト。`get` は最初の 1 つだけ |

`type=int` を付けると、数でない値が届いてもアプリが止まりません。URL は誰でも書き換えられるので、`?page=abc` のような値も届くからです。`request.form.get` にも同じ `type=int` と `getlist` があります。

最後の `validate_on_submit()` は、GET のリクエストなので確かめずに `False` を返しました。

フォームクラスには、決まった選択肢から選ぶ欄（`SelectField`）もあります。選択肢は `choices` に並べ、届いた文字を数に直すときは `coerce=int` を付けます。`request.args.get` の `type=int` と同じ役目です。プロジェクトのフォームを書く Day 15 で使います。

#### 確認ポイント

- `form.email()` が `name="email"` の入った `<input …>` を返す
- `meta={"csrf": False}` を付けたログインのフォームが、正しい値で `True` を返す
- 登録のフォームの `form.errors` に `name`・`email`・`password`・`password_confirm` の 4 つが並ぶ
- `request.args.get("page", type=int)` が `2`、`request.args.getlist("status")` が `['open', 'done']` を返す

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `RuntimeError: Working outside of request context.` | `ctx.push()` を打つ前に `LoginForm()` を打った | `ctx.push()` を打ってからフォームを作る |
| `NameError: name 'request' is not defined` | `from flask import request` を打っていない | その行を打ってから続ける |
| `ModuleNotFoundError: No module named 'app.forms.users'` | `import` の行の `user` を `users` と打った | `from app.forms.user import …` に直す |
| `TypeError: Field.__init__() got an unexpected keyword argument 'validator'. Did you mean 'validators'?` | Step 1 のコードで `validators=` の `s` が抜けている | `exit()` で閉じ、`user.py` の `validator=` を `validators=` に直して保存し、`flask shell` を開き直す |
| `form.errors` に `["Invalid field name 'pasword'."]` が出る | `EqualTo("password", …)` の欄の名前を打ち間違えた | `user.py` を直して保存し、`flask shell` を開き直す |
| `form.errors` が `{'csrf_token': ['The CSRF token is missing.']}` だけになる | `meta={"csrf": False}` を付け忘れた | `LoginForm(meta={"csrf": False})` で作り直す |
| `sqlalchemy.exc.IntegrityError` で始まる文（`db.session.commit()` のとき） | 前に試した `taro` が表に残っている | `db.session.rollback()` を打ち、`taro` を入れる 4 行を飛ばして `data = {` から続ける。最後の `db.session.delete(taro)` の前に `taro = db.session.execute(db.select(User).filter_by(name="taro")).scalar_one()` を打つ。`scalar_one()` は 1 件ならその `User` を返し、0 件ならエラーにする（`scalar_one_or_none()` は 0 件で `None`） |

### Step 3: flask run で画面を開いて確かめる（10分）

アプリを起動し、トップページが今までどおり出ることを確かめます。今日のファイルは、まだどの画面からも読み込まれていません。`create_app` も `app/forms/user.py` を読まないので、`user.py` に打ち間違いがあっても起動は止まりません。打ち間違いを見つけるのは Step 1 と Step 2 の `flask shell` の役目でした。この Step では、今日の作業でほかのファイルを壊していないことを本物の画面で見ます。

```text
poetry run flask run --debug
```

```text
 * Serving Flask app 'app'
 * Debug mode: on
WARNING: This is a development server. Do not use it in a production deployment. Use a production WSGI server instead.
 * Running on http://127.0.0.1:5000
Press CTRL+C to quit
 * Restarting with stat
 * Debugger is active!
 * Debugger PIN: 653-654-176
```

Chrome か Edge で `http://127.0.0.1:5000/` を開きます。見出し `Redmine Clone` のトップページが出ます。

![今日の変更の後も出るトップページ](./screenshots/day11/top.png)

ターミナルには次の行が増えます。

```text
127.0.0.1 - - [31/Oct/2026 06:29:02] "GET / HTTP/1.1" 200 -
127.0.0.1 - - [31/Oct/2026 06:29:03] "GET /favicon.ico HTTP/1.1" 404 -
```

`GET /` の行の最後が `200`（成功）です。時刻と `Debugger PIN` の数字はあなたの画面と違います。確かめたら Ctrl+C で止めます。

![flask run で GET / に 200 を返した記録](./screenshots/day11/flask-run.png)

```mermaid
flowchart LR
    A["create_app"] --> B["main_bp<br>トップページ"]
    C["app/forms/user.py<br>（今日のファイル）"] -.->|Day 12 で読み込む| D["ログインの画面"]
```

点線は、明日つなぐ部分です。明日書くログインの画面のビュー関数は、そのファイルの先頭で `from app.forms.user import LoginForm` の形で今日のクラスを読み込みます。そこから今日のクラスが画面で使われ始めます。

#### 確認ポイント

- `http://127.0.0.1:5000/` で見出し `Redmine Clone` のトップページが出る
- ターミナルの `GET /` の行の最後が `200` になる

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `Address already in use` | 別のターミナルで `flask run` が動いたままになっている | そのターミナルで Ctrl+C を押して止める |
| ターミナルに `Traceback` が出て起動しない | 今日触らないはずの `app/__init__.py` などを書き換えて保存した | `git status` の `modified:` に出たファイルを `git restore ファイルの名前` で昨日の記録の状態に戻す。`git restore` は、ファイルを最後の commit の中身に戻す命令で、commit の後に書き換えた分は消える |

### Step 4: git add と git commit でこの Day の終わりを残す（3分）

今日の変更を記録します。先に `git status` で変わったファイルを見ます。

```text
git status
```

```text
On branch main
Untracked files:
  (use "git add <file>..." to include in what will be committed)
	app/forms/

nothing added to commit but untracked files present (use "git add" to track)
```

`app/forms/` は、まだ一度も記録に入れていない新しいフォルダです。中の `user.py` と一緒に記録します。

```mermaid
flowchart LR
    A["app/forms/user.py"] -->|git add .| B["次の記録に入れるもの"]
    B -->|git commit| C["今日の記録"]
```

```text
git add .
git commit -m "ログイン・登録・パスワード変更のフォームクラスを書く"
git log --oneline -1
```

```text
[main 5e87a25] ログイン・登録・パスワード変更のフォームクラスを書く
 1 file changed, 86 insertions(+)
 create mode 100644 app/forms/user.py
5e87a25 ログイン・登録・パスワード変更のフォームクラスを書く
```

`86 insertions(+)` は、今日書いた 86 行です。先頭の 7 文字はあなたの画面では違う文字になります。

![git status から git log までの結果](./screenshots/day11/git-commit.png)

#### 確認ポイント

- `git log --oneline -1` に `ログイン・登録・パスワード変更のフォームクラスを書く` が出る
- `git status` を打ち直すと `nothing to commit, working tree clean` が出る

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `git log --oneline -1` に昨日のメッセージが出る | `git commit` の前に `git add .` を打たなかった | `git add .` を打ってから `git commit` を打ち直す |
| `git status` の一覧に `__pycache__/` が出る | 配布の `.gitignore` を書き換えたか消した | 配布の ZIP から `.gitignore` を `redmine-clone` の直下へ戻す |

## 今日手に入れたもの

`app/forms/user.py` に、ログイン・登録・パスワード変更の 3 つのフォームクラスができました。どの欄が空ではいけないか、何文字以上か、2 つの欄が一致するか、表に同じ名前がいないか。この決まりが全部クラスの中にあります。

`flask shell` で送信をまねて、`request.form` に届いた値をフォームが拾い、`validate_on_submit()` が `True` か `False` とエラーの文を返すところまで見ました。明日からの画面は、この判定の結果で「表に入れる」か「エラーを出して画面を出し直す」かを分けます。

## 今日学んだ用語

| 用語 | 意味 |
|------|------|
| フォーム（`<form>`） | 入力欄をまとめて、ボタンで一度に送る HTML の部品。値は入力欄の `name` 属性の名前と組で届く |
| `request.form` | POST で送られてきた入力欄の値の一覧。`["email"]` や `.get("email")` で取り出す |
| `request.args` | URL の `?` の後ろ（クエリ文字列）の値の一覧。`type=int` で数に直し、`getlist` で同じ名前の値を全部取る |
| フォームクラス | `FlaskForm` を継承し、欄の名前・種類・決まりを書いたクラス |
| バリデータ | 欄の値が満たす決まり。`DataRequired`・`Email`・`Length`・`EqualTo` など |
| `validate_欄の名前` | `validate()` が自動で呼ぶ、自分で書く決まり。断るときは `ValidationError` を起こす |
| `validate_on_submit()` | POST のときだけ確かめて結果を返すメソッド。GET なら `False` |
| `form.errors` | 欄の名前ごとにエラーの文のリストを並べた辞書 |
| リクエストコンテキスト | リクエストが 1 回届いている最中の状態。`app.test_request_context()` でまねて作れる |

## 理解チェック

今日書いたコードと出た結果を思い出しながら答えてみてください。答えは各問のすぐ下にあります。

**Q1. `RegistrationForm` の `validate_email` はどこからも呼んでいないのに、なぜ動くのですか。**

A. `validate()` が「`validate_` の後ろに欄の名前を付けたメソッド」を探して自動で呼ぶからです。`validate_email` は `email` の欄を確かめるときに呼ばれます。名前を `check_email` にすると呼ばれません。

**Q2. ログインのフォームに `{"email": "taro@example.com"}` だけを送りました（`meta={"csrf": False}` 付き）。`form.errors` には何が出ますか。**

A. `{'password': ['This field is required.']}` です。`password` の欄に値が届かず、`DataRequired()` が断ります。`remember` は決まりが無いので、届かなくても通ります。

**Q3. URL が `/?page=abc` のとき、`request.args.get("page", type=int)` は何を返しますか。**

A. `None` です。`abc` は数に直せないので、エラーにはせずに `None` を返します。

## 次回予告

明日はログインの画面を作ります。入力欄の決まりは、今日の `LoginForm` をそのまま使います。

入力欄の HTML は今日 `flask shell` で見た `form.email()` をテンプレートに書いて出します。今日外した合言葉の `csrf_token` も、画面に入れて本物の確かめをします。

---

## 次に読むもの

- 前の日: [Day 10](./day10_パスワードのハッシュとLoginManager.md)
- 次の日: [Day 12](./day12_ログインと本番のPostgreSQLのURL.md)
- 最初の日: [Day 1](./day01_ターミナルを開きPythonを入れて値と変数を試す.md)

<!-- textlint-disable ja-technical-writing/ja-no-mixed-period, ja-technical-writing/no-doubled-conjunction, ja-technical-writing/no-exclamation-question-mark -->

---

## 奥付

| | |
|---|---|
| タイトル | Day 11: フォームクラスを作る（ログイン・登録・パスワード変更） |
| 著者 | 磯貝光佑 |
| 版 | 第1版（2026年10月31日） |

© 2026 磯貝光佑

本書は購入者個人の利用に限ります。本書に掲載されたコードの写経、および自分のプロジェクトへの転用・改変は自由です。本書（PDF・Markdown）および付属コードの再配布・転売・第三者との共有は、形態を問わず禁止します。

<!-- textlint-enable ja-technical-writing/ja-no-mixed-period, ja-technical-writing/no-doubled-conjunction, ja-technical-writing/no-exclamation-question-mark -->
