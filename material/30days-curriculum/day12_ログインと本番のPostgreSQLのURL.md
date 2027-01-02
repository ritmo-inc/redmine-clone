# Day 12: ログインと、本番の PostgreSQL の URL

昨日はログインのフォームクラス `LoginForm` を書き、`flask shell` の中で送信をまねて判定の結果を見ました。今日はそのクラスを使う本物のログインの画面を作ります。メールアドレスとパスワードを打って「ログイン」を押すと、トップページへ移り `おかえりなさい、taroさん！` と出るところまでが今日の範囲です。

もう 1 つ、アプリを公開するときに使うデータベースの準備もします。Day 8 で `normalize_database_url` の最後の行が呼んでいた `_postgres_url` を、今日やっと書きます。

## 今日のゴール

Day 12 を終えると、ブラウザの `http://127.0.0.1:5000/login` でログインできるようになります。パスワードを間違えると赤い枠の知らせが出て、正しければトップページへ移ります。本番用の `postgres://` で始まる URL を、アプリが使える形に書き換えられることも `flask shell` で確かめます。

![今日作るログインの画面](./screenshots/day12/login.png)

- [ ] ログインのビュー関数 `login` と `user_bp` を書く
- [ ] ログインの画面のテンプレートを書く
- [ ] `create_app` に CSRF の保護と `user_bp` をつなぎ、PostgreSQL の URL を書き換える関数を足す
- [ ] ナビに「ログイン」のリンクを足す
- [ ] ブラウザでログインに失敗する場合と成功する場合を試す
- [ ] 今日の変更を commit にする

## なぜこれをやるのか

ログインの画面は、見た目は入力欄 2 つとチェック 1 つ、ボタン 1 つです。ところが裏では 3 つのことが起きます。届いた値を確かめる、表のユーザーとパスワードを照らし合わせる、ログインの状態を Cookie に覚える、の 3 つです。値の確かめは Day 11 のフォームクラスが、照らし合わせは Day 10 の `check_password` が、Cookie は Day 10 の Flask-Login が受け持ちます。今日書くビュー関数は、この 3 つの部品を順番に呼ぶ役目です。

```mermaid
sequenceDiagram
    participant B as ブラウザ
    participant V as login（今日書く）
    participant F as LoginForm（Day 11）
    participant U as User（Day 10）
    B->>V: POST /login（メールアドレスとパスワード）
    V->>F: 決まりを満たすか
    F-->>V: True
    V->>U: 表から探してパスワードを照らし合わせる
    U-->>V: 合っている
    V->>V: login_user で Cookie に覚える
    V-->>B: 302（トップページへ移って）
```

PostgreSQL の準備を今日するのは、`app/__init__.py` に CSRF の保護を足すついでではありません。データベースの URL を読む `normalize_database_url` は Day 8 から `create_app` の中にあり、PostgreSQL の URL が来たら `_postgres_url` を呼ぶ形で待っています。アプリを公開する Day より前に、この穴を埋めておきます。公開の日には URL を 1 つ設定するだけで、手元と同じコードが本番のデータベースにつながります。

### 新しく学ぶ概念

| 概念 | 読み方 | 役割 | 例え |
|------|--------|------|------|
| CSRF と対策 | シーサーフ | 別のサイトの画面から、ログイン中のあなたのブラウザに勝手にフォームを送らせる攻撃。対策は、自分の画面だけに入れた合言葉（CSRF トークン）が届いた POST しか受け付けないこと | 学校の提出箱。先生が配った用紙には印が押してあり、印の無い用紙は誰が出しても受け取らない |
| `url_for` と `redirect` | ユーアールエル・フォー、リダイレクト | `url_for` はエンドポイントの名前から URL を作る。`redirect` はブラウザに「次はこの URL を開いて」と返す（ステータスコード 302） | 店の案内係。売り場の名前を言えば今の場所を教えてくれ、「あちらのレジへどうぞ」と次の場所へ送り出す |
| PostgreSQL と `DATABASE_URL` | ポストグレスキューエル | サーバーで動かすデータベース。アプリは `DATABASE_URL` に書いた URL で接続する。Python から話すにはドライバ（PostgreSQL と話すための部品。このアプリでは psycopg）が要る | SQLite は机の引き出し、PostgreSQL は図書館。図書館は住所と利用者の名前とパスワードを書いた紙（URL）を持って行き、受付（ドライバ）を通して使う |

## 実装ステップ一覧

| ステップ | 作業内容 | 所要時間 |
|---------|---------|---------|
| Step 1 | user_bp と login を書く | 30分 |
| Step 2 | ログイン画面を書く | 17分 |
| Step 3 | CSRF の保護・user_bp・PostgreSQL の URL の書き換えを足す | 19分 |
| Step 4 | ナビにログインを足す | 8分 |
| Step 5 | flask run で画面を開いて確かめる | 10分 |
| Step 6 | git add と git commit でこの Day の終わりを残す | 3分 |

**合計時間**: 約 87 分です。

表の分は手を動かす時間です。今日は写すコードが 106 行あり、CSRF と PostgreSQL の説明を読む時間も長くなります。エラーを直す時間と合わせて 45 分ほどを足してください。全部で約 132 分です。2 回に分けるなら、Step 3 の前で区切ると区切りやすいです。

### Step 1: user_bp と login を書く（30分）

ログインの画面の URL `/login` を受け持つビュー関数 `login` を書きます。ユーザーにかかわる画面（ログイン・登録・パスワード変更）は、`user_bp` という Blueprint（Day 6 で作った、ルートをまとめる入れ物）に集めます。登録とパスワード変更の画面は Day 13 で同じファイルに足します。

#### ファイルを作る場所

VS Code の左の一覧で `app/routes` を右クリックし、`New File...` を選んで `user.py` と打ちます。

```text
redmine-clone/
├── app/
│   ├── __init__.py
│   ├── forms/
│   │   └── user.py     ← Day 11 で作った
│   ├── routes/
│   │   ├── main.py
│   │   └── user.py     ← 今作る
│   └── templates/
├── config.py
└── pyproject.toml など
```

`app/forms/user.py` と同じ名前ですが、置き場が違うので別のファイルです。`forms` はフォームの決まり、`routes` は URL ごとの処理を置く場所です。

#### 1 つ目のブロック: 読み込む部品と user_bp

作った `user.py` に次の内容を書きます。1 行目の `# filepath:` の行は打ちません。

```python
# filepath: app/routes/user.py
# -*- coding: utf-8 -*-

from flask import (
    Blueprint,
    abort,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)
from flask_login import current_user, login_required, login_user, logout_user
from werkzeug.security import check_password_hash, generate_password_hash

from app import db
from app.forms.user import LoginForm, PasswordChangeForm, RegistrationForm
from app.models.user import User

# Blueprintの作成
user_bp = Blueprint("user", __name__)
```

書いたら Ctrl+S（macOS は Command+S）で保存します。

最初の `# -*- coding: utf-8 -*-` は「このファイルの文字は UTF-8 で書いてある」と Python に伝えるコメントです。今の Python は書かなくても UTF-8 として読みます。古い Python に合わせて書く習慣が残った行で、動きは変わりません。

| 読み込むもの | 今日の使い道 |
|-------------|-------------|
| `Blueprint` | `user_bp` を作る |
| `flash` | 「おかえりなさい」のような 1 回だけ出す知らせを積む |
| `redirect`・`url_for` | 別の画面へ送る・エンドポイントの名前から URL を作る |
| `render_template`・`request` | 画面を返す・URL の `?` の後ろの値を読む |
| `current_user`・`login_user` | ログイン中の人を見る・ログインの状態を Cookie に覚える |
| `db`・`LoginForm`・`User` | 表を探す・届いた値を確かめる |

