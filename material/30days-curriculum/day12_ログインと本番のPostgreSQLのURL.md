# Day 12: ログインと、本番の PostgreSQL の URL

昨日はログインのフォームクラス `LoginForm` を書きました。`flask shell` の中では送信をまねて判定の結果を見ました。今日はそのクラスを使う本物のログインの画面を作ります。メールアドレスとパスワードを打って「ログイン」を押すとトップページへ移ります。そこに `おかえりなさい、taroさん！` と出るところまでが今日の範囲です。

アプリを公開するときに使うデータベースの準備もします。Day 8 で `normalize_database_url` の最後の行が呼んでいた `_postgres_url` を今日やっと書きます。

## 今日のゴール

Day 12 を終えるとブラウザの `http://127.0.0.1:5000/login` でログインできるようになります。パスワードを間違えると赤い枠の知らせが出ます。正しければトップページへ移ります。本番用の `postgres://` で始まる URL をアプリが使える形に書き換えられることも `flask shell` で確かめます。

![今日作るログインの画面](./screenshots/day12/login.png)

- [ ] ログインのビュー関数 `login` と `user_bp` を書く
- [ ] ログインの画面のテンプレートを書く
- [ ] `create_app` に CSRF の保護と `user_bp` をつなぐ
- [ ] PostgreSQL の URL を書き換える関数を足す
- [ ] ナビに「ログイン」のリンクを足す
- [ ] ブラウザでログインに失敗する場合と成功する場合を試す
- [ ] 今日の変更を commit にする

## なぜこれをやるのか

ログインの画面に見えるのは入力欄 2 つとボタン 1 つです。ところが裏では 3 つのことが起きます。届いた値を確かめる・表のユーザーとパスワードを照らし合わせる・ログインの状態を Cookie に覚えるの 3 つです。値の確かめは Day 11 のフォームクラスが、照らし合わせは Day 10 の `check_password` が、Cookie は Day 10 の Flask-Login が受け持ちます。今日書くビュー関数は 3 つの部品を順番に呼ぶ役目です。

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

データベースの URL を読む `normalize_database_url` は Day 8 から `app/__init__.py` にあります。PostgreSQL の URL が来たら `_postgres_url` を呼ぶ形です。ところが `_postgres_url` がまだ無いので今は `postgres://` の URL を渡すと `NameError` で止まります。今日は Step 3 で CSRF の保護を足すために同じ `app/__init__.py` を開きます。そのときにこの穴も埋めます。公開の日には URL を 1 つ設定すれば手元と同じコードが本番のデータベースにつながります。

### 新しく学ぶ概念

| 概念 | 読み方 | 役割 | 例え |
|------|--------|------|------|
| CSRF と対策 | シーサーフ | 別のサイトの画面からログイン中のあなたのブラウザに勝手にフォームを送らせる攻撃。対策は自分の画面だけに入れた合言葉（CSRF トークン）が届いた POST しか受け付けないこと | 学校の提出箱。先生が配った用紙には印が押してある。印の無い用紙は誰が出しても受け取らない |
| `url_for` と `redirect` | ユーアールエル・フォー、リダイレクト | `url_for` はエンドポイントの名前から URL を作る。`redirect` はブラウザに「次はこの URL を開いて」と返す（ステータスコード 302） | 店の案内係。売り場の名前を言えば場所を教えてくれる。「あちらのレジへどうぞ」と次の場所へ送り出しもする |
| PostgreSQL と `DATABASE_URL` | ポストグレスキューエル | サーバーで動かすデータベース。アプリは `DATABASE_URL` に書いた URL で接続する。Python から話すにはドライバ（PostgreSQL と話すための部品。このアプリでは psycopg）が要る | SQLite は机の引き出し、PostgreSQL は図書館。図書館へは住所と利用者の番号とパスワードを書いた紙（URL）を持って行く。中では受付（ドライバ）を通して本を借りる |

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

表の分は手を動かす時間です。今日は写すコードが 120 行あります。CSRF と PostgreSQL の説明を読む時間も長くなります。エラーを直す時間と合わせて 45 分ほどを足してください。全部で約 132 分です。2 回に分けるなら Step 3 の前で区切れます。

### Step 1: user_bp と login を書く（30分）

ログインの画面の URL `/login` を受け持つビュー関数 `login` を書きます。ユーザーにかかわる画面（ログイン・登録・プロフィール・パスワード変更）は `user_bp` という Blueprint（Day 6 で作ったルートのまとまり）に集めます。登録・ログアウト・プロフィール・パスワード変更は Day 13 で同じファイルに足します。

#### ファイルを作る場所

VS Code の左の一覧で `app/routes` を右クリックします。`New File...` を選んで `user.py` と打ちます。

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

`app/forms/user.py` と同じ名前でも置き場が違うので別のファイルです。`forms` はフォームの決まり、`routes` は URL ごとの処理を置く場所です。

#### 1 つ目のブロック: 読み込む部品と user_bp

作った `user.py` に次の内容を書きます。1 行目の `# filepath:` の行は打ちません。

```python
# filepath: app/routes/user.py
# -*- coding: utf-8 -*-

from urllib.parse import urlsplit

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

最初の `# -*- coding: utf-8 -*-` は「このファイルの文字は UTF-8 で書いてある」と Python に伝えるコメントです。今の Python は書かなくても UTF-8 として読みます。古い Python に合わせて書く習慣が残った行です。この行の有る無しで動きは変わりません。

import は空行で 3 つの組に分けています。1 つ目の `urllib.parse` は標準ライブラリ（Python を入れたときに最初から付いてくる部品）なので `poetry add` で入れなくても使えます。2 つ目の組は `flask` のように後から入れた部品、3 つ目の組は `app` で始まる自分のファイルです。この順に並べておけば部品の出どころを上から読んで分かります。

| 読み込むもの | 今日の使い道 |
|-------------|-------------|
| `urlsplit` | ログインの後に送る先がこのアプリの中のページかを調べる |
| `Blueprint` | `user_bp` を作る |
| `flash` | 「おかえりなさい」のような 1 回だけ出す知らせを積む |
| `redirect`・`url_for` | 別の画面へ送る・エンドポイントの名前から URL を作る |
| `render_template`・`request` | 画面を返す・URL の `?` の後ろの値を読む |
| `current_user`・`login_user` | ログイン中の人を見る・ログインの状態を Cookie に覚える |
| `db`・`LoginForm`・`User` | 表を探す・届いた値を確かめる |

残りの 7 つは今日は使いません。`abort`・`login_required`・`logout_user`・`check_password_hash`・`generate_password_hash`・`PasswordChangeForm`・`RegistrationForm` です。`abort` 以外の 6 つは Day 13 でこのファイルに登録・ログアウト・プロフィール・パスワード変更を足すときに使います。`abort` を使い始めるのは Day 25 です。VS Code が薄い色で出してもそのまま進みます。

`Blueprint("user", __name__)` の `"user"` は Blueprint の名前です。このファイルの関数のエンドポイントは `user.関数の名前` になります。`login` 関数なら `user.login` です。Day 10 で `login_manager.login_view = "user.login"` と書いたのはこの名前を先に決めていたからです。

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

`# ◆ user_bp を置き換え` は「`user_bp` の行（真上のコメントを含む）をブロックの中身で置き換える」という印です。この行は打ちません。最初の 2 行は 1 つ目のブロックと同じです。その下に空行を 2 行あけて `login` を書きます。

`methods=["GET", "POST"]` が今日の新しい部分です。Day 6 の `main_bp` のトップページは GET だけでした。ログインの画面は 2 通りの注文を受けます。画面を開くときの GET と、ボタンを押して値を送るときの POST です。1 つの関数が両方を受けて `form.validate_on_submit()` で分けます。

| 注文 | `validate_on_submit()` | 通る行 |
|------|------------------------|--------|
| GET（画面を開いた） | `False`（Day 11 で見たとおり GET では確かめない） | 最後の `render_template` で空の画面を返す |
| POST で決まりを満たさない | `False` | 最後の `render_template` でエラーの文つきの画面を返す |
| POST で決まりを満たす | `True` | `if` の中でユーザーを探す |

関数の最初の 2 行はもうログインしている人がこの画面を開いたときの行です。`redirect(url_for("main.index"))` は「トップページへ移って」という返事です。`url_for("main.index")` が `/` を作り、`redirect` がブラウザに「次は `/` を開いて」と返します。ブラウザは自分で `/` を開き直します。

ユーザーを探す行は Day 9 の `db.select(User).filter_by(…)` と同じ形です。`scalar_one_or_none()` は見つかれば `User` を 1 つ、見つからなければ `None` を返します。メールアドレスに付けた `.strip().lower()` は前後の空白を取って大文字を小文字にそろえる処理です。Day 11 の `RegistrationForm` も同じ形で表を探しています。Day 13 で作る登録でもメールアドレスを小文字にそろえてから保存します。だからログインでも小文字にしてから探します。`Taro@Example.com` と打っても `taro@example.com` の人が見つかります。

#### 3 つ目のブロック: ログインできないときの知らせ

探した結果を見てログインできない 2 つの場合に知らせを出します。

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

`# ◆ login を置き換え` と `# ...` の 2 行は「`login` の中の `).scalar_one_or_none()` より上の行を今のまま残す」という意味です。`).scalar_one_or_none()` の行の下に空行を 1 行あけて `if` から `elif` の `flash` の閉じ括弧までを足します。最後の `return` の行は 2 つ目のブロックのままです。

`flash(文, 種類)` は次に表示する画面に 1 回だけ出す知らせを積む関数です。Day 7 で読んだ `base.html` の `get_flashed_messages` の行がこれを取り出します。種類が `"error"` なら赤い枠（`alert-danger`）で出します。

2 つの文の最後には英語の `Invalid credentials.`（ログインの情報が正しくない）と `Account is inactive.`（アカウントが無効）が付いています。どちらも前の日本語の文を英語で言い直したものです。画面にもこのまま出ます。英語の部分を消してもアプリの動きは変わりません。それでも本文のコードとそろえておけば後の Day で見比べるときに迷いません。だからこのまま写します。

```mermaid
flowchart TB
    A["user を探した結果"] --> B{"user is None<br>または パスワードが違う"}
    B -->|はい| C["flash: メールアドレスまたは<br>パスワードが正しくありません"]
    B -->|いいえ| D{"user.is_active が False"}
    D -->|はい| E["flash: アカウントが<br>無効化されています"]
    D -->|いいえ| F["4 つ目のブロックで書く<br>ログインする"]
```

メールアドレスが見つからない場合とパスワードが違う場合はわざと同じ文にしています。「そのメールアドレスは登録されていません」と答えるアプリでは他人が適当なメールアドレスを打って「この人はこのアプリを使っている」と調べられます。`user` が `None` のまま `user.check_password(…)` を呼ぶと `AttributeError` で止まります。だから `is None` を先に確かめます。`or` は左が `True` なら右を実行しません。

`is_active` は Day 8 で作った列です。Day 10 で見たとおり `False` の人は `login_user` でログインできません。その前に理由を知らせます。

#### 4 つ目のブロック: ログインして別の画面へ送る

最後にログインできる場合を書きます。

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

`elif` から `"error",` と `)` までの 5 行は 3 つ目のブロックと同じです。その下に `else:` から `return redirect(…)` までの 4 行を足します。`else:` の行の先頭は `if`・`elif` の行と同じ空白 8 つです。

`login_user(user, remember=…)` は Day 10 の `flask shell` で試した関数です。ログインの状態をセッションの Cookie に書きます。`remember` は画面の「ログインを記憶する」のチェックの値です。`True` ならブラウザを閉じてもログインが続く別の Cookie も渡します。