残りの 7 つは今日は使いません。`abort`・`login_required`・`logout_user`・`check_password_hash`・`generate_password_hash`・`PasswordChangeForm`・`RegistrationForm` です。`abort` 以外の 6 つは、Day 13 でこのファイルに登録・ログアウト・パスワード変更を足すときに使います。`abort` を使うのは、Day 25 でこのファイルに管理者の画面を足すときです。VS Code が薄い色で出しても、そのまま進みます。

`Blueprint("user", __name__)` の `"user"` は Blueprint の名前です。このファイルの関数のエンドポイントは `user.関数の名前` になります。`login` 関数なら `user.login` です。Day 10 で `login_manager.login_view = "user.login"` と書いたのは、この名前を先に決めていたからです。

#### 2 つ目のブロック: 画面を返す login

`user_bp` の行の下に `login` 関数を足します。まずは「画面を返す」と「届いた値でユーザーを探す」までを書きます。

```python
# filepath: app/routes/user.py
# ◆ user_bp を置き換え
# Blueprintの作成
user_bp = Blueprint("user", __name__)


@user_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("main.index"))

    form = LoginForm()
    if form.validate_on_submit():
        user = db.session.execute(
            db.select(User).filter_by(email=form.email.data.strip().lower())
        ).scalar_one_or_none()

    return render_template("user/login.html", form=form)
```

`# ◆ user_bp を置き換え` は「`user_bp` の行（真上のコメントを含む）を、ブロックの中身で置き換える」という印で、打ちません。最初の 2 行は 1 つ目のブロックと同じです。その下に空行を 2 行あけて `login` を書きます。

`methods=["GET", "POST"]` が今日の新しい部分です。Day 6 の `main_bp` のトップページは GET だけでした。ログインの画面は 2 通りのリクエストを受けます。画面を開くときの GET と、ボタンを押して値を送るときの POST です。1 つの関数が両方を受け、`form.validate_on_submit()` で分けます。

| リクエスト | `validate_on_submit()` | 通る行 |
|------|------------------------|--------|
| GET（画面を開いた） | `False`（Day 11 で見たとおり GET では確かめない） | 最後の `render_template` で空の画面を返す |
| POST で決まりを満たさない | `False` | 最後の `render_template` でエラーの文つきの画面を返す |
| POST で決まりを満たす | `True` | `if` の中でユーザーを探す |

関数の最初の 2 行は、もうログインしている人がこの画面を開いたときの行です。`redirect(url_for("main.index"))` は「トップページへ移って」という返事です。`url_for("main.index")` が `/` を作り、`redirect` がブラウザに「次は `/` を開いて」と返します。ブラウザは自分で `/` を開き直します。

ユーザーを探す行は Day 9 の `db.select(User).filter_by(…)` と同じ形です。`scalar_one_or_none()` は見つかれば `User` を 1 つ、見つからなければ `None` を返します。メールアドレスに付けた `.strip().lower()` は、前後の空白を取り、大文字を小文字にそろえる処理です。Day 11 の `RegistrationForm` も登録のときに同じ形で表を探しています。登録の時点で小文字にそろえて保存するので、ログインでも小文字にしてから探します。`Taro@Example.com` と打っても `taro@example.com` の人が見つかります。

#### 3 つ目のブロック: ログインできないときの知らせ

探した結果で、ログインできない 2 つの場合に知らせを出します。

```python
# filepath: app/routes/user.py
# ◆ login を置き換え
# ...
        ).scalar_one_or_none()

        if user is None or not user.check_password(form.password.data):
            flash(
                "メールアドレスまたはパスワードが正しくありません。Invalid credentials.",
                "error",
            )
        elif not user.is_active:
            flash(
                "アカウントが無効化されています。アクティブなアカウントでログインしてください。Account is inactive.",
                "error",
            )

    return render_template("user/login.html", form=form)
```

`# ◆ login を置き換え` と `# ...` は、`login` の中の `).scalar_one_or_none()` より上の行を今のまま残す、という意味です。`).scalar_one_or_none()` の行の下に空行を 1 行あけ、`if` から `elif` の `flash` の閉じ括弧までを足します。最後の `return` の行は 2 つ目のブロックのままです。

`flash(文, 種類)` は、次に表示する画面に 1 回だけ出す知らせを積む関数です。Day 7 で読んだ `base.html` の `get_flashed_messages` の行がこれを取り出し、種類が `"error"` なら赤い枠（`alert-danger`）で出します。

```mermaid
flowchart TB
    A["user を探した結果"] --> B{"user is None<br>または パスワードが違う"}
    B -->|はい| C["flash: メールアドレスまたは<br>パスワードが正しくありません"]
    B -->|いいえ| D{"user.is_active が False"}
    D -->|はい| E["flash: アカウントが<br>無効化されています"]
    D -->|いいえ| F["4 つ目のブロックで書く<br>ログインする"]
```

メールアドレスが見つからない場合とパスワードが違う場合を、わざと同じ文にしています。「そのメールアドレスは登録されていません」と答えると、他人が適当なメールアドレスを打って「この人はこのアプリを使っている」と調べられるためです。`is None` を先に確かめるのは、`user` が `None` のまま `user.check_password(…)` を呼ぶと `AttributeError` で止まるからです。`or` は左が `True` なら右を実行しません。

`is_active` は Day 8 で作った列です。Day 10 で見たとおり、`False` の人は `login_user` でログインできません。その前に理由を知らせます。

#### 4 つ目のブロック: ログインしてトップページへ送る

ログインできる場合を書きます。

```python
# filepath: app/routes/user.py
# ◆ login を置き換え
# ...
        elif not user.is_active:
            flash(
                "アカウントが無効化されています。アクティブなアカウントでログインしてください。Account is inactive.",
                "error",
            )
        else:
            login_user(user, remember=form.remember.data)
            flash(f"おかえりなさい、{user.name}さん！", "success")
            return redirect(url_for("main.index"))

    return render_template("user/login.html", form=form)
```

`elif` から `"error",` と `)` までの 5 行は 3 つ目のブロックと同じです。その下に `else:` から `return redirect(url_for("main.index"))` までの 4 行を足します。`else:` の行の先頭は、`if`・`elif` の行と同じ空白 8 つです。

`login_user(user, remember=…)` は Day 10 の `flask shell` で試した関数で、ログインの状態をセッションの Cookie に書きます。`remember` は画面の「ログインを記憶する」のチェックの値です。`True` ならブラウザを閉じてもログインが続く別の Cookie も渡します。

ログインできたら、画面を返さずに `redirect` でトップページへ送ります。`url_for` と `redirect` をここで使う理由は再読み込みにあります。POST の返事で画面を返すと、ブラウザの再読み込み（F5）が「同じ POST をもう 1 回送る」になります。ブラウザは「フォームを再送信しますか」と聞いてきます。302 でトップページへ移しておけば、ブラウザが最後に開いたのは GET の `/` なので、再読み込みしても何も送り直しません。

```mermaid
sequenceDiagram
    participant B as ブラウザ
    participant F as Flask
    B->>F: POST /login（正しい値）
    F-->>B: 302 Location: /
    B->>F: GET /
    F-->>B: 200 トップページ（おかえりなさい）
    Note over B: 再読み込みは GET / をもう1回送るだけ
```

図の `302 Location: /` の `Location` は、返事に付く見出しの 1 つです。返事には、画面の中身の前に「中身の種類」や「次に開く場所」などを書いた付け札が並び、これをヘッダーと呼びます。`redirect` は `Location` のヘッダーに行き先の URL を書き、ブラウザはそれを読んで `/` を開き直します。

`url_for("main.index")` を使い、`"/"` と直接書かないのは、URL を後で変えてもこの行を直さずに済むからです。エンドポイントの名前さえ合っていれば、`url_for` が今の URL を探してきます。

#### 5 つ目のブロック: 戻り先の next を確かめてから送る

Day 13 では、ログインの要るページを開いた人を `/login?next=/profile` のような URL へ送る仕組みを作ります。`next` は「ログインが済んだら戻りたい場所」です。ログインの後で、その場所へ送り返せるようにしておきます。