ログインできたら画面を返さずに `redirect` でトップページへ送ります。`url_for` と `redirect` をここで使う理由は再読み込みにあります。POST の返事で画面を返すとブラウザの再読み込み（F5）が「同じ POST をもう 1 回送る」操作になります。ブラウザは「フォームを再送信しますか」と聞いてきます。302 でトップページへ移しておけばブラウザが最後に開いたのは GET の `/` になります。再読み込みしても何も送り直しません。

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

`"/"` と直接書かずに `url_for("main.index")` を使えば URL を後で変えてもこの行を直さずに済みます。エンドポイントの名前さえ合っていれば `url_for` が今の URL を探してきます。

#### 5 つ目のブロック: 戻り先の next を確かめてから送る

ログインの後にいつもトップページへ送ると困る場面があります。Day 13 ではログインしていない人がログインの要るページ（例: `/profile`）を開いたときの動きを作ります。Flask-Login がその人を `/login?next=%2Fprofile` へ送ります（`%2F` は URL の中で `/` を表す書き方）。ログインの後で `/profile` へ戻せば開きたかったページにそのまま着きます。この戻り先を読む行を足します。

```python
# filepath: app/routes/user.py
# ◆ login を置き換え
# ...
            flash(f"おかえりなさい、{user.name}さん！", "success")

            # ログイン後のリダイレクト先を決定
            # next はこのサイトの中のパス（/ で始まる）だけ使う。https://… や //… を通すと、
            # このログイン画面が外のサイトへ飛ばす踏み台になる（オープンリダイレクト）。
            # urlsplit はブラウザと同じくタブと改行を捨てて読むので "/\t/…" も外と分かる。
            # \ はブラウザが / と読むので断る
            next_page = request.args.get("next", "")
            if (
                next_page.startswith("/")
                and not urlsplit(next_page).netloc
                and "\\" not in next_page
            ):
                return redirect(next_page)
            return redirect(url_for("main.index"))

    return render_template("user/login.html", form=form)
```

`flash(f"おかえりなさい…` の行は 4 つ目のブロックと同じです。その下に空行を 1 行入れます。続けてコメントの 5 行から `return redirect(next_page)` までを足します。最後の 2 つの `return` は 4 つ目のブロックのままです。

`request.args.get("next", "")` は URL の `?` の後ろの値を読む書き方です。Day 11 で見ました。2 つ目の `""` は `next` が無いときの代わりの値です。書かないと `None` が返ります。すると次の `next_page.startswith("/")` が `AttributeError` で止まります。

`next` の値は URL に書いてあるだけなので誰でも好きな値にできます。悪い人が `http://127.0.0.1:5000/login?next=https://evil.example/login` というリンクをメールで送ってきたとします。開いた人が本物のログインの画面でログインすると `redirect` が `https://evil.example/login` へ送ります。そこに本物そっくりの「パスワードが違います」の画面があったとします。もう一度打ったパスワードは悪い人に届きます。自分のサイトの `redirect` を外のサイトへ飛ばす踏み台に使われるこの穴をオープンリダイレクトと呼びます。

そこで `if` の 3 つの条件が全部 `True` のときだけ `next` へ送ります。それ以外はトップページへ送ります。条件が長いので `(` と `)` で囲んで 3 行に分けています。括弧の中なら Python は改行をまたいでも 1 つの式として読みます。

| 条件 | 断る値の例 | 断る理由 |
|------|-----------|---------|
| `next_page.startswith("/")` | `https://evil.example/` | このアプリの中のページは必ず `/` で始まる |
| `not urlsplit(next_page).netloc` | `//evil.example/` | `/` で始まっていてもブラウザは `//` で始まる URL を `https:` を省いた外のサイトと読む |
| `"\\" not in next_page` | `/\evil.example/` | ブラウザは `\` を `/` と読み替える。だから `//evil.example/` と同じになる |

`urlsplit` は URL をスキーム・`netloc`（サーバーの名前の部分）・パスなどに分ける関数です。`/projects` の `netloc` は空の文字列です。`//evil.example/` の `netloc` は `evil.example` です。Python の文字列の中では `\` が次の文字と組んで特別な意味を持ちます。そこで `\` 1 文字は `"\\"` と 2 つ重ねて書きます。コメントの 3 行目は `/` の後ろにタブ（`\t`）を挟んだ値の話です。ブラウザはタブを捨てて `//evil.example/` と読みます。`urlsplit` も同じくタブを捨ててから分けます。だからこの値も断れます。

`next` を付けて `/login` へ送るのは Day 13 で使い始める `login_required`（Flask-Login の部品）です。ナビの「ログイン」は `next` の付かない `/login` を開きます。だから今日はログインした後いつもトップページへ移ります。

#### 確認方法

`user_bp` はまだアプリに登録していないのでブラウザでは開けません（登録は Step 3）。今は `flask shell` でファイルが Python として読めることだけを確かめます。

```text
poetry run flask shell
```

```text
>>> from app.routes.user import user_bp, login, urlsplit
>>> user_bp.name
'user'
>>> login
<function login at 0x7f685681d9b0>
>>> urlsplit("/projects").netloc
''
>>> urlsplit("//evil.example/").netloc
'evil.example'
```

`import` が何も出さずに終われば打ち間違いはありません。`urlsplit` も `user.py` から取り出せました。1 つ目のブロックの `from urllib.parse import urlsplit` も写せています。`0x7f68…` の数字はあなたの画面では違う値になります。

最後の 2 行は 5 つ目のブロックの 2 つ目の条件を試しています。`/projects` の `netloc` は空なので通ります。`//evil.example/` は `evil.example` が出るので断ります。確かめたら `exit()` で閉じます。

#### 確認ポイント

- `from app.routes.user import user_bp, login, urlsplit` がエラーを出さない
- `user_bp.name` が `'user'` を返す
- `urlsplit("//evil.example/").netloc` が `'evil.example'` を返す

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `ImportError: cannot import name 'LoginFrom' from 'app.forms.user'` | `LoginForm` の綴りが違う | `from app.forms.user import LoginForm, PasswordChangeForm, RegistrationForm` と見比べる |
| `ImportError: cannot import name 'urlsplit' from 'app.routes.user'` | 1 つ目のブロックの `from urllib.parse import urlsplit` が無い | `# -*- coding: utf-8 -*-` の下に空行をはさんで足す |
| `IndentationError: unindent does not match any outer indentation level` | `else:` の行の空白が `if` と `elif` の行と違う | `if`・`elif`・`else` の 3 行の先頭を空白 8 つにそろえる |
| `SyntaxError: '(' was never closed` | `flash(` の後ろの `)` の行か、`if (` に対応する `):` の行を写し忘れた | 3 つ目と 4 つ目のブロックの `flash(` から `)` までの 4 行と、5 つ目のブロックの `if (` から `):` までの 5 行を見比べる |

### Step 2: ログイン画面を書く（17分）

Step 1 の `login` が `render_template("user/login.html", form=form)` で返すテンプレートを書きます。入力欄の HTML はフォームから出させます。Day 11 の `flask shell` で `form.email()` が作ったのと同じものです。

#### ファイルを作る場所

`app/templates` を右クリックして `New Folder...` を選びます。名前は `user` と打ちます。次に `user` を右クリックして `New File...` を選びます。名前は `login.html` と打ちます。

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

`main/index.html` と同じく Blueprint の名前のフォルダに分けます。Day 13 の登録・プロフィール・パスワード変更の画面もこのフォルダに置きます。

#### テンプレートを書く

1 行目の `{# filepath: … #}` の行は打ちません。

```jinja
{# filepath: app/templates/user/login.html #}
{% extends "base.html" %} {% block title %}ログイン{% endblock %} {% block
content %}
<div class="container mt-4" style="max-width: 32rem">
  <h1 class="h3 mb-3">ログイン</h1>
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
    <button type="submit" class="btn btn-primary">ログイン</button>
  </form>
</div>
{% endblock %}
```

最初の 2 行は折り返し方が変わっています。1 行目は `{% block` で終わり、2 行目は `content %}` で始まります。Jinja は `{%` と `%}` の間の改行を空白と同じに読みます。だから `{% block content %}` と 1 行で書いたのと同じ意味です。この形は完成したコードを整形の道具にかけたときの折り返しです。`{% block content %}` を 1 行で書いても動きます。ただ改行の位置もそのまま写しておくと本文と見比べやすくなります。

`{% extends "base.html" %}` と `{% block %}` は Day 6 の継承です。`title` の block はタブの文字を「ログイン」にします。`content` の block には画面の中身を書きます。

| 部分 | 意味 |
|------|------|
| `<form method="POST" action="{{ url_for('user.login', next=request.args.get('next')) }}">` | ボタンを押したら入力を POST で `/login` へ送る。今の URL に `next` があれば送り先にも付ける |
| `{{ form.hidden_tag() }}` | 画面に見えない入力欄を出す。中身は CSRF トークン（合言葉） |
| `{% for field in [form.email, form.password] %}` | メールアドレスとパスワードの 2 つの欄に同じ HTML を繰り返す |
| `{{ field.label(class="form-label") }}` | 欄の見出し（`<label>`）。文字は `LoginForm` に書いた「メールアドレス」など |
| `{{ field(class="form-control", required=True) }}` | 入力欄（`<input>`）。`class` と `required` を足して出す |
| `{% for error in field.errors %}` | その欄が決まりを満たさなかったときの文を赤い小さな字で出す |

`field(…)` の括弧の中に書いた `class="form-control"` は出てくる `<input>` にそのまま属性として付きます。Bootstrap の `form-control` は入力欄を横いっぱいの枠にする class です。`required=True` は `required` 属性になります。空のまま押すとブラウザが送る前に止めます。サーバーの `DataRequired()` と二重の確かめです。それでもブラウザで止まれば注文を 1 回減らせます。

`action` に書いた `next=request.args.get('next')` は Step 1 の 5 つ目のブロックに `next` を届けるための引数です。ブラウザは `action` に書いた URL へ POST を送ります。ここで `next` を落とした場合を考えます。`/login?next=%2Fprofile` で画面を開いても POST は `/login` に届きます。すると `login` の中の `request.args.get("next", "")` は空になります。ログインした人はいつもトップページへ移ります。`url_for` は URL の決まりに無い名前の引数を `?` の後ろに付けます。`next` が `/projects` なら `/login?next=/projects` を作ります。`next` が無い（`None` の）ときは `?next=` を付けずに `/login` だけを作ります。

`form.hidden_tag()` の 1 行が無ければ Step 5 で自分の画面から送った POST も 400 で断られます。Day 11 では画面を通らずに送ったので `csrf_token` が無いと断られました。この 1 行は画面を開くたびに合言葉を作って `<input type="hidden" name="csrf_token" value="…">` として埋め込みます。合言葉がどう攻撃を防ぐかは Step 3 で説明します。

ログインのボタンは `<button>` を直接書いています。Day 11 で `LoginForm` に送信ボタンの欄を作らなかったのはこのためです。

#### 確認方法

テンプレートの中の `url_for('user.login', …)` は Step 3 で `user_bp` を登録するまで URL を作れません。今は Jinja がファイルを文法として読めるかだけを確かめます。

```text
poetry run flask shell
```

```text
>>> app.jinja_env.get_template("user/login.html")
<Template 'user/login.html'>
```

`get_template` はテンプレートを探して文法を読みます。中の `{{ }}` はまだ実行しません。`<Template 'user/login.html'>` が出れば置き場と `{% %}` の組み合わせは合っています。確かめたら `exit()` で閉じます。

#### 確認ポイント