ただし `next` の中身は、URL を作った人が自由に書けます。悪い人が `http://127.0.0.1:5000/login?next=https://evil.example/` のようなリンクをメールで配ったとします。開いた人には本物のログイン画面が出るので、安心してログインします。`next` をそのまま使うと、ログインの直後に悪いサイト `evil.example` へ移ります。そこに本物そっくりの「パスワードが違います」の画面があれば、パスワードをもう一度打ってしまうかもしれません。自分のサイトの転送を使って外のサイトへ送られてしまうこの弱点を、オープンリダイレクトと呼びます。そこで、このサイトの中のパスだけを `next` として使います。

```python
# filepath: app/routes/user.py
# ◆ login を置き換え
# ...
            flash(f"おかえりなさい、{user.name}さん！", "success")

            # ログイン後のリダイレクト先を決定
            # next はこのサイトの中のパス（/ で始まる）だけ使う。https://… や //… を通すと、
            # このログイン画面が外のサイトへ飛ばす踏み台になる（オープンリダイレクト）。
            # ブラウザは //… と、/ が3本以上続く形を「別のサイト」と読み、\ を / と読み、
            # タブや改行を捨てて読む。だから // で始まる物・\ を含む物・表示できない文字を含む物を断る
            next_page = request.args.get("next", "")
            if (
                next_page.startswith("/")
                and not next_page.startswith("//")
                and "\\" not in next_page
                and next_page.isprintable()
            ):
                return redirect(next_page)
            return redirect(url_for("main.index"))

    return render_template("user/login.html", form=form)
```

`flash(f"おかえりなさい…` の行と `return redirect(url_for("main.index"))` の行の間に、空行を 1 行あけて 13 行を足します。コメントの 5 行から `return redirect(next_page)` までです。最後の `return redirect(url_for("main.index"))` と `return render_template(…)` は 4 つ目のブロックのままです。

`request.args.get("next", "")` は Day 11 で見た、URL の `?` の後ろの値を読む書き方です。2 つ目の `""` は、`next` が無いときに返す代わりの値です。値が `None` のままだと、次の `.startswith(…)` が `AttributeError` を出して止まります。そこで空の文字を返させます。

`if (` の後ろの丸括弧は、長い条件を何行かに分けて書くためのものです。括弧が閉じるまでは 1 行の続きとして読まれます。4 つの条件を `and` でつないでいるので、4 つとも `True` のときだけ `next` の場所へ送ります。1 つでも `False` なら、最後の行でトップページへ送ります。

| 条件 | 断る `next` の例 | 断る理由 |
|------|-----------------|---------|
| `next_page.startswith("/")` | `https://evil.example/` | このサイトの中のパスは `/` で始まる。`https://` で始まる URL は別のサイトを指せる |
| `not next_page.startswith("//")` | `//evil.example/`・`///evil.example/` | ブラウザは `//` で始まる URL を「今と同じ `http:` のまま、`//` の後ろの名前のサイトへ行く」と読む。`/` が 3 本以上続いても同じに読む |
| `"\\" not in next_page` | `/\evil.example/` | ブラウザは URL の中の `\` を `/` と読み替える。`/\evil.example/` は `//evil.example/` と同じになる |
| `next_page.isprintable()` | `/` とタブの後ろに `/evil.example/` が続く値 | ブラウザは URL の中のタブと改行を捨てて読む。捨てた後は `//evil.example/` になる |

Python の文字列で `"\\"` と書くと、中身は `\` の 1 文字です。`\` は `"\n"`（改行）のように次の文字と組んで特別な文字を表すので、`\` そのものは 2 つ重ねて書きます。`isprintable()` は、文字列が画面に表示できる文字だけでできていれば `True` を返す文字列のメソッドです。タブ（`\t`）や改行（`\r`・`\n`）が 1 つでも入っていると `False` を返します。日本語も表示できる文字なので、`/プロジェクト` のような値は通ります。

今日のログイン画面には `next` が付きません。`next_page` は `""` になり、1 つ目の条件が `False` なので、ログインした後はいつもトップページへ移ります。

#### 確認方法

`user_bp` はまだアプリに登録していないので、ブラウザでは開けません（登録は Step 3）。`flask shell` で、ファイルが Python として読めることだけを確かめます。

```text
poetry run flask shell
```

```text
>>> from app.routes.user import user_bp, login
>>> user_bp.name
'user'
>>> login
<function login at 0x7fdf1a808e00>
```

`import` が何も出さずに終われば、打ち間違いはありません。`0x7fdf…` の数字は、あなたの画面では違う値になります。

続けて、5 つ目のブロックの 4 つの条件のうち 2 つを、同じ `flask shell` で試します。

```text
>>> "/projects".startswith("//")
False
>>> "//evil.example/".startswith("//")
True
>>> "/projects".isprintable()
True
>>> "/\t/evil.example/".isprintable()
False
```

`"/\t/evil.example/"` の `\t` はタブの 1 文字です。タブが入った値は `isprintable()` が `False` になるので、`login` はこの値を `next` として使わず、トップページへ送ります。確かめたら `exit()` で閉じます。

#### 確認ポイント

- `from app.routes.user import user_bp, login` がエラーを出さない
- `user_bp.name` が `'user'` を返す
- `"//evil.example/".startswith("//")` が `True`、`"/\t/evil.example/".isprintable()` が `False` を返す

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `ImportError: cannot import name 'LoginFrom' from 'app.forms.user'` | `LoginForm` の綴りが違う | `from app.forms.user import LoginForm, PasswordChangeForm, RegistrationForm` と見比べる |
| `IndentationError: unindent does not match any outer indentation level` | `else:` の行の空白が `if` と `elif` の行と違う | `if`・`elif`・`else` の 3 行の先頭を空白 8 つにそろえる |
| `SyntaxError: '(' was never closed` | `flash(` の後ろの `)` か、`if (` の後ろの `):` の行を写し忘れた | 3 つ目と 4 つ目のブロックの `flash(` から `)` までの 4 行と、5 つ目のブロックの `if (` から `):` までの 6 行を見比べる |
| ログインした後に `AttributeError: 'NoneType' object has no attribute 'startswith'` が出る（Step 5 で試したとき） | `request.args.get("next", "")` の `, ""` を写し忘れた | 5 つ目のブロックの `next_page = …` の行と見比べる |

### Step 2: ログイン画面を書く（17分）

Step 1 の `login` が `render_template("user/login.html", form=form)` で返すテンプレートを書きます。入力欄の HTML は、Day 11 の `flask shell` で `form.email()` が作ったのと同じものを、フォームから出させます。

#### ファイルを作る場所

`app/templates` を右クリックして `New Folder...` を選び、`user` と打ちます。次に `user` を右クリックして `New File...` を選び、`login.html` と打ちます。

```text
app/templates/
├── base.html
├── errors/
│   └── error.html
├── main/
│   └── index.html
└── user/           ← 今作る
    └── login.html  ← 今作る