- `app/templates/user/login.html` がある
- `app.jinja_env.get_template("user/login.html")` が `<Template 'user/login.html'>` を返す

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `jinja2.exceptions.TemplateNotFound: user/login.html` | `user` フォルダを `templates` の外に作ったか、ファイルの名前が違う | `app/templates/user/login.html` の場所と名前に直す |
| `jinja2.exceptions.TemplateSyntaxError: Unexpected end of template. Jinja was looking for the following tags: 'endblock'.` で始まる文 | 最後の `{% endblock %}` が無い | ファイルの最後に `{% endblock %}` を足す |
| `TemplateSyntaxError: Encountered unknown tag 'endblock'. You probably made a nesting mistake.` で始まり `looking for 'endfor' or 'else'` を含む文 | `{% endfor %}` の行を 1 つ写し忘れた | 2 つの `{% for … %}` の下に `{% endfor %}` が 1 つずつあるか見比べる |
| `TemplateSyntaxError: Encountered unknown tag 'endfor'.` で始まる文 | `{% for … %}` の行を写し忘れた | `{% for field in [form.email, form.password] %}` と `{% for error in field.errors %}` の 2 行があるか見比べる |

### Step 3: CSRF の保護・user_bp・PostgreSQL の URL の書き換えを足す（19分）

`app/__init__.py` に 3 つのことを足します。アプリ全体の CSRF の保護、`user_bp` の登録、PostgreSQL の URL の書き換えです。ブロックは 6 つあります。上から順に足してください。

#### CSRF とは何か

Day 10 で見たとおりログインするとブラウザはセッションの Cookie を持ちます。ブラウザはこのアプリへ注文を送るたびにその Cookie を自動で付けます。注文がどの画面から出たかは問いません。

そこを突くのが CSRF（クロスサイト・リクエスト・フォージェリ。別のサイトから注文を偽って送らせる攻撃）です。悪い人がこのアプリの `/tasks/1/delete/`（後の Day で作るタスクの削除）へ POST するフォームを自分のサイトに置いたとします。あなたがログインしたままそのサイトを開くとフォームが勝手に送られます。注文にはあなたの Cookie が付いています。アプリから見るとあなたの操作と区別できません。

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

対策が CSRF トークン（合言葉）です。アプリは自分の画面を返すときだけ `hidden_tag()` で合言葉を入れておきます。悪いサイトはあなたのブラウザが受け取ったこのアプリの画面を読めません。ブラウザは画面の中身を別のサイトに渡さないからです。悪い人が自分で `/login` を開けば合言葉は手に入ります。ただしそれは悪い人のセッションと組になった合言葉です。合言葉はセッションと組で確かめられます。だからあなたの Cookie と一緒に送っても通りません。POST に正しい合言葉が無ければビュー関数を動かす前に 400（Bad Request。注文の形が正しくない）で断ります。Day 5 の `SESSION_COOKIE_SAMESITE = "Lax"`（別のサイトからの POST に Cookie を付けない設定）と合わせて二重の守りになります。

#### CSRF の保護をつなぐ

```python
# filepath: app/__init__.py
# ◆ import に追加
from flask_sqlalchemy import SQLAlchemy
from flask_wtf.csrf import CSRFProtect
from sqlalchemy.orm import DeclarativeBase
```

`from flask_sqlalchemy` の行と `from sqlalchemy.orm` の行の間に `from flask_wtf.csrf import CSRFProtect` の 1 行を足します。

```python
# filepath: app/__init__.py
# ◆ migrate を置き換え
# ...
migrate: Migrate = Migrate(render_as_batch=True)
csrf: CSRFProtect = CSRFProtect()
```

`migrate: Migrate = …` の行のすぐ下に `csrf: CSRFProtect = CSRFProtect()` の 1 行を足します。空行は入れません。先頭の `# ...` は上の `# render_as_batch:` のコメントを今のまま残す印です。

`CSRFProtect` はアプリに届く POST を全部ビュー関数より先に確かめる部品です。Day 11 の `FlaskForm` も自分のフォームの合言葉は確かめます。ただしそれは `validate_on_submit()` を呼んだときだけです。後の Day で作る削除のボタンのようにフォームクラスを使わない POST もあります。合言葉の無い POST はフォームクラスを使うかどうかにかかわらず `CSRFProtect` が断ります。部品は `db`・`login_manager` と同じく `create_app` の外で作ります。アプリとつなぐのは `create_app` の中です。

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

`register_blueprint(user_bp)` の行で Step 1 の `@user_bp.route("/login", …)` がアプリの URL の表に載ります。この行が無ければ `url_for('user.login')` は URL を作れません。

#### PostgreSQL と URL を書き換える理由

手元の SQLite は `instance/site.db` という 1 つのファイルです。Python が最初から持つ `sqlite3` という部品で読み書きします。アプリを公開するサーバーでは PostgreSQL という別のプログラムがデータベースを受け持ちます。アプリはネットワーク越しに接続します。場所とユーザー名とパスワードは `DATABASE_URL`（Day 5 の `.env` と同じ環境変数）で受け取ります。

```text
postgres://taro:pw@db.example.com:5432/redmine
│          │    │  │              │    └─ DB の名前
│          │    │  │              └─ 番号（ポート）
│          │    │  └─ 場所（ホスト）
│          │    └─ パスワード
│          └─ ユーザー
└─ スキーム
```

先頭の `://` より前をスキーム（URL の種類を表す部分）と呼びます。公開に使うサービスによってはこのスキームが `postgres` の形で渡されます。そのまま SQLAlchemy に渡すと動きません。

| `DATABASE_URL` のスキーム | SQLAlchemy に渡すとどうなるか |
|--------------------------|------------------------------|
| `postgres://` | `NoSuchModuleError: Can't load plugin: sqlalchemy.dialects:postgres`。SQLAlchemy 1.4 でこの書き方の受け付けが無くなった |
| `postgresql://` | `ModuleNotFoundError: No module named 'psycopg2'`。ドライバを書かないと入れていない `psycopg2` を探しに行く |
| `postgresql+psycopg://` | 動く。`+` の後ろが使うドライバの名前 |

上の 2 つのエラーの文は `flask shell` で `sqlalchemy.create_engine(…)` に 3 つの URL を渡して出したものです。

ドライバは Python から PostgreSQL と話すための部品です。SQLite は Python に付いている `sqlite3` で話せるので何も足さずに使えました。PostgreSQL の部品は Python に付いていません。そこで `pyproject.toml` に `psycopg` を書いてあります。Day 3 の `poetry install` で入っています。

```text
psycopg = {extras = ["binary"], version = "^3.3.6"}
```

`pyproject.toml` のこの行は読むだけです。打ちません。`extras = ["binary"]` は PostgreSQL と話すための C 言語の部品をあらかじめ組み立てた版を入れる指定です。Windows でも macOS でも組み立ての道具を入れずに `poetry install` だけで入ります。手元では SQLite しか使いません。それでもこの部品を入れておくのは公開するサーバーも同じ `pyproject.toml` から部品を入れるからです。

#### 書き換える関数を足す

```python
# filepath: app/__init__.py
# ◆ import に追加
import os
import re
```

`import os` の下に `import re` を足します。`re` は正規表現（文字の並びの形を記号で書いて文字列がその形に合うかを調べる方法）の部品です。Python に最初から付いています。

```python
# filepath: app/__init__.py
# ◆ csrf の後に追加
# PostgreSQL に使うドライバ（pyproject.toml の psycopg[binary]）
POSTGRES_DRIVER = "psycopg"
_URL_SCHEME = re.compile(r"[A-Za-z][A-Za-z0-9+.-]*")
```

さっき足した `csrf` の行の下に空行を 2 行あけて 3 行を足します。`POSTGRES_DRIVER` はドライバの名前です。名前を 1 か所に置いておけばドライバを替えるときにこの行だけを直せば済みます。

`_URL_SCHEME` はスキームとして読める形を表す正規表現です。`[A-Za-z]` は英字 1 文字、`[A-Za-z0-9+.-]*` は英字・数字・`+`・`.`・`-` が 0 文字以上続くことを表します。`postgres` や `mysql` はこの形に合います。`taro:pw@db` は `:` や `@` を含むので合いません。`re.compile` で一度形を組み立てておいて次の関数で使います。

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

Day 8 の `normalize_database_url` の下、`create_app` の上に足します。前後の空行は 2 行ずつです。Day 8 から VS Code が `_postgres_url` に付けていた波線はここで消えます。

コメントの `RFC 3986` は URL の決まりを書いた文書の番号です。後ろの `ALPHA *( ALPHA / DIGIT / "+" / "-" / "." )` はその文書でのスキームの形の書き方です。読むだけで構いません。中身は `_URL_SCHEME` の正規表現と同じです。

`database_url.partition("://")` は文字列を最初の `://` で 3 つに分けます。

| 渡した URL | `scheme` | `separator` | `rest` |
|-----------|----------|-------------|--------|
| `postgres://taro:pw@db…` | `'postgres'` | `'://'` | `'taro:pw@db…'` |
| `taro:pw@db…`（`://` が無い） | `'taro:pw@db…'`（全部） | `''`（空） | `''` |

関数は上から 3 通りに分かれます。

1. スキームが `postgres` か `postgresql` なら `postgresql+psycopg://` に付け替えて返す
2. 初めから `postgresql+psycopg` ならそのまま返す
3. どちらでもなければ `raise ValueError` で止める

3 の文面にスキームを入れるのはどの URL が来たのかを読む人に知らせるためです。ただし `://` が無い URL では表の 2 行目のように `scheme` に URL 全体が入ります。そのまま文面に入れればエラーの記録にパスワードが残ります。そこで `_URL_SCHEME.fullmatch(scheme)` で「スキームとして読める形か」を確かめます。合わないときは中身を出さない文にします。`fullmatch` は文字列の最初から最後までが形に合うときだけ合格にするメソッドです。`{scheme!r}` は値を `'mysql'` のように引用符つきで入れる書き方です。

#### 確認方法

まず URL の表に `/login` が載ったことを見ます。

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

Day 4 で `flask routes` を打ったときには無かった `user.login` の行があります。`Methods` の欄が `GET, POST` なのは Step 1 の `methods=["GET", "POST"]` のとおりです。

![flask routes に user.login が出た結果](./screenshots/day12/flask-routes.png)

次に `flask shell` で Day 8 に `NameError` で止まった命令を打ち直します。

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

`postgresql://` も `postgres://` も、同じ `postgresql+psycopg://` の形になりました。`mysql://`（別の種類のデータベース）は 3 通りのどれにも当たりません。だから `ValueError` で止まりました。`File "…"` の場所はあなたのパソコンの `redmine-clone` の場所になります。Windows では `C:\Users\…` で始まります。

続けて PostgreSQL の URL を渡したアプリを作ります。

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

`with` の行を打って Enter を押すと `...` が出ます。空白 4 つを打ってから `db.engine.url` を打ちます。最後に Enter を 2 回押します。`db.engine` はデータベースへの接続口です。作った時点ではまだ接続しません。`db.example.com` は本物の場所ではありません。それでもエラーは出ずに口ができました。ドライバの psycopg が読み込めたということです。パスワードの `pw` は `***` に隠して表示されます。本物の PostgreSQL につなぐのはアプリを公開する Day です。確かめたら `exit()` で閉じます。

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

`base.html` のナビの右側に「ログイン」のリンクを置きます。Day 10 で作った枠のうちログインしていない側（`{% else %}` と `{% endif %}` の間）に入れます。

```jinja
{# filepath: app/templates/base.html #}
{# ◆ ファイル全体を置き換え #}
            {# ... #}
            {% else %}
            <li class="nav-item"><a class="nav-link" href="{{ url_for('user.login') }}">ログイン</a></li>
            {% endif %}
            {# ... #}
```

`{# ◆ ファイル全体を置き換え #}` と `{# ... #}` は Day 10 と同じ印です。打ちません。`{% else %}` の行と `{% endif %}` の行の間に `<li` で始まる 1 行を足します。行の先頭は `{% else %}` と同じ空白 12 個です。