```

`main/index.html` と同じく、Blueprint の名前のフォルダに分けます。Day 13 の登録とパスワード変更の画面もこのフォルダに置きます。

#### テンプレートを書く

1 行目の `{# filepath: … #}` の行は打ちません。

```jinja
{# filepath: app/templates/user/login.html #}
{% extends "base.html" %} {% block title %}ログイン{% endblock %} {% block
content %}
<div class="auth-page"><div class="auth-card">
  <h1 class="auth-brand">ログイン</h1>
  <form method="POST" action="{{ url_for('user.login', next=request.args.get('next')) }}">
    {{ form.hidden_tag() }}
    {% for field in [form.email, form.password] %}
    <div class="mb-3">
      {{ field.label(class="form-label") }}
      {{ field(class="form-control", required=True) }}
      {% for error in field.errors %}
      <div class="text-danger small">{{ error }}</div>
      {% endfor %}
    </div>
    {% endfor %}
    <div class="mb-3 form-check">
      {{ form.remember(class="form-check-input") }}
      {{ form.remember.label(class="form-check-label") }}
    </div>
    <button type="submit" class="btn btn-primary w-100">ログイン</button>
  </form>
</div></div>
{% endblock %}
```

最初の 2 行は折り返し方が変わっています。`{% block` で行が終わり、次の行が `content %}` で始まります。Jinja は `{%` と `%}` の間の改行を空白と同じに読むので、`{% block content %}` と 1 行で書いたのと同じ意味です。整形の道具が 1 行を 80 文字ほどで折り返した形のまま配っています。写すときは改行の位置もそのまま写します。

`{% extends "base.html" %}` と `{% block %}` は Day 6 の継承です。`title` の block でタブの文字を「ログイン」にし、`content` の block に画面の中身を書きます。

| 部分 | 意味 |
|------|------|
| `<form method="POST" action="{{ url_for('user.login', next=request.args.get('next')) }}">` | ボタンを押したら、入力を POST で `/login` へ送る。画面を開いた URL に `?next=` があれば、送り先にも同じ `next` を付ける |
| `{{ form.hidden_tag() }}` | 画面に見えない入力欄を出す。中身は CSRF トークン（合言葉） |
| `{% for field in [form.email, form.password] %}` | メールアドレスとパスワードの 2 つの欄に、同じ HTML を繰り返す |
| `{{ field.label(class="form-label") }}` | 欄の見出し（`<label>`）。文字は `LoginForm` に書いた「メールアドレス」など |
| `{{ field(class="form-control", required=True) }}` | 入力欄（`<input>`）。`class` と `required` を足して出す |
| `{% for error in field.errors %}` | その欄が決まりを満たさなかったときの文を赤い小さな字で出す |

`field(…)` の括弧の中に書いた `class="form-control"` は、出てくる `<input>` にそのまま属性として付きます。Bootstrap の `form-control` は入力欄を横いっぱいの枠にする class です。`required=True` は `required` 属性になり、空のまま押すとブラウザが送る前に止めます。サーバーの `DataRequired()` と二重になりますが、ブラウザで止まればリクエストを 1 回減らせます。

`form.hidden_tag()` が今日の安全の要です。Day 11 では、画面を通らずに送ったので `csrf_token` が無いと断られました。この 1 行が画面を開くたびに合言葉を作り、`<input type="hidden" name="csrf_token" value="…">` として埋め込みます。合言葉がどう攻撃を防ぐかは Step 3 で説明します。

ログインのボタンは `<button>` を直接書いています。Day 11 で `LoginForm` に送信ボタンの欄を作らなかったのはこのためです。`w-100` はボタンを横幅いっぱいに広げる Bootstrap の class です。

外側の 2 つの `<div>` と見出しの class は、配布の `tokens.css` の名前です。

| class | 見た目 |
|------|------|
| `auth-page` | 中身を画面の中央に寄せ、幅を狭くそろえる |
| `auth-card` | 白い面・枠・影でカードにし、内側に余白を取る |
| `auth-brand` | 見出しを中央にそろえて太くする |

`<div class="auth-page"><div class="auth-card">` は 2 つの `<div>` を 1 行に書いています。閉じるときも下の `</div></div>` で 2 つをまとめて閉じます。外の `auth-page` が置き場所を、中の `auth-card` がカードの見た目を受け持ちます。

`action=` の `url_for` に `next=request.args.get('next')` を渡しているのは、Step 1 の 5 つ目のブロックのためです。`login` が `next` を読むのは、ボタンを押したときの POST の URL からです。`/login?next=/profile` で画面を開いても、送り先が `?next=` の無い `/login` だと、POST には `next` が付いていきません。そこで、画面を開いた URL の `next` を読み、送り先の URL にも付け直します。`request` は Flask がどのテンプレートにも最初から渡している名前なので、テンプレートの中でもそのまま使えます。

| 画面を開いた URL | `action=` に入る送り先 |
|-----------------|----------------------|
| `/login` | `/login`（`next` が `None` なので、`url_for` は `?next=` を付けない） |
| `/login?next=/profile` | `/login?next=/profile` |

ここで付け直した `next` が外のサイトを指していても、Step 1 の 4 つの条件が POST を受けたときに断ります。

#### 確認方法

テンプレートの中の `url_for('user.login')` は、Step 3 で `user_bp` を登録するまで URL を作れません。今は Jinja がファイルを文法として読めるかだけを確かめます。

```text
poetry run flask shell
```

```text
>>> app.jinja_env.get_template("user/login.html")
<Template 'user/login.html'>
```

`get_template` はテンプレートを探して文法を読みますが、中の `{{ }}` はまだ実行しません。`<Template 'user/login.html'>` が出れば、置き場と `{% %}` の組み合わせは合っています。確かめたら `exit()` で閉じます。

#### 確認ポイント

- `app/templates/user/login.html` がある
- `app.jinja_env.get_template("user/login.html")` が `<Template 'user/login.html'>` を返す

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `jinja2.exceptions.TemplateNotFound: user/login.html` | `user` フォルダを `templates` の外に作ったか、ファイルの名前が違う | `app/templates/user/login.html` の場所と名前に直す |
| `jinja2.exceptions.TemplateSyntaxError: Unexpected end of template. Jinja was looking for the following tags: 'endblock'.` で始まる文 | 最後の `{% endblock %}` が無い | ファイルの最後に `{% endblock %}` を足す |
| `TemplateSyntaxError: Encountered unknown tag 'endfor'.` で始まる文 | `{% for %}` と `{% endfor %}` の数が合わない | 2 つの `{% for %}` に `{% endfor %}` が 1 つずつあるか見比べる |

### Step 3: CSRF の保護・user_bp・PostgreSQL の URL の書き換えを足す（19分）

`app/__init__.py` に 3 つのことを足します。アプリ全体の CSRF の保護、`user_bp` の登録、PostgreSQL の URL の書き換えです。ブロックは 6 つあります。上から順に足してください。

#### CSRF とは何か

Day 10 で見たとおり、ログインするとブラウザはセッションの Cookie を持ちます。ブラウザはこのアプリへリクエストを送るたびに、その Cookie を自動で付けます。リクエストがどの画面から出たかは問いません。

そこを突くのが CSRF（クロスサイト・リクエスト・フォージェリ。別のサイトからリクエストを偽って送らせる攻撃）です。悪い人が自分のサイトに、このアプリの `/tasks/1/delete/`（後の Day で作るタスクの削除）へ POST するフォームを置いたとします。あなたがログインしたままそのサイトを開くと、フォームが勝手に送られます。リクエストにはあなたの Cookie が付いているので、アプリから見るとあなたの操作と区別できません。

```mermaid
sequenceDiagram
    participant B as あなたのブラウザ（ログイン中）
    participant E as 悪いサイト
    participant A as このアプリ
    B->>E: 悪いサイトを開く
    E-->>B: 自動で送るフォーム（宛先はこのアプリ）
    B->>A: POST（あなたの Cookie つき・合言葉なし）
    A-->>B: 400 The CSRF token is missing.
```

対策が CSRF トークン（合言葉）です。アプリは自分の画面を返すときだけ、`hidden_tag()` で合言葉を入れておきます。悪いサイトは、あなたのブラウザが受け取ったこのアプリの画面を読めません。悪い人が自分で `/login` を開けば合言葉は手に入りますが、それは悪い人のセッションと組になった合言葉です。合言葉はセッションと組で確かめられるので、あなたの Cookie と一緒に送っても通りません。POST に正しい合言葉が無ければ、ビュー関数を動かす前に 400（Bad Request。リクエストの形が正しくない）で断ります。Day 5 の `SESSION_COOKIE_SAMESITE = "Lax"`（別のサイトからの POST に Cookie を付けない設定）と合わせて二重の守りになります。

#### CSRF の保護をつなぐ

```python
# filepath: app/__init__.py
# ◆ import に追加
from flask_sqlalchemy import SQLAlchemy
from flask_wtf.csrf import CSRFProtect
from sqlalchemy.orm import DeclarativeBase
```

`from flask_sqlalchemy` の行と `from sqlalchemy.orm` の行の間に、`from flask_wtf.csrf import CSRFProtect` の 1 行を足します。

```python
# filepath: app/__init__.py
# ◆ migrate を置き換え
# ...
migrate: Migrate = Migrate(render_as_batch=True)
csrf: CSRFProtect = CSRFProtect()
```

`migrate: Migrate = …` の行のすぐ下に `csrf: CSRFProtect = CSRFProtect()` の 1 行を足します。空行は入れません。先頭の `# ...` は、上の `# render_as_batch:` のコメントを今のまま残す印です。

`CSRFProtect` は、アプリに届く POST を全部、ビュー関数より先に確かめる部品です。Day 11 の `AppForm`（親の `FlaskForm`）も自分のフォームの合言葉は確かめます。ただ、それは `validate_on_submit()` を呼んだときだけです。後の Day で作る削除のボタンのように、フォームクラスを使わない POST もあります。`CSRFProtect` を 1 か所つなげば、そうした POST も合言葉が無ければ断れます。`db`・`login_manager` と同じく、部品を `create_app` の外で作り、中でアプリとつなぎます。

この教材の作者は、アプリが正しく動くかを自動で確かめるプログラム（テスト）を別に持っています。テストはあなたの ZIP には入っていないので、あなたが打つことも動かすこともありません。そのテストでは、設定の `WTF_CSRF_ENABLED` を `False` にして合言葉の確かめを切っています。テストは画面を開かずに POST を直接送るので、合言葉を受け取る手順がありません。Day 11 の `flask shell` で `meta={"csrf": False}` を渡したのと同じ理由です。ブラウザで使うときは、確かめはずっと有効です。

#### create_app に CSRF の保護と user_bp をつなぐ

```python
# filepath: app/__init__.py
# ◆ create_app を置き換え
    # ...
    migrate.init_app(app, db)
    csrf.init_app(app)

    # 403・404・500 のエラーページ
    # ...
    from app.routes.main import main_bp
    from app.routes.user import user_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(user_bp)

    return app
```

足すのは次の 3 行です。ほかの行は今のままです。

| 足す行 | 足す場所 |
|--------|---------|
| `csrf.init_app(app)` | `migrate.init_app(app, db)` の下 |
| `from app.routes.user import user_bp` | `from app.routes.main import main_bp` の下 |
| `app.register_blueprint(user_bp)` | `app.register_blueprint(main_bp)` の下 |

`register_blueprint(user_bp)` で、Step 1 の `@user_bp.route("/login", …)` がアプリの URL の表に載ります。この行が無いと、`url_for('user.login')` は URL を作れません。

#### PostgreSQL と、URL を書き換える理由

手元の SQLite は `instance/site.db` という 1 つのファイルで、Python が最初から持つ `sqlite3` という部品で読み書きします。アプリを公開するサーバーでは、PostgreSQL という別のプログラムがデータベースを受け持ちます。アプリはネットワーク越しに接続し、場所とデータベースのパスワードは `DATABASE_URL`（Day 5 の `.env` と同じ環境変数）で受け取ります。このパスワードは PostgreSQL に入るためのもので、CSRF の合言葉（トークン）とは別の物です。

```text
postgres://taro:pw@db.example.com:5432/redmine
└──┬───┘  └┬─┘└┬┘ └──────┬─────┘└─┬┘ └──┬──┘
 スキーム ユーザー パスワード 場所（ホスト） 番号 DB の名前
```

先頭の `://` より前をスキーム（URL の種類を表す部分）と呼びます。公開に使うサービスによっては、このスキームが `postgres` の形で渡されます。そのまま SQLAlchemy に渡すと動きません。

| `DATABASE_URL` のスキーム | SQLAlchemy に渡すとどうなるか |
|--------------------------|------------------------------|
| `postgres://` | `NoSuchModuleError: Can't load plugin: sqlalchemy.dialects:postgres`。SQLAlchemy 1.4 でこの書き方の受け付けが無くなった |
| `postgresql://` | `ModuleNotFoundError: No module named 'psycopg2'`。ドライバを書かないと、入れていない `psycopg2` を探しに行く |
| `postgresql+psycopg://` | 動く。`+` の後ろが使うドライバの名前 |

上の 2 つのエラーの文は、`flask shell` で `sqlalchemy.create_engine(…)` に 3 つの URL を渡して出したものです。

ドライバは、Python から PostgreSQL と話すための部品です。SQLite は Python に `sqlite3` が付いているので、何も足さずに使えました。PostgreSQL の部品は Python に付いていません。そこで `pyproject.toml` に `psycopg` を書いてあり、Day 3 の `poetry install` で入っています。

```text
psycopg = {extras = ["binary"], version = "^3.3.11"}
```

`pyproject.toml` のこの行は読むだけで、打ちません。`extras = ["binary"]` は、PostgreSQL と話すための C 言語の部品をあらかじめ組み立てた版を入れる指定です。Windows でも macOS でも、組み立ての道具を入れずに `poetry install` だけで入ります。手元では SQLite しか使わないのにこの部品を入れておくのは、公開するサーバーも同じ `pyproject.toml` から部品を入れるからです。

#### 書き換える関数を足す

```python
# filepath: app/__init__.py
# ◆ import に追加
import os
import re
```

`import os` の下に `import re` を足します。`re` は正規表現（文字の並びの形を記号で書き、文字列がその形に合うかを調べる仕組み）の部品で、Python に最初から付いています。

```python
# filepath: app/__init__.py
# ◆ csrf の後に追加
# PostgreSQL に使うドライバ（pyproject.toml の psycopg[binary]）
POSTGRES_DRIVER = "psycopg"
_URL_SCHEME = re.compile(r"[A-Za-z][A-Za-z0-9+.-]*")
```

さっき足した `csrf` の行の下に、空行を 2 行あけて 3 行を足します。`POSTGRES_DRIVER` はドライバの名前です。名前を 1 か所に置けば、ドライバを替えるときにこの行だけを直せば済みます。

`_URL_SCHEME` はスキームとして読める形を表す正規表現です。`[A-Za-z]` は英字 1 文字、`[A-Za-z0-9+.-]*` は英字・数字・`+`・`.`・`-` が 0 文字以上続くことを表します。`postgres` や `mysql` はこの形に合い、`taro:pw@db` は `:` や `@` を含むので合いません。`re.compile` で一度形を組み立てておき、次の関数で使います。

```python
# filepath: app/__init__.py
# ◆ normalize_database_url の後に追加
def _postgres_url(database_url: str) -> str:
    # postgres:// は SQLAlchemy 1.4 で削除され、ドライバ名の無い postgresql:// は SQLAlchemy 2.0 では
    # 入れていない psycopg2 を選ぶ。どちらも postgresql+psycopg:// に書き換え、それ以外はエラーにする
    scheme, separator, rest = database_url.partition("://")
    if separator and scheme in ("postgres", "postgresql"):
        return f"postgresql+{POSTGRES_DRIVER}://{rest}"
    if separator and scheme == f"postgresql+{POSTGRES_DRIVER}":
        return database_url
    # "://" が無い URL では partition が URL 全体を scheme に返し、パスワードも含まれる。
    # スキームとして読める形（RFC 3986 の ALPHA *( ALPHA / DIGIT / "+" / "-" / "." )）の
    # ときだけ文面に入れる
    if separator and _URL_SCHEME.fullmatch(scheme):
        shown = f"スキーム {scheme!r} "
    else:
        shown = "値（スキームを読み取れない形）"
    raise ValueError(
        f"DATABASE_URL の{shown}には対応していません。"
        f"sqlite:/// か postgresql:// で始まる URL を設定してください。"
    )
```

Day 8 の `normalize_database_url` の下、`create_app` の上に足します。前後の空行は 2 行ずつです。Day 8 から VS Code が `_postgres_url` に付けていた波線が、ここで消えます。

`database_url.partition("://")` は、文字列を最初の `://` で 3 つに分けます。

| 渡した URL | `scheme` | `separator` | `rest` |
|-----------|----------|-------------|--------|
| `postgres://taro:pw@db…` | `'postgres'` | `'://'` | `'taro:pw@db…'` |
| `taro:pw@db…`（`://` が無い） | `'taro:pw@db…'`（全部） | `''`（空） | `''` |

関数は上から 3 通りに分かれます。

1. スキームが `postgres` か `postgresql` なら、`postgresql+psycopg://` に付け替えて返す
2. 初めから `postgresql+psycopg` なら、そのまま返す
3. どちらでもなければ `raise ValueError` で止める

3 の文面にスキームを入れるのは、どの URL が来たのかを読む人に知らせるためです。ただし `://` が無いと、表の 2 行目のように `scheme` に URL 全体が入ります。そのまま文面に入れると、エラーの記録にパスワードが残ります。そこで `_URL_SCHEME.fullmatch(scheme)` で「スキームとして読める形か」を確かめ、合わないときは中身を出さない文にします。`fullmatch` は文字列の最初から最後までが形に合うときだけ合格にするメソッドです。`{scheme!r}` は値を `'mysql'` のように引用符つきで入れる書き方です。

関数の中のコメントにある `RFC 3986 の ALPHA *( ALPHA / DIGIT / "+" / "-" / "." )` は、`_URL_SCHEME` と同じ形を別の書き方で書いたものです。RFC 3986 は URL の決まりを定めた文書で、この書き方はその文書の記法です。`ALPHA` は英字 1 文字、`DIGIT` は数字 1 文字、`/` は「どれか 1 つ」、`*( … )` は「括弧の中が 0 回以上続く」を表します。正規表現の `[A-Za-z][A-Za-z0-9+.-]*` と同じ意味で、作者が形の出どころを残したコメントです。

#### 確認方法

まず、URL の表に `/login` が載ったことを見ます。

```text
poetry run flask routes
```

```text
Endpoint    Methods    Rule
----------  ---------  -----------------------
main.index  GET        /
static      GET        /static/<path:filename>
user.login  GET, POST  /login
```

Day 4 で `flask routes` を打ったときには無かった `user.login` の行があります。`Methods` の欄が `GET, POST` なのは、Step 1 の `methods=["GET", "POST"]` のとおりです。

![flask routes に user.login が出た結果](./screenshots/day12/flask-routes.png)

次に `flask shell` で、Day 8 に `NameError` で止まった命令を打ち直します。

```text
poetry run flask shell
```

```text
>>> from app import normalize_database_url
>>> normalize_database_url("postgresql://taro:pw@db.example.com:5432/redmine", "どこでもよい")
'postgresql+psycopg://taro:pw@db.example.com:5432/redmine'
>>> normalize_database_url("postgres://taro:pw@db.example.com:5432/redmine", "どこでもよい")
'postgresql+psycopg://taro:pw@db.example.com:5432/redmine'
>>> normalize_database_url("mysql://taro:pw@db.example.com:3306/redmine", "どこでもよい")
Traceback (most recent call last):
  File "<console>", line 1, in <module>
  File "/Users/taro/projects/redmine-clone/app/__init__.py", line 47, in normalize_database_url
    return _postgres_url(database_url)
  File "/Users/taro/projects/redmine-clone/app/__init__.py", line 65, in _postgres_url
    raise ValueError(
    ...<2 lines>...
    )
ValueError: DATABASE_URL のスキーム 'mysql' には対応していません。sqlite:/// か postgresql:// で始まる URL を設定してください。
```

`postgresql://` も `postgres://` も、同じ `postgresql+psycopg://` の形になりました。`mysql://`（別の種類のデータベース）は 3 通りのどれにも当たらず、`ValueError` で止まりました。`File "…"` の場所はあなたのパソコンの `redmine-clone` の場所になり、Windows では `C:\Users\…` で始まります。

続けて、PostgreSQL の URL を渡したアプリを作ります。

```text
>>> from app import create_app, db
>>> pg = create_app({"SQLALCHEMY_DATABASE_URI": "postgres://taro:pw@db.example.com:5432/redmine"})
>>> pg.config["SQLALCHEMY_DATABASE_URI"]
'postgresql+psycopg://taro:pw@db.example.com:5432/redmine'
>>> with pg.app_context():
...     db.engine.url
...
postgresql+psycopg://taro:***@db.example.com:5432/redmine
```

`with` の行を打って Enter を押すと `...` が出ます。空白 4 つを打ってから `db.engine.url` を打ち、Enter を 2 回押します。`db.engine` はデータベースへの接続口で、作った時点では接続しません。`db.example.com` は本物の場所ではありません。それでもエラーは出ず、口ができました。ドライバの psycopg が読み込めたということです。データベースのパスワードの `pw` は `***` に隠して表示されます。本物の PostgreSQL につなぐのは、アプリを公開する Day です。確かめたら `exit()` で閉じます。

![flask shell で PostgreSQL の URL を書き換えた結果](./screenshots/day12/flask-shell-postgres.png)

#### 確認ポイント

- `flask routes` に `user.login  GET, POST  /login` の行が出る
- `postgres://` の URL が `postgresql+psycopg://` の形に変わる
- `db.engine.url` が `postgresql+psycopg://taro:***@db.example.com:5432/redmine` を返す

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `NameError: name 'CSRFProtect' is not defined` | 1 つ目のブロックの `from flask_wtf.csrf import CSRFProtect` が無い | `from flask_sqlalchemy import SQLAlchemy` の下に足す |
| `NameError: name 're' is not defined. Did you forget to import 're'?` | `import re` が無い | `import os` の下に足す |
| `flask routes` に `user.login` の行が無い | `app.register_blueprint(user_bp)` が無い | `app.register_blueprint(main_bp)` の下に足す |
| `NameError: name '_postgres_url' is not defined` | `_postgres_url` の `def` の行の綴りが違う | `def _postgres_url(database_url: str) -> str:` と見比べる（先頭の `_` を忘れやすい） |

### Step 4: ナビにログインを足す（8分）

`base.html` のナビの右側に「ログイン」のリンクを置きます。Day 10 で作った枠の、ログインしていない側（`{% else %}` と `{% endif %}` の間）に入れます。

```jinja
{# filepath: app/templates/base.html #}
{# ◆ ファイルを書き換え（... の行は残す） #}
            {# ... #}
            {% else %}
            <li class="nav-item"><a class="nav-link" href="{{ url_for('user.login') }}">ログイン</a></li>
            {% endif %}
            {# ... #}
```

`{# ◆ ファイルを書き換え（... の行は残す） #}` と `{# ... #}` は Day 10 と同じ印で、打ちません。`{% else %}` の行と `{% endif %}` の行の間に、`<li` で始まる 1 行を足します。行の先頭は `{% else %}` と同じ空白 12 個です。

`href="{{ url_for('user.login') }}"` は、Step 1 のビュー関数を指すエンドポイントの名前から `/login` を作ります。`nav-item` と `nav-link` は Bootstrap の class で、ナビの帯の中で文字のリンクとして並べます。

```mermaid
flowchart LR
    A["base.html<br>url_for('user.login')"] --> B{"user.login が<br>URL の表にあるか"}
    B -->|ある（Step 3 で登録した）| C["/login を書き込む"]
    B -->|無い| D["BuildError で<br>全部の画面が出ない"]
```

この行を Step 3 より後に書くのは、`base.html` がどの画面の外枠にもなるからです。`user_bp` を登録する前にこの行があると、`url_for` が URL を作れず、トップページもエラーの画面になります。

#### 確認方法

`flask shell` で、トップページの HTML に `/login` が入ることを確かめます。

```text
poetry run flask shell
```

```text
>>> from flask import render_template
>>> with app.test_request_context():
...     "/login" in render_template("main/index.html")
...
True
```

`app.test_request_context()` は Day 10 と Day 11 で使った「リクエストが 1 回届いている最中」の状態です。`render_template("main/index.html")` は `base.html` を外枠にしたトップページの HTML を文字列で返します。その中に `/login` があるので `True` です。`with` の中は Step 3 と同じく、空白 4 つを打ってから書き、Enter を 2 回押します。確かめたら `exit()` で閉じます。

#### 確認ポイント

- `{% else %}` と `{% endif %}` の間に `<li class="nav-item">` で始まる行がある
- `"/login" in render_template("main/index.html")` が `True` を返す

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `werkzeug.routing.exceptions.BuildError: Could not build url for endpoint 'user.logn'. Did you mean 'user.login' instead?` | `url_for` の中の名前を打ち間違えた（`'user.logn'` の部分に打った名前が出る） | `url_for('user.login')` に直す |
| `BuildError: Could not build url for endpoint 'user.login'. Did you mean 'static' instead?` | Step 3 の `app.register_blueprint(user_bp)` が無い | Step 3 の create_app のブロックを見直す |
| `False` が返る | リンクを `{% if … %}` と `{% else %}` の間に書いた | `<li` の行を `{% else %}` の下へ移す |

### Step 5: flask run で画面を開いて確かめる（10分）

ブラウザでログインに失敗する場合・合言葉の無い POST・成功する場合を順に試します。

#### ログインに使うユーザーを入れる

Day 11 の終わりに表のユーザーを消したので、表は空です。Day 10 と同じ打ち方で `taro` を 1 人入れます。

```text
poetry run flask shell
```

```text
>>> from app.models.user import User
>>> taro = User(name="taro", email="taro@example.com")
>>> taro.set_password("himitsu123")
>>> db.session.add(taro)
>>> db.session.commit()
>>> db.session.execute(db.select(User)).scalars().all()
[User('taro', 'taro@example.com')]
```

最後の行に `taro` が 1 人だけ出れば入りました。`exit()` で閉じます。`taro` は Day 13 からも使うので、今日は消しません。

#### 画面を開く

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
 * Debugger PIN: 129-099-455
```

Chrome か Edge で `http://127.0.0.1:5000/` を開きます。ナビの右端に「ログイン」が出ます。

![ナビの右端にログインのリンクが出たトップページ](./screenshots/day12/top-nav.png)

「ログイン」を押すと `http://127.0.0.1:5000/login` に移ります。白いカードに見出し「ログイン」と 2 つの入力欄、「ログインを記憶する」のチェック、赤いボタンが並びます。ナビの「ログイン」は薄い赤の面と赤い字に変わり、今いる画面だと分かります。

#### パスワードを間違える

メールアドレスに `taro@example.com`、パスワードに `machigai` と打って「ログイン」を押します。

![パスワードを間違えたときの知らせ](./screenshots/day12/login-error.png)

赤い枠で「メールアドレスまたはパスワードが正しくありません。Invalid credentials.」と出ます。後ろの英語は Step 1 の `flash` の文にそのまま書いてある部分で、「認証の情報が正しくない」という意味です。URL は `/login` のままです。Step 1 の 3 つ目のブロックの `flash` が積んだ知らせを、同じ POST の返事の画面で `base.html` が出しました。メールアドレスの欄には打った値が残り、パスワードの欄は空に戻ります。`PasswordField` は、送られた値を画面に書き戻さない欄だからです。

#### 合言葉を消して送る

CSRF の保護が働くところを見ます。今の画面で F12 を押して開発者ツール（Day 3 で使った、ブラウザの中身を調べる画面）を開き、上の「Elements」（要素）のタブを選びます。Ctrl+F（macOS は Command+F）で `csrf_token` を探すと、次の行が見つかります。

```text
<input id="csrf_token" name="csrf_token" type="hidden" value="ImI3MGQ1YjVh…">
```

`value` の中身は画面を開くたびに変わる合言葉です。この行を右クリックし、「Delete element」（要素を削除）を選びます。パスワードに `himitsu123` と打って「ログイン」を押します。

![合言葉の無い POST を断った画面](./screenshots/day12/csrf-missing.png)

`Bad Request` と `The CSRF token is missing.`（CSRF トークンがありません）の画面になりました。パスワードは正しいのに、ビュー関数まで届かずに 400 で断られています。悪いサイトから送られたフォームも、この形で断られます。ブラウザの戻るボタンでは合言葉が消えたままの画面に戻ることがあるので、アドレスバーに `http://127.0.0.1:5000/login` を打って開き直します。

#### 正しいパスワードでログインする

メールアドレスに `taro@example.com`、パスワードに `himitsu123` と打って「ログイン」を押します。

![ログインしてトップページに移った画面](./screenshots/day12/login-success.png)

トップページに移り、緑の枠で `おかえりなさい、taroさん！` と出ます。ナビの右端の「ログイン」は消えました。Day 10 の枠の `{% if current_user.is_authenticated %}` の側が選ばれ、その中身はまだ何も無いからです。ログアウトのリンクは Day 13 で足します。taro でログインしたままの状態は、アプリを止めても、ブラウザを閉じても残ることがあります。Day 13 では、最初の Step で書くログアウトの URL を開いて抜けてから先へ進みます。

続けてアドレスバーに `http://127.0.0.1:5000/login` を打って開きます。ログイン中なので、Step 1 の最初の 2 行がトップページへ送り返します。

#### ターミナルの記録を読む

ターミナルには次の行が増えています。

```text
127.0.0.1 - - [31/Oct/2026 06:42:33] "GET / HTTP/1.1" 200 -
127.0.0.1 - - [31/Oct/2026 06:42:34] "GET /favicon.ico HTTP/1.1" 404 -
127.0.0.1 - - [31/Oct/2026 06:42:34] "GET /login HTTP/1.1" 200 -
127.0.0.1 - - [31/Oct/2026 06:42:34] "POST /login HTTP/1.1" 200 -
127.0.0.1 - - [31/Oct/2026 06:42:35] "POST /login HTTP/1.1" 400 -
127.0.0.1 - - [31/Oct/2026 06:42:35] "GET /login HTTP/1.1" 200 -
127.0.0.1 - - [31/Oct/2026 06:42:35] "POST /login HTTP/1.1" 302 -
127.0.0.1 - - [31/Oct/2026 06:42:35] "GET / HTTP/1.1" 200 -
127.0.0.1 - - [31/Oct/2026 06:42:35] "GET /login HTTP/1.1" 302 -
127.0.0.1 - - [31/Oct/2026 06:42:35] "GET / HTTP/1.1" 200 -
```

![flask run の記録](./screenshots/day12/flask-run.png)

| 行 | 何が起きたか |
|----|-------------|
| `POST /login` → `200` | パスワード違い。画面を返し直した |
| `POST /login` → `400` | 合言葉が無いので `CSRFProtect` が断った |
| `POST /login` → `302` と次の `GET /` | ログインできたので、`redirect` でトップページへ送った。ブラウザが自分で `/` を開き直した |
| `GET /login` → `302` と次の `GET /` | ログイン中の人が `/login` を開いたので、トップページへ送り返した |

`302` の次の行が必ず `GET /` になっています。時刻はあなたの画面と違います。`redirect` は「次はここを開いて」と返すだけで、開き直すのはブラウザです。確かめたら Ctrl+C でアプリを止めます。

#### 確認ポイント

- `http://127.0.0.1:5000/login` に見出し「ログイン」・メールアドレスの欄・パスワードの欄が出て、ナビに「ログイン」のリンクがある
- 開発者ツールの Elements に `name="csrf_token"` の行が 1 つある
- パスワードを間違えると赤い枠の知らせが出て、合言葉を消して送ると `The CSRF token is missing.` が出る
- 正しいパスワードでトップページに移り、見出し `Redmine Clone` の上に `おかえりなさい、taroさん！` が出る

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| 正しいパスワードでも「メールアドレスまたはパスワードが正しくありません。Invalid credentials.」が出る | `taro` を表に入れていない | この Step の最初の `flask shell` の 6 行を打つ |
| 合言葉を消していないのに `The CSRF token is missing.` が出る | `login.html` に `{{ form.hidden_tag() }}` の行が無い | Step 2 のテンプレートの 6 行目と見比べる |
| `The CSRF session token is missing.` が出る | `.env` の `SECRET_KEY` を変えて起動し直した後に、前から開いていた画面で送った | アドレスバーに `http://127.0.0.1:5000/login` を打って開き直してから送る |
| `jinja2.exceptions.TemplateNotFound: login.html` | `render_template` の中を `"user/login.html"` ではなく `"login.html"` と書いた | Step 1 の `return render_template("user/login.html", form=form)` と見比べる |
| `Address already in use` | 別のターミナルで `flask run` が動いたままになっている | そのターミナルで Ctrl+C を押して止める |

### Step 6: git add と git commit でこの Day の終わりを残す（3分）

今日の変更を記録します。先に `git status` で変わったファイルを見ます。

```text
git status
```

```text
On branch main
Changes not staged for commit:
  (use "git add <file>..." to update what will be committed)
  (use "git restore <file>..." to discard changes in working directory)
	modified:   app/__init__.py
	modified:   app/templates/base.html

Untracked files:
  (use "git add <file>..." to include in what will be committed)
	app/routes/user.py
	app/templates/user/

no changes added to commit (use "git add" and/or "git commit -a")
```

`modified:` は前の記録から書き換えたファイル、`Untracked files:` の下は新しく作ったファイルです。`instance/site.db` に入れた `taro` は `.gitignore` で記録から外れているので、ここには出ません。

```mermaid
flowchart LR
    A["user.py・login.html<br>__init__.py・base.html"] -->|git add .| B["次の記録に入れるもの"]
    B -->|git commit| C["今日の記録"]
```

```text
git add .
git commit -m "ログイン画面とPostgreSQLのURLの書き換えを足す"
git log --oneline -1
```

```text
[main 461c76a] ログイン画面とPostgreSQLのURLの書き換えを足す
 4 files changed, 119 insertions(+)
 create mode 100644 app/routes/user.py
 create mode 100644 app/templates/user/login.html
461c76a ログイン画面とPostgreSQLのURLの書き換えを足す
```

`4 files changed, 119 insertions(+)` は、4 つのファイルに足した 119 行です。空行も 1 行に数えるので、上の「写すコードが 106 行」より多くなります。先頭の 7 文字はあなたの画面では違う文字になります。

![git status から git log までの結果](./screenshots/day12/git-commit.png)

#### 確認ポイント

- `git log --oneline -1` に `ログイン画面とPostgreSQLのURLの書き換えを足す` が出る
- `git status` を打ち直すと `nothing to commit, working tree clean` が出る

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `git log --oneline -1` に昨日のメッセージが出る | `git commit` の前に `git add .` を打たなかった | `git add .` を打ってから `git commit` を打ち直す |
| `git status` の一覧に `instance/` が出る | 配布の `.gitignore` を書き換えたか消した | 配布の ZIP から `.gitignore` を `redmine-clone` の直下へ戻す |

## 今日手に入れたもの

ブラウザでログインできるようになりました。画面を開く GET と、値を送る POST を 1 つのビュー関数で受け、成功したら `redirect` でトップページへ送ります。パスワードが違えば `flash` の知らせを出して画面を返し直します。

POST には合言葉が要るようになりました。自分の画面から送られたリクエストだけを受け付けます。合言葉を消して送ると 400 で断られることも、自分の手で確かめました。

`DATABASE_URL` に `postgres://` や `postgresql://` の URL が来ても、`postgresql+psycopg://` に直してドライバ付きで接続口を作れます。アプリを公開する日に、コードを直す必要はありません。

## 今日学んだ用語

| 用語 | 意味 |
|------|------|
| CSRF | 別のサイトから、ログイン中の人のブラウザにリクエストを偽って送らせる攻撃 |
| CSRF トークン | 自分の画面にだけ入れる合言葉。`form.hidden_tag()` が見えない入力欄として出す |
| `CSRFProtect` | アプリに届く POST を全部、ビュー関数より先に確かめる部品。合言葉が無ければ 400 で断る |
| `url_for("エンドポイント")` | エンドポイントの名前から URL を作る関数 |
| `redirect(URL)` | ブラウザに「次はこの URL を開いて」と返す関数。ステータスコードは 302 |
| `flash(文, 種類)` | 次に表示する画面に 1 回だけ出す知らせを積む関数 |
| オープンリダイレクト | 自分のサイトの転送（`redirect`）を使って、外のサイトへ人を送られてしまう弱点。`next` をこのサイトの中のパスに限って防ぐ |
| `isprintable()` | 文字列が画面に表示できる文字だけでできていれば `True` を返すメソッド。タブや改行が入ると `False` |
| PostgreSQL | サーバーで動かすデータベース。アプリはネットワーク越しに URL で接続する |
| スキーム | URL の `://` より前の、URL の種類を表す部分 |
| ドライバ | Python から特定のデータベースと話すための部品。PostgreSQL には psycopg を使う |
| 正規表現 | 文字の並びの形を記号で書いたもの。`re.compile` で組み立て、`fullmatch` で合うかを調べる |

## 理解チェック

今日書いたコードと出た結果を思い出しながら答えてみてください。答えは各問のすぐ下にあります。

**Q1. ログインに成功したとき、`render_template` で画面を返さずに `redirect` でトップページへ送るのはなぜですか。**

A. POST の返事で画面を返すと、再読み込みが同じ POST の送り直しになるからです。302 でトップページへ送れば、ブラウザが最後に開いたのは GET の `/` になり、再読み込みしても何も送り直しません。

**Q2. 開発者ツールで `csrf_token` の入力欄を消してから正しいパスワードで送ると、ログインできますか。**

A. できません。`CSRFProtect` がビュー関数より先に POST を確かめ、`400 Bad Request` と `The CSRF token is missing.` で断ります。パスワードを照らし合わせる行までは進みません。

**Q3. `DATABASE_URL` に `postgres://taro:pw@db.example.com:5432/redmine` が入っていると、アプリは何という URL でデータベースの接続口を作りますか。**

A. `postgresql+psycopg://taro:pw@db.example.com:5432/redmine` です。`_postgres_url` がスキームの `postgres` を `postgresql+psycopg` に付け替えます。

## 次回予告

明日はユーザー登録の画面と、ログアウト、パスワード変更の画面を作ります。どれも今日の `user.py` に関数を足し、Day 11 の `RegistrationForm` と `PasswordChangeForm` を使います。

ログインの要るページを開いた人をログインの画面へ送る `login_required` も使い始めます。今日の `login` の中にある `next` を読む行が、そこで働きます。

---

## 次に読むもの

- 前の日: [Day 11](./day11_ログイン・登録・パスワード変更のフォームクラスを作る.md)
- 次の日: [Day 13](./day13_ユーザー登録・ログアウト・プロフィール.md)
- 最初の日: [Day 1](./day01_ターミナルを開きPythonを入れて値と変数を試す.md)

<!-- textlint-disable ja-technical-writing/ja-no-mixed-period, ja-technical-writing/no-doubled-conjunction, ja-technical-writing/no-exclamation-question-mark -->

---

## 奥付

| | |
|---|---|
| タイトル | Day 12: ログインと、本番の PostgreSQL の URL |
| 著者 | 磯貝光佑 |
| 版 | 第1版（2026年10月31日） |

© 2026 磯貝光佑

本書は購入者個人の利用に限ります。本書に掲載されたコードの写経、および自分のプロジェクトへの転用・改変は自由です。本書（PDF・Markdown）および付属コードの再配布・転売・第三者との共有は、形態を問わず禁止します。

<!-- textlint-enable ja-technical-writing/ja-no-mixed-period, ja-technical-writing/no-doubled-conjunction, ja-technical-writing/no-exclamation-question-mark -->