`href="{{ url_for('user.login') }}"` は Step 1 のビュー関数を指すエンドポイントの名前から `/login` を作ります。`nav-item` と `nav-link` は Bootstrap の class です。ナビの帯の中で文字のリンクとして並べます。

```mermaid
flowchart LR
    A["base.html<br>url_for('user.login')"] --> B{"user.login が<br>URL の表にあるか"}
    B -->|ある（Step 3 で登録した）| C["/login を書き込む"]
    B -->|無い| D["BuildError で<br>全部の画面が出ない"]
```

この行を Step 3 より後に書くのは `base.html` がどの画面の外枠にもなるからです。`user_bp` を登録する前にこの行があると `url_for` が URL を作れません。トップページもエラーの画面になります。

#### 確認方法

`flask shell` でトップページの HTML に `/login` が入ることを確かめます。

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

`app.test_request_context()` は Day 10 と Day 11 で使った「注文が 1 回届いている最中」の状態です。`render_template("main/index.html")` は `base.html` を外枠にしたトップページの HTML を文字列で返します。その中に `/login` があるので `True` です。`with` の中は Step 3 と同じく空白 4 つを打ってから書きます。最後に Enter を 2 回押します。確かめたら `exit()` で閉じます。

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

Day 11 の終わりに表のユーザーを消したので表は空です。Day 10 と同じ打ち方で `taro` を 1 人入れます。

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

最後の行に `taro` が 1 人だけ出れば入りました。`exit()` で閉じます。`taro` は Day 13 からも使うので今日は消しません。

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

「ログイン」を押すと `http://127.0.0.1:5000/login` に移ります。見出し「ログイン」と 2 つの入力欄が出ます。

#### パスワードを間違える

メールアドレスに `taro@example.com`、パスワードに `machigai` と打って「ログイン」を押します。

![パスワードを間違えたときの知らせ](./screenshots/day12/login-error.png)

赤い枠で「メールアドレスまたはパスワードが正しくありません。Invalid credentials.」と出ます。最後の英語は Step 1 の 3 つ目のブロックに書いたとおりです。URL は `/login` のままです。この知らせはそのブロックの `flash` が積んだものです。同じ POST の返事の画面で `base.html` が出しました。メールアドレスの欄には打った値が残ります。パスワードの欄は空に戻ります。`PasswordField` は送られた値を画面に書き戻さない欄だからです。

#### 合言葉を消して送る

CSRF の保護が働くところを見ます。今の画面で開発者ツール（Day 3 で使ったブラウザの中身を調べる画面）を開きます。Windows は F12、macOS は Command・Option・I の 3 つのキーを同時に押します。F12 で開かないノート PC は Day 3 のとおり Fn キーを押したまま F12 を押します。上の「Elements」（要素）のタブを選びます。Ctrl+F（macOS は Command+F）で `csrf_token` を探すと次の行が見つかります。

```text
<input id="csrf_token" name="csrf_token" type="hidden" value="ImI3MGQ1YjVh…">
```

`value` の中身は画面を開くたびに変わる合言葉です。この行を右クリックして「Delete element」（要素を削除）を選びます。パスワードに `himitsu123` と打って「ログイン」を押します。

![合言葉の無い POST を断った画面](./screenshots/day12/csrf-missing.png)

`Bad Request` と `The CSRF token is missing.`（CSRF トークンがありません）の画面になりました。パスワードは正しいのにビュー関数まで届かずに 400 で断られています。悪いサイトから送られたフォームもこの形で断られます。ブラウザの戻るボタンでは合言葉が消えたままの画面に戻ることがあります。アドレスバーに `http://127.0.0.1:5000/login` を打って開き直します。

#### 正しいパスワードでログインする

メールアドレスに `taro@example.com`、パスワードに `himitsu123` と打って「ログイン」を押します。

![ログインしてトップページに移った画面](./screenshots/day12/login-success.png)

トップページに移ります。緑の枠で `おかえりなさい、taroさん！` と出ます。ナビの右端の「ログイン」は消えました。Day 10 の枠の `{% if current_user.is_authenticated %}` の側が選ばれたからです。その側の中身はまだ何もありません。ログアウトのリンクは Day 13 で足します。

Chrome や Edge が「パスワードを保存しますか」の画面やパスワードの漏えいを知らせる小さな画面を出すことがあります。`himitsu123` のようなよくあるパスワードで出やすい知らせです。アプリのエラーではなくブラウザが自分で出しています。「保存しない」や「閉じる」を押して進みます。

続けてアドレスバーに `http://127.0.0.1:5000/login` を打って開きます。ログイン中なので Step 1 の最初の 2 行がトップページへ送り返します。

#### ターミナルの記録を読む

ターミナルには次の行が増えています。

```text
127.0.0.1 - - [31/Oct/2026 06:42:33] "GET / HTTP/1.1" 200 -
127.0.0.1 - - [31/Oct/2026 06:42:33] "GET /favicon.ico HTTP/1.1" 404 -
127.0.0.1 - - [31/Oct/2026 06:42:41] "GET /login HTTP/1.1" 200 -
127.0.0.1 - - [31/Oct/2026 06:43:02] "POST /login HTTP/1.1" 200 -
127.0.0.1 - - [31/Oct/2026 06:44:27] "POST /login HTTP/1.1" 400 -
127.0.0.1 - - [31/Oct/2026 06:44:58] "GET /login HTTP/1.1" 200 -
127.0.0.1 - - [31/Oct/2026 06:45:16] "POST /login HTTP/1.1" 302 -
127.0.0.1 - - [31/Oct/2026 06:45:16] "GET / HTTP/1.1" 200 -
127.0.0.1 - - [31/Oct/2026 06:45:40] "GET /login HTTP/1.1" 302 -
127.0.0.1 - - [31/Oct/2026 06:45:40] "GET / HTTP/1.1" 200 -
```

![flask run の記録](./screenshots/day12/flask-run.png)

| 行 | 何が起きたか |
|----|-------------|
| `POST /login` → `200` | パスワード違い。画面を返し直した |
| `POST /login` → `400` | 合言葉が無いので `CSRFProtect` が断った |
| `POST /login` → `302` と次の `GET /` | ログインできたので `redirect` でトップページへ送った。ブラウザが自分で `/` を開き直した |
| `GET /login` → `302` と次の `GET /` | ログイン中の人が `/login` を開いたのでトップページへ送り返した |

`302` の次の行が必ず `GET /` になっています。時刻はあなたの画面と違います。`/favicon.ico` の行の数と場所も違うことがあります。ブラウザがタブに出す小さな絵を探しに行く注文です。今日の動きとは関係ありません。`redirect` は「次はここを開いて」と返すだけです。開き直すのはブラウザです。確かめたら Ctrl+C でアプリを止めます。

#### 確認ポイント

- `http://127.0.0.1:5000/login` に見出し「ログイン」・メールアドレスの欄・パスワードの欄が出る
- ナビに「ログイン」のリンクがある
- 開発者ツールの Elements に `name="csrf_token"` の行が 1 つある
- パスワードを間違えると赤い枠の知らせが出る
- 合言葉を消して送ると `The CSRF token is missing.` が出る
- 正しいパスワードでトップページに移る
- 見出し `Redmine Clone` の上に `おかえりなさい、taroさん！` が出る

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| 正しいパスワードでも「メールアドレスまたはパスワードが正しくありません。Invalid credentials.」が出る | `taro` を表に入れていない | この Step の最初の `flask shell` の 6 行を打つ |
| 合言葉を消していないのに `The CSRF token is missing.` が出る | `login.html` に `{{ form.hidden_tag() }}` の行が無い | Step 2 のテンプレートの 6 行目と見比べる |
| `The CSRF session token is missing.` が出る | `.env` の `SECRET_KEY` を変えて起動し直した後に前から開いていた画面で送った | アドレスバーに `http://127.0.0.1:5000/login` を打って開き直してから送る |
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

`modified:` は前の記録から書き換えたファイル、`Untracked files:` の下は新しく作ったファイルです。`instance/site.db` に入れた `taro` は `.gitignore` で記録から外れているのでここには出ません。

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
 4 files changed, 120 insertions(+)
 create mode 100644 app/routes/user.py
 create mode 100644 app/templates/user/login.html
461c76a ログイン画面とPostgreSQLのURLの書き換えを足す
```

`4 files changed, 120 insertions(+)` は 4 つのファイルに足した 120 行のことです。先頭の 7 文字はあなたの画面では違う文字になります。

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

ブラウザでログインできるようになりました。画面を開く GET と値を送る POST を 1 つのビュー関数で受けます。成功したら `redirect` でトップページへ送ります。パスワードが違えば `flash` の知らせを出して画面を返し直します。

POST には合言葉が要るようになりました。自分の画面から送られた注文だけを受け付けます。合言葉を消して送ると 400 で断られることも自分の手で確かめました。

`DATABASE_URL` に `postgres://` や `postgresql://` の URL が来たら `postgresql+psycopg://` に直してドライバ付きで接続口を作れます。アプリを公開する日にコードを直す必要はありません。

## 今日学んだ用語

| 用語 | 意味 |
|------|------|
| CSRF | 別のサイトからログイン中の人のブラウザに注文を偽って送らせる攻撃 |
| CSRF トークン | 自分の画面にだけ入れる合言葉。`form.hidden_tag()` が見えない入力欄として出す |
| `CSRFProtect` | アプリに届く POST を全部ビュー関数より先に確かめる部品。合言葉が無ければ 400 で断る |
| `url_for("エンドポイント")` | エンドポイントの名前から URL を作る関数 |
| `redirect(URL)` | ブラウザに「次はこの URL を開いて」と返す関数。ステータスコードは 302 |
| `flash(文, 種類)` | 次に表示する画面に 1 回だけ出す知らせを積む関数 |
| PostgreSQL | サーバーで動かすデータベース。アプリはネットワーク越しに URL で接続する |
| スキーム | URL の `://` より前にある URL の種類を表す部分 |
| ドライバ | Python から特定のデータベースと話すための部品。PostgreSQL には psycopg を使う |
| 正規表現 | 文字の並びの形を記号で書いたもの。`re.compile` で組み立てて `fullmatch` で合うかを調べる |

## 理解チェック

今日書いたコードと出た結果を思い出しながら答えてみてください。答えは各問のすぐ下にあります。

**Q1. ログインが成功したら `render_template` で画面を返さずに `redirect` でトップページへ送るのはなぜですか。**

A. POST の返事で画面を返すと再読み込みが同じ POST の送り直しになるからです。302 でトップページへ送ればブラウザが最後に開いたのは GET の `/` になります。再読み込みしても何も送り直しません。

**Q2. 開発者ツールで `csrf_token` の入力欄を消してから正しいパスワードで送ったときにログインできますか。**

A. できません。`CSRFProtect` がビュー関数より先に POST を確かめて `400 Bad Request` と `The CSRF token is missing.` で断ります。パスワードを照らし合わせる行までは進みません。

**Q3. `DATABASE_URL` に `postgres://taro:pw@db.example.com:5432/redmine` が入っているときアプリは何という URL でデータベースの接続口を作りますか。**

A. `postgresql+psycopg://taro:pw@db.example.com:5432/redmine` です。`_postgres_url` がスキームの `postgres` を `postgresql+psycopg` に付け替えます。

## 次回予告

明日はユーザーまわりの残りを作ります。登録・ログアウト・プロフィール・プロフィールの編集・パスワード変更の 5 つです。どれも今日の `user.py` に関数を足して作ります。登録とパスワード変更には Day 11 の `RegistrationForm` と `PasswordChangeForm` を使います。

ログインの要るページを開いた人をログインの画面へ送る `login_required` も使い始めます。今日の `login` の中にある `next` を読む行はそこで働きます。

---

## 次に読むもの

- 前の日: [Day 11](./day11_ログイン・登録・パスワード変更のフォームクラスを作る.md)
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
