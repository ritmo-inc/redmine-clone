# Day 14: ナビの仕上げ、Project モデル、gunicorn

昨日はユーザーまわりの 5 つの画面を作りました。ただし画面を開くたびにアドレス欄へ `/register` や `/logout` を打っていました。今日はナビの右端に「登録」「ログアウト」とログインした人の名前を並べます。クリックで画面を行き来できるようにします。

後半では 2 つの準備をします。1 つはプロジェクト（タスクをまとめる入れ物）を入れる表です。もう 1 つはアプリを公開するときに `flask run` の代わりに使う Web サーバー gunicorn の設定です。

## 今日のゴール

Day 14 を終えるとナビの中身がログインの有無で変わります。ログインしていない人には「ログイン」「登録」が出ます。ログインした人には自分の名前と「ログアウト」が出ます。データベースには `project` の表が増えます。プロジェクトからは作った人をたどれます。ユーザーからはその人が作ったプロジェクトをたどれます。gunicorn の設定ファイルも手元にそろいます。

![ログインした taro のナビに名前とログアウトが出た画面](./screenshots/day14/nav-member.png)

- [ ] ナビにプロフィール（名前）・ログアウト・登録のリンクを足す
- [ ] `Project` モデルを書き、作った人の番号を入れる外部キーの列を持たせる
- [ ] `User` の側から作ったプロジェクトをたどる `created_projects` を足す
- [ ] `app/models/__init__.py` に `Project` を足す
- [ ] `gunicorn.conf.py` を書き、gunicorn でアプリを起動する（macOS・Linux）
- [ ] `flask db migrate` と `flask db upgrade` で `project` の表を作る
- [ ] ブラウザでナビのリンクを順に押して確かめ、commit にする

## なぜこれをやるのか

ナビは `base.html` にあり、どの画面にも同じものが出ます。昨日の 5 つの画面へのリンクをここに置きます。どの画面からでも 1 回のクリックで行けるようになります。Day 10 で作った「ログインしているかどうかで中身を切り替える枠」に 3 行を足すだけで済みます。

プロジェクトの表は Day 15 からのプロジェクトとタスクの画面の土台です。表を作るときに考えることは 1 つだけです。「このプロジェクトは誰が作ったか」をどう覚えるかです。プロジェクトの行にユーザーの名前を書き写したとします。ユーザーが名前を変えると写しは古いまま残ります。そこでユーザーの番号（`user` の表の `id`）だけを入れておきます。

```mermaid
erDiagram
    user ||--o{ project : "作る"
    user {
        int id PK
        string name
        string email
    }
    project {
        int id PK
        string name
        int created_by FK
    }
```

線の左の `||` は「ユーザーはちょうど 1 人」、右の `o{` は「プロジェクトは 0 個以上」です。1 人のユーザーがいくつもプロジェクトを作れます。この形を一対多と呼びます。

`flask run` は公開に向きません。だから今日のうちに gunicorn を用意します。Day 12 の `flask run` の出力にも `WARNING: This is a development server. Do not use it in a production deployment.` と出ていました。「開発用のサーバーなので本番では使わないで」という知らせです。アプリを公開する Day は今日書き終えた設定ファイルから始められます。

### 新しく学ぶ概念

| 概念 | 読み方 | 役割 | 例え |
|------|--------|------|------|
| 外部キーと一対多 | がいぶキー | 別の表の行の番号を入れておく列。番号から相手の行をたどる。SQLAlchemy の `relationship` を書くと、番号ではなく相手のオブジェクト（Day 8 で見たインスタンスと同じ、クラスから作った 1 つの値）で受け取れる | 学校の名簿と部活の届け。届けには部長の出席番号だけを書き、名前は名簿の方を見る |
| 本番用の Web サーバー | ガニコーン | 公開したアプリへのリクエストを受け、いくつかの「作業係」（ワーカー）に配って同時にさばく。止まった係は入れ替える | 店のレジ。1 台だけで店長が見張る開店前の練習（`flask run`）と、レジを 2 台開けて係を交代させる営業中（gunicorn） |

## 実装ステップ一覧

| ステップ | 作業内容 | 所要時間 |
|---------|---------|---------|
| Step 1 | ナビにプロフィール・ログアウト・登録を足す | 9分 |
| Step 2 | Project モデルを書く | 18分 |
| Step 3 | User 側の関係を足す | 10分 |
| Step 4 | models パッケージに Project を足す | 8分 |
| Step 5 | gunicorn の設定を書き、macOS・Linux では手元で gunicorn 'app:create_app()' を起動する | 11分 |
| Step 6 | flask db migrate・upgrade で表を足す | 12分 |
| Step 7 | flask run で画面を開いて確かめる | 10分 |
| Step 8 | git add と git commit でこの Day の終わりを残す | 3分 |

**合計時間**: 約 81 分です。

表の分は手を動かす時間です。今日写すコードは 42 行です。外部キーと gunicorn の説明を読む時間とエラーを直す時間として 30 分ほどを足してください。全部で約 111 分です。2 回に分けるなら Step 4 の確認が終わったところで区切れます。Step 3 と Step 4 は続けて進めます。Step 3 だけで止めた場合は Step 4 を終えるまでログインした画面がエラーになるからです。

### Step 1: ナビにプロフィール・ログアウト・登録を足す（9分）

`base.html` のナビの右側に 3 つのリンクを足します。昨日の画面はどれも URL を打たないと開けませんでした。リンクをナビに置けばどの画面からでも押して移れます。

```jinja
{# filepath: app/templates/base.html #}
{# ◆ ファイル全体を置き換え #}
            {# ... #}
            {% if current_user.is_authenticated %}
            <li class="nav-item"><a class="nav-link" href="{{ url_for('user.profile') }}">{{ current_user.name }}</a></li>
            <li class="nav-item"><a class="nav-link" href="{{ url_for('user.logout') }}">ログアウト</a></li>
            {% else %}
            <li class="nav-item"><a class="nav-link" href="{{ url_for('user.login') }}">ログイン</a></li>
            <li class="nav-item"><a class="nav-link" href="{{ url_for('user.register') }}">登録</a></li>
            {% endif %}
            {# ... #}
```

`{# ◆ ファイル全体を置き換え #}` と `{# ... #}` は Day 12 と同じ印です。どちらも打ちません。印の名前は「ファイル全体」です。それでもファイルを書き直すわけではありません。`{# ... #}` の所は今の行をそのまま残します。だから実際に足すのは 3 行だけです。この印はナビのように `{% block %}` の外にある行を変えるときに使います。

`{% if current_user.is_authenticated %}` の下に `<li` で始まる 2 行を足します。Day 12 の「ログイン」の行の下にも 1 行を足します。行の先頭はどれも `{% if … %}` と同じ空白 12 個です。

```mermaid
flowchart TB
    A{"current_user.is_authenticated"} -->|True（ログインしている）| B["名前（/profile へ）<br>ログアウト（/logout へ）"]
    A -->|False（ログインしていない）| C["ログイン（/login へ）<br>登録（/register へ）"]
```

ログインしている人に「ログイン」と「登録」は要りません。ログインしていない人に「ログアウト」は要りません。だから足す場所を枠の 2 つの側に分けます。

| 足した部分 | 意味 |
|-----------|------|
| `url_for('user.profile')` | Day 13 で作ったプロフィールのビュー関数 `profile` の URL（`/profile`）を作る |
| `{{ current_user.name }}` | ログインしている人の名前。リンクの文字として出す |
| `url_for('user.logout')` | `/logout` を作る。Day 13 で `logout` に `methods=["GET", "POST"]` を付けた。だからリンク（GET）で開ける |
| `url_for('user.register')` | `/register` を作る |

名前の文字はプロフィールへのリンクにします。多くのサイトもナビの右端の名前から自分の設定を開けるようにしています。それに合わせた形です。

#### 確認方法

`flask shell` でログインしていない状態のトップページの HTML を作り、どのリンクが入ったかを見ます。

```text
poetry run flask shell
```

```text
>>> from flask import render_template
>>> with app.test_request_context():
...     html = render_template("main/index.html")
...
>>> "/register" in html
True
>>> "/logout" in html
False
```

`with` の行の次は、空白 4 つを打ってから `html = …` を打ち、Enter を 2 回押します。`app.test_request_context()` は Day 12 でも使った「リクエストが 1 回届いている最中」の状態です。ここでは誰もログインしていません。だから枠の `{% else %}` の側が選ばれ、`/register` はあり、`/logout` はありません。確かめたら `exit()` で閉じます。

#### 確認ポイント

- `"/register" in html` が `True`、`"/logout" in html` が `False` を返す

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `werkzeug.routing.exceptions.BuildError: Could not build url for endpoint 'user.registr'. Did you mean 'user.register' instead?` | `url_for` の中の名前を打ち間違えた | エラーが示す名前（`user.register`）に直す |
| `BuildError: Could not build url for endpoint 'user.profile'.` | Day 13 の `profile` のビュー関数が無い | Day 13 の Step 1 の 2 つ目のブロックを見直す |
| `"/register" in html` が `False` | 登録の行を `{% if … %}` と `{% else %}` の間に書いた | 登録の行を「ログイン」の行の下へ移す |

### Step 2: Project モデルを書く（18分）

プロジェクトを入れる表の形を `Project` クラスとして書きます。クラスを書いただけではデータベースは変わりません。Day 8 の `User` と同じです。表を作るのは Step 6 の `flask db upgrade` です。

#### ファイルを作る場所

VS Code の左の一覧で `app/models` を右クリックし、`New File...` を選んで `project.py` と打ちます。

```text
redmine-clone/
├── app/
│   ├── models/
│   │   ├── __init__.py
│   │   ├── project.py   ← 今作る
│   │   └── user.py      ← Day 8 で作った
│   └── ...
└── config.py など
```

#### 1 つ目のブロック: 列を並べる

```python
# filepath: app/models/project.py
# -*- coding: utf-8 -*-

from datetime import datetime

from app import Base, db


class Project(Base):

    __tablename__ = "project"

    # 基本フィールド
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, index=True)
    description = db.Column(db.Text)
    status = db.Column(db.String(20), default="active")

    # 日時フィールド
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(
        db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )
```

書いたら Ctrl+S（macOS は Command+S）で保存します。

1 行目の `# -*- coding: utf-8 -*-` は「このファイルの文字は UTF-8（日本語も書ける文字の決まり）で書いてある」と Python に伝える行です。今の Python は何も書かなくても UTF-8 として読みます。だからこの行が無くても動きます。このアプリの `project.py` にはこの行が残っています。同じ形にそろえて打ちます。

列の書き方が Day 8 の `User` と違うことに気づいたでしょうか。`User` は `列の名前: Mapped[型] = mapped_column(…)` の形でした。`Project` は `列の名前 = db.Column(…)` の形です。どちらも表に同じ列を作ります。読むときは `( )` の中の 1 つ目がデータベースの型で、残りが条件です。

違いは Python の側にあります。`Mapped[int]` と書くと「この属性には Python の `int` が入る」ことまでコードに書けます。VS Code はその型を見て補完や間違いの下線を出せます。`db.Column` はその型を書かない古い書き方です。SQLAlchemy は 2.0 から `Mapped[…]` の書き方を勧めています。

このアプリは書き方を 1 つにそろえていません。`Project` は古い書き方のまま動いています。教材は動いているコードをそのまま写します。だから今日もこの形で書きます。

では次に自分で列を足すときはどちらを使うか。決まりは 1 つです。そのファイルにすでに書いてある形に合わせます。`project.py` に列を足すなら `db.Column` を使います。`user.py` に足すなら `Mapped[…]` を使います。1 つのクラスの中で 2 つの形が混ざると読む人が迷うからです。新しいモデルのファイルを一から作るときは勧められている `Mapped[…]` の形を選びます。Day 16 で書く `Task` もこの形です。

| 列 | 書いたもの | 意味 |
|----|-----------|------|
| `name` | `db.String(100), nullable=False` | 100 文字までの名前。空にできない |
| `name` | `index=True` | 名前で探すときのためのインデックス（索引。本の巻末の索引と同じく探す場所を先に並べておく表）を作る |
| `description` | `db.Text` | 長さの上限を決めない文字。説明文は長くなることがあるため |
| `status` | `default="active"` | 何も入れずに保存すると `"active"`（進行中）が入る |
| `created_at`・`updated_at` | `default=datetime.utcnow` | 初めて保存したときの時刻を自動で入れる。Day 8 の `User` と同じ |
| `updated_at` | `onupdate=datetime.utcnow` | 行を書き換えて保存するたびにその時刻で上書きする。だから `updated_at` は最後に書き換えた時刻になる |

`nullable=False` を付けていない列は空（`None`）のままでも保存できます。「プロジェクトを作るときに必ず要るのは名前だけ」という決まりをここで表しています。

#### 2 つ目のブロック: 作った人の番号の列と、その人を取り出す属性

```python
# filepath: app/models/project.py
# ◆ Project を置き換え
# ...
    updated_at = db.Column(
        db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    # 外部キー
    created_by = db.Column(db.Integer, db.ForeignKey("user.id", ondelete="SET NULL"))

    # リレーションシップ（関連テーブルとの関係）
    creator = db.relationship(
        "User",
        foreign_keys=[created_by],
        back_populates="created_projects",
    )

    def __repr__(self):
        return f"<Project {self.name}>"
```

`# ◆ Project を置き換え` と `# ...` は「`Project` クラスの `updated_at` より上の行を今のまま残す」という印です。どちらも打ちません。`updated_at` の 3 行は 1 つ目のブロックと同じです。その下に空行を 1 行あけ、`# 外部キー` から `__repr__` の `return` までを足します。

`created_by` が今日の中心の列です。

```text
created_by = db.Column(db.Integer, db.ForeignKey("user.id", ondelete="SET NULL"))
                       ~~~~~~~~~~  ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
                       整数を入れる  user の表の id のどれかを入れる・その人が消えたら空にする
```

`db.ForeignKey("user.id")` を付けた列を外部キーと呼びます。「この列には `user` の表の `id` のどれかが入る」という決まりです。taro の `id` が 2 なら taro が作ったプロジェクトの `created_by` には 2 が入ります。`"user.id"` の `user` は Day 8 の `__tablename__ = "user"` で付けた表の名前です。クラスの名前の `User` ではありません。

`ondelete="SET NULL"` はユーザーの行が消されたときに `created_by` を空にする決まりです。プロジェクトそのものは残ります。作った人がアプリをやめてもチームのプロジェクトは残したいからです。一緒に消す決まり（`CASCADE`）もあり、後の Day で使います。

`creator` は列ではありません。`db.relationship("User", …)` は「`created_by` の番号から `User` を探して渡す道」です。`project.creator` と書くと、番号ではなく `User` のオブジェクト（`User` クラスのインスタンス）が返ります。

| 引数 | 意味 |
|------|------|
| `"User"` | たどった先のクラスの名前 |
| `foreign_keys=[created_by]` | どの外部キーの列でたどるか。今は `user` を指す列が 1 本だけなので無くても同じ結果になる。`user` を指す列を 2 本持つ表が後の Day で出てくる。だから同じ形にそろえてある |
| `back_populates="created_projects"` | 反対向きの属性の名前。Step 3 で `User` の側に `created_projects` を書いて 2 本を対にする |

最後の `__repr__` は `flask shell` でプロジェクトを表示したときの見た目を決めるメソッドです。Day 8 の `User` の `__repr__` と同じ役目です。

#### 確認方法

`flask shell` で `Project` の列と外部キーを見ます。`Project` はまだ `app/models/__init__.py` に入っていません。だから `import` の行を打ってから使います。

```text
poetry run flask shell
```

```text
>>> from app.models.project import Project
>>> Project.__table__.columns.keys()
['id', 'name', 'description', 'status', 'created_at', 'updated_at', 'created_by']
>>> Project.__table__.c.created_by.foreign_keys
{ForeignKey('user.id')}
>>> Project(name="家計簿アプリ")
```

最後の行を打つと長い `Traceback` の後に次の行が出ます。

```text
sqlalchemy.exc.InvalidRequestError: Mapper 'Mapper[User(user)]' has no property 'created_projects'.  If this property was indicated from other mappers or configure events, ensure registry.configure() has been called.
```

列が 7 つ並び、`created_by` が `user.id` を指していればここまでは書けています。最後のエラーはこの時点では正しい結果です。`back_populates="created_projects"` は「`User` に `created_projects` がある」と言っています。その `created_projects` はまだ書いていません。だから SQLAlchemy が見つけられません。Step 3 で書くと消えます。`exit()` で閉じます。

#### 確認ポイント

- `columns.keys()` に `created_by` を含む 7 つの名前が出る
- `foreign_keys` に `ForeignKey('user.id')` が出る
- `Project(name="家計簿アプリ")` が `has no property 'created_projects'` で止まる

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `ModuleNotFoundError: No module named 'app.models.project'` | ファイルの名前が `project.py` ではない、または `app/models` の外に作った | `app/models/project.py` の場所と名前を見直す |
| `columns.keys()` に `created_by` が無い | 2 つ目のブロックを足していない、または保存していない | 2 つ目のブロックを足して Ctrl+S を押し、`flask shell` を開き直す |
| `NameError: name 'datetime' is not defined` | `from datetime import datetime` の行が無い | 1 つ目のブロックの 3 行目と見比べる |

### Step 3: User 側の関係を足す（10分）

Step 2 の `creator` は「プロジェクト → 作った人」の向きにたどる属性でした。反対の「ユーザー → 作ったプロジェクト」の向きにたどる属性を `User` に足します。プロフィールの画面に「自分が作ったプロジェクト」を並べるときなどに使います。

```python
# filepath: app/models/user.py
# ◆ User.updated_at を置き換え
# ...
        db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow
    )
    created_projects = relationship(
        "Project",
        foreign_keys="Project.created_by",
        lazy=True,
        back_populates="creator",
    )
```

`# ◆ User.updated_at を置き換え` と `# ...` は「`updated_at` の行の続きの 2 行より上は今のまま」という印です。どちらも打ちません。`updated_at` の閉じ括弧 `)` のすぐ下に `created_projects` から 6 行を足します。間に空行はあけません。`relationship` は Day 8 でこのファイルの先頭に読み込んでおいた名前です。今日やっと使います。

```mermaid
flowchart LR
    P["Project<br>creator"] -->|created_by の番号で探す| U["User"]
    U -->|created_by が自分の番号の行を全部探す| L["created_projects<br>（Project のリスト）"]
    P -. "back_populates で対にする" .- L
```

| 引数 | 意味 |
|------|------|
| `"Project"` | たどった先のクラスの名前 |
| `foreign_keys="Project.created_by"` | `project` の表の `created_by` の列でたどる |
| `lazy=True` | `taro.created_projects` を初めて読んだときに表へ探しに行く |
| `back_populates="creator"` | 反対向きの属性は `Project.creator`。2 本を対にする |

`created_projects` は一対多の「多」の側なのでリストになります。taro が 3 つ作っていれば 3 つ入ったリスト、1 つも無ければ空のリスト `[]` です。

`"Project"` も `"Project.created_by"` も文字で書いています。`user.py` は `project.py` を読み込んでいません。そこへ `Project` という名前をそのまま書くと `NameError` になります。

`user.py` の先頭で `project.py` を読み込めば名前は見つかります。ただ `project.py` の側でも `User` という名前を使いたくなって `user.py` を読み込んだとします。2 つのファイルが互いを読み込む形になります。この形で起動すると次のエラーが出ます。

```text
ImportError: cannot import name 'Project' from partially initialized module 'app.models.project' (most likely due to a circular import)
```

`project.py` を読み終える前に `user.py` が `Project` を取りに行き、まだ無いので失敗します。この失敗を循環 import と呼びます。文字で書いておけば SQLAlchemy はモデルを初めて使う時点で読み込み済みのクラスから同じ名前を探します。どちらのファイルも相手を読み込まずに済みます。

`back_populates` で 2 本を対にしておけば片方を書き換えたときにもう片方も合わせて変わります。`Project(creator=taro)` と作ると `taro.created_projects` にもそのプロジェクトが入ります。今はまだ表が無いので `taro.created_projects` を読むと `no such table` のエラーになります。この動きは Step 6 で表を作った後に確かめます。

#### 確認方法

`flask shell` を開き直し、プロジェクトを 1 つ作って `creator` をたどります。表はまだ無いので保存（`commit`）はしません。

```text
poetry run flask shell
```

```text
>>> from app.models.project import Project
>>> taro = db.session.execute(db.select(User).filter_by(name="taro")).scalar_one_or_none()
>>> p = Project(name="家計簿アプリ", creator=taro)
>>> p.creator
User('taro', 'taro@example.com')
>>> print(p.created_by)
None
```

Step 2 で止まった `Project(…)` が今度は作れました。`p.creator` は taro の `User` を返します。`created_by` は `None` のままです。番号が書き込まれるのは保存するときだからです。Step 6 で表を作った後に保存し、番号が入るところを見ます。`exit()` で閉じます。

taro は Day 12 に `flask shell` で入れた人です。taro が見つからないと `taro` は `None` のままで、`p.creator` も何も表示しません。そのときは Day 13 の登録画面で、ユーザー名 `taro`・メールアドレス `taro@example.com`・パスワード `himitsu123` の taro を作ってから進めます。

#### 確認ポイント

- `Project(name="家計簿アプリ", creator=taro)` がエラーにならない
- `p.creator` が `User('taro', 'taro@example.com')` を返す

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `Mapper 'Mapper[User(user)]' has no property 'created_projects'.` | `created_projects` の綴りが Step 2 の `back_populates="created_projects"` と違う | 2 つの綴りを見比べる |
| `sqlalchemy.exc.OperationalError: (sqlite3.OperationalError) no such table: project` | `taro.created_projects` を表示した。表はまだ無い | 正しい動きです。Step 6 で表を作ってから試す |
| `IndentationError: unexpected indent` | `created_projects` の行の先頭の空白が 4 つではない | `updated_at` の行と同じ空白 4 つにそろえる |

### Step 4: models パッケージに Project を足す（8分）

Step 3 の確認では、最初に `from app.models.project import Project` を打ちました。この行を打たずに `flask shell` を開き直し、ユーザーを探すと止まります。試すなら `poetry run flask shell` を開き直し、次の 1 行を打ちます。エラーを見るための確かめなので、打たずに読むだけで先へ進んでも構いません。試したら `exit()` で閉じます。

```text
>>> db.session.execute(db.select(User).filter_by(name="taro")).scalar_one_or_none()
```

長い `Traceback` の最後に次の行が出ます。

```text
sqlalchemy.exc.InvalidRequestError: When initializing mapper Mapper[User(user)], expression 'Project.created_by' failed to locate a name ("name 'Project' is not defined"). If this is a class name, consider adding this relationship() to the <class 'app.models.user.User'> class after both dependent classes have been defined.
```

SQLAlchemy は Step 3 で文字で書いた `"Project.created_by"` の `Project` を見つけられませんでした。どこも `project.py` を読み込んでいないからです。ログインした人の画面では Flask-Login が毎回 `User` を探します。このままではその画面も同じエラーになります。

Day 9 で作った `app/models/__init__.py` は `create_app` が必ず読み込むファイルです。ここに 1 行足せばアプリが起きた時点で `Project` も読み込まれます。

```python
# filepath: app/models/__init__.py
# ◆ import に追加
from app.models.project import Project
from app.models.user import User
```

`# ◆ import に追加` は印で、打ちません。`from app.models.user import User` の行の上に、`from app.models.project import Project` の 1 行を足します。上に置くのは、`import` の行を名前の順（`project` は `user` より前）で並べる決まりがあるからです。この決まりは、配布の `pyproject.toml` の `[tool.isort]` に設定が書いてある isort（アイソート。`import` の並びを整える道具）の決まりで、作者はこの道具で並びをそろえています。逆の順に書いても Python は 2 つのクラスを読み込み、動きは変わりません。後の Day でこのファイルに足す行も名前の順の位置に入るので、ここでも名前の順にそろえておきます。

```mermaid
flowchart LR
    A["create_app"] -->|from app import models| B["app/models/__init__.py"]
    B --> C["project.py<br>（Project）"]
    B --> D["user.py<br>（User）"]
    C --> E["SQLAlchemy が<br>Project の名前を見つけられる"]
    C --> F["flask db migrate が<br>project の表に気づく"]
```

この 1 行は Step 6 でも働きます。`flask db migrate` が比べるのは読み込まれたモデルの表だけです。Day 9 で見たとおりです。

#### 確認方法

`flask shell` を開き直し、`import` の行を打たずに試します。

```text
poetry run flask shell
```

```text
>>> Project
<class 'app.models.project.Project'>
>>> db.session.execute(db.select(User).filter_by(name="taro")).scalar_one_or_none()
User('taro', 'taro@example.com')
```

`Project` を `import` せずに使えました。`flask shell` を開くと Flask-SQLAlchemy が読み込み済みのモデルのクラスを最初から用意します。これも Day 9 で見たとおりです。`User` を探してもエラーは出ません。`exit()` で閉じます。

#### 確認ポイント

- `import` を打たずに `Project` と打つと `<class 'app.models.project.Project'>` が出る
- taro を探すと `User('taro', 'taro@example.com')` が返る

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `NameError: name 'Project' is not defined` | 足した行を保存していない、または `flask shell` を開き直していない | Ctrl+S で保存し、`exit()` の後に `poetry run flask shell` を打ち直す |
| `ImportError: cannot import name 'project' from 'app.models.project'` | `import Project` の `P` を小文字で書いた | クラスの名前は大文字の `Project` にする |

### Step 5: gunicorn の設定を書き、macOS・Linux では手元で gunicorn 'app:create_app()' を起動する（11分）

アプリを公開するときに使う Web サーバー gunicorn（ガニコーン）の設定ファイルを書きます。gunicorn は Day 3 の `poetry install` で入っています。アプリを公開する先は Render（アプリを動かすサーバーを貸してくれるサービス）を使う予定です。設定の中身も Render に合わせます。

#### flask run を本番で使わない理由

`flask run` は、手元で 1 人が作りながら試すためのサーバーです。リクエストを受けるのは 1 つのプロセス（動いている 1 本のプログラム）で、`--debug` を付ければエラーの画面からブラウザで Python を実行できます。公開したアプリで同じことができると、誰でもサーバーの中を触れてしまいます。

gunicorn は公開のためのサーバーです。親のプロセスがリクエストを受け、子のプロセス（ワーカー）に配ります。ワーカーが 2 つなら 2 つのリクエストを同時にさばけます。1 つのワーカーが止まったら、親が新しいワーカーと入れ替えます。

```mermaid
flowchart LR
    B["ブラウザ"] --> M["gunicorn の親"]
    M --> W1["ワーカー 1<br>（create_app のアプリ）"]
    M --> W2["ワーカー 2<br>（create_app のアプリ）"]
```

#### 設定ファイルを書く

VS Code の左の一覧でいちばん上の `redmine-clone` の何も無いところを右クリックし、`New File...` を選んで `gunicorn.conf.py` と打ちます。作る場所は `config.py` と同じフォルダです。`app` フォルダの中には作りません。

```python
# filepath: gunicorn.conf.py
import os

# Render は PORT で待ち受けるポートを渡す（手元では 8000）
bind = f"0.0.0.0:{os.environ.get('PORT', '8000')}"
# Render の無料枠はメモリ 512MB。CPU 数から決めると足りなくなるかもしれないので固定にする
workers = 2
timeout = 30
accesslog = "-"
```

gunicorn は起動したフォルダにある `gunicorn.conf.py` を自動で読み込みます。中に書くのは普通の Python の代入です。代入した名前がそのまま gunicorn の設定の名前になります。

| 設定 | 値 | 意味 |
|------|----|------|
| `bind` | `0.0.0.0:8000` | 待ち受ける場所。`0.0.0.0` はこのパソコンのすべての入口で受けること。`flask run` の `127.0.0.1` は同じパソコンからしか受けない。Render ではサーバーの外からリクエストが届くので `0.0.0.0` にする |
| `bind` の後半 | `os.environ.get('PORT', '8000')` | 環境変数（Day 5 で見た、パソコンやサーバーが持つ名前つきの値）`PORT` の値。Render は使うポートの番号を `PORT` で渡す。手元のように `PORT` が無ければ `8000` |
| `workers` | `2` | ワーカーの数。1 つのワーカーがアプリを 1 つ丸ごと持つので、増やすほどメモリを使う |
| `timeout` | `30` | 30 秒たっても返事をしないワーカーを止めて、新しいワーカーと入れ替える |
| `accesslog` | `"-"` | 届いたリクエストの記録をターミナル（標準出力）に出す。Render の画面のログにもここから出る |

ポート（1 台のパソコンの中で、どのプログラムあてのリクエストかを分ける番号）は、`flask run` の 5000 とは別の 8000 です。2 つを同時に起動しても取り合いになりません。

#### 確認方法（Windows・macOS 共通）: 設定の値を読む

`flask shell` で設定ファイルを読み、gunicorn が受け取る値を見ます。

```text
poetry run flask shell
```

```text
>>> import runpy
>>> conf = runpy.run_path("gunicorn.conf.py")
>>> conf["bind"], conf["workers"], conf["timeout"], conf["accesslog"]
('0.0.0.0:8000', 2, 30, '-')
```

`runpy.run_path` は指定した Python のファイルを実行し、中で作った名前と値を辞書で返す関数です。手元には `PORT` が無いので `bind` は `8000` になりました。`exit()` で閉じます。

#### 確認方法（macOS・Linux）: gunicorn でアプリを起動する

macOS と Linux では gunicorn で実際にアプリを起動できます。

```bash
poetry run gunicorn 'app:create_app()'
```

`'app:create_app()'` は「`app` パッケージの `create_app` を呼んで、返ったアプリを動かして」という意味です。`flask run` は `.env` の `FLASK_APP=app` から同じことをします。gunicorn には直接書きます。`( )` はターミナルにとって特別な文字なので全体を `'` で囲みます。

```text
[2026-10-31 15:58:23 +0900] [24282] [INFO] Starting gunicorn 21.2.0
[2026-10-31 15:58:23 +0900] [24282] [INFO] Listening at: http://0.0.0.0:8000 (24282)
[2026-10-31 15:58:23 +0900] [24282] [INFO] Using worker: sync
[2026-10-31 15:58:23 +0900] [24283] [INFO] Booting worker with pid: 24283
[2026-10-31 15:58:23 +0900] [24284] [INFO] Booting worker with pid: 24284
```

`Listening at: http://0.0.0.0:8000` は `bind` のとおりです。`Booting worker` が 2 行あるのは `workers = 2` だからです。角括弧の数字はプロセスの番号です。親が `24282`、ワーカーが `24283` と `24284` です。番号と時刻はあなたの画面と違います。

gunicorn を動かしている間は同じ Wi-Fi につながった別の端末からもこのアプリを開けます。`bind` が `0.0.0.0` だからです。カフェなどの共用の Wi-Fi では起動したままにしません。確かめたらすぐ Ctrl+C で止めます。macOS でファイアウォールを有効にしていると起動したときに「…受信接続を許可しますか?」という確認が出ることがあります。手元で試すだけなので「拒否」を押して構いません。拒否しても同じパソコンの `http://127.0.0.1:8000/` は開けます。

Chrome か Edge で `http://127.0.0.1:8000/` を開きます。トップページが出ます。ターミナルには次のような行が増えます。

```text
127.0.0.1 - - [31/Oct/2026:15:58:26 +0900] "GET / HTTP/1.1" 200 1520 "-" "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/153.0.0.0 Safari/537.36"
```

`accesslog = "-"` で出したリクエストの記録です。`GET /` に `200` を返し、HTML は `1520` バイトでした。バイトはデータの量の単位で、半角の英数字 1 文字が 1 バイトです。この数はログアウトした状態のものです。ログインしたままのブラウザではナビに名前が入り、数が少し変わります（hanako なら `1526`）。最後の `"Mozilla/5.0 …"` は、ブラウザが名乗った自分の名前です。ブラウザによって変わります。

Chrome や Edge では `GET /favicon.ico` に `404` を返した行がもう 1 行出ることもあります。ブラウザがタブに出す小さなアイコンを探しに来た記録です。このアプリはアイコンを置いていないので `404` になります。


ターミナルで Ctrl+C を押して止めます。

```text
^C[2026-10-31 15:58:27 +0900] [24282] [INFO] Handling signal: int
[2026-10-31 15:58:27 +0900] [24283] [INFO] Worker exiting (pid: 24283)
[2026-10-31 15:58:27 +0900] [24284] [INFO] Worker exiting (pid: 24284)
[2026-10-31 15:58:27 +0900] [24282] [INFO] Shutting down: Master
```

親が Ctrl+C（`signal: int`）を受け取り、ワーカーを 2 つとも止めてから自分も止まりました。

![gunicorn で起動してトップページを開き、Ctrl+C で止めた記録](./screenshots/day14/gunicorn.png)

#### Windows で gunicorn を起動すると

Windows で同じ命令を打つと長い `Traceback` の最後に次の行が出て止まります。

```text
ModuleNotFoundError: No module named 'fcntl'
```

`fcntl` は macOS と Linux にだけある Python の部品です。gunicorn はこれを使ってワーカーを管理します。Windows には無いので gunicorn は起動できません。これはあなたの書き間違いではありません。Render のサーバーは Linux なので公開した先では gunicorn が起動します。

Windows では上の「設定の値を読む」の結果が `('0.0.0.0:8000', 2, 30, '-')` になっていればこの Step は終わりです。手元でアプリを開くときはこれからも `flask run` を使います。

#### 確認ポイント

- `runpy.run_path` の結果が `('0.0.0.0:8000', 2, 30, '-')` になる
- macOS・Linux: `Listening at: http://0.0.0.0:8000` と `Booting worker` 2 行が出て、`http://127.0.0.1:8000/` でトップページが開く

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `runpy.run_path` の行で `FileNotFoundError: [Errno 2] No such file or directory:` | `gunicorn.conf.py` を `app` の中に作った、または `redmine-clone` の外でターミナルを開いた | ファイルを `config.py` と同じ場所へ移す。`cd` で `redmine-clone` に入る |
| `Listening at: http://127.0.0.1:8000` で `Booting worker` が 1 行だけ | gunicorn が設定ファイルを読んでいない（別のフォルダで起動した、ファイル名を `gunicorn_conf.py` にした） | `redmine-clone` の中でファイル名を `gunicorn.conf.py` にして起動し直す |
| `[ERROR] Connection in use: ('0.0.0.0', 8000)` が 1 秒ごとに出る | 前に起動した gunicorn が止まっていない | そのターミナルで Ctrl+C を押して止め、前の gunicorn のターミナルでも Ctrl+C を押してから起動し直す |
| `ModuleNotFoundError: No module named 'fcntl'` | Windows で gunicorn を起動した | 正しい動きです。「設定の値を読む」の結果で確かめて先へ進む |

### Step 6: flask db migrate・upgrade で表を足す（12分）

Step 2 から 4 で書いた `Project` をデータベースの表にします。打つのは記録を作る `migrate` と記録を当てる `upgrade` の 2 つです。Day 9 で `user` の表を作ったときと同じ手順です。

```mermaid
flowchart LR
    A["Project クラス<br>（Step 2〜4）"] -->|flask db migrate| B["migrations/versions/<br>の 2 本目の記録"]
    B -->|flask db upgrade| C["instance/site.db<br>に project の表"]
```

#### flask db migrate で差を記録する

```text
poetry run flask db migrate -m "create project table"
```

```text
INFO  [alembic.runtime.migration] Context impl SQLiteImpl.
INFO  [alembic.runtime.migration] Will assume non-transactional DDL.
INFO  [alembic.runtime.plugins] setting up autogenerate plugin alembic.autogenerate.schemas
INFO  [alembic.runtime.plugins] setting up autogenerate plugin alembic.autogenerate.tables
INFO  [alembic.runtime.plugins] setting up autogenerate plugin alembic.autogenerate.types
INFO  [alembic.runtime.plugins] setting up autogenerate plugin alembic.autogenerate.constraints
INFO  [alembic.runtime.plugins] setting up autogenerate plugin alembic.autogenerate.defaults
INFO  [alembic.runtime.plugins] setting up autogenerate plugin alembic.autogenerate.comments
INFO  [alembic.autogenerate.compare.tables] Detected added table 'project'
INFO  [alembic.autogenerate.compare.constraints] Detected added index 'ix_project_name' on '('name',)'
Generating /Users/taro/projects/redmine-clone/migrations/versions/5fbec48112af_create_project_table.py ...  done
```

大事なのは最後の 3 行です。`Detected added table 'project'` は「`project` の表が無いので足す」という意味です。`Detected added index 'ix_project_name'` は Step 2 の `index=True` から作った索引です。`user` の表は Day 9 から変えていないので記録に入りません。ファイルの名前の頭の番号はあなたの画面では違う文字になります。

#### 記録ファイルを読む

`migrations/versions` にできた 2 本目のファイルを VS Code で開きます。読むだけです。打ちません。`upgrade` の部分は次のとおりです。

```text
def upgrade():
    # ### commands auto generated by Alembic - please adjust! ###
    op.create_table('project',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('name', sa.String(length=100), nullable=False),
    sa.Column('description', sa.Text(), nullable=True),
    sa.Column('status', sa.String(length=20), nullable=True),
    sa.Column('created_at', sa.DateTime(), nullable=True),
    sa.Column('updated_at', sa.DateTime(), nullable=True),
    sa.Column('created_by', sa.Integer(), nullable=True),
    sa.ForeignKeyConstraint(['created_by'], ['user.id'], ondelete='SET NULL'),
    sa.PrimaryKeyConstraint('id')
    )
    with op.batch_alter_table('project', schema=None) as batch_op:
        batch_op.create_index(batch_op.f('ix_project_name'), ['name'], unique=False)

    # ### end Alembic commands ###
```

`sa.ForeignKeyConstraint(['created_by'], ['user.id'], ondelete='SET NULL')` が Step 2 の外部キーです。「`created_by` の列は `user` の表の `id` を指す。ユーザーが消えたら空にする」という決まりがそのまま表に書かれます。`creator` と `created_projects` はどこにもありません。`relationship` で作るのは Python のオブジェクトの属性です。表の列にはなりません。

ファイルの上の方には `down_revision = '0e4a9030c590'` のような行があります。Day 9 の 1 本目の記録の番号です。「この記録は 1 本目の次に当てる」という意味です。

#### flask db upgrade で表を作る

```text
poetry run flask db upgrade
```

```text
INFO  [alembic.runtime.migration] Context impl SQLiteImpl.
INFO  [alembic.runtime.migration] Will assume non-transactional DDL.
INFO  [alembic.runtime.migration] Running upgrade 0e4a9030c590 -> 5fbec48112af, create project table
```

`0e4a9030c590 -> 5fbec48112af` は「1 本目の記録の次に、2 本目を当てた」という意味です。どちらの番号もあなたの画面では違います。

![flask db migrate と upgrade の結果](./screenshots/day14/flask-db.png)

#### プロジェクトを保存して両方向にたどる

表ができました。Step 3 で途中まで試したことを保存まで進めます。すぐ消すユーザー jiro を新しく作り、外部キーの `ondelete="SET NULL"` も見ます。taro と hanako はこの後の Day でも使うので消しません。

```text
poetry run flask shell
```

```text
>>> jiro = User(name="jiro", email="jiro@example.com")
>>> jiro.set_password("himitsu123")
>>> p = Project(name="家計簿アプリ", creator=jiro)
>>> db.session.add(p)
>>> db.session.commit()
>>> p.created_by
3
>>> jiro.created_projects
[<Project 家計簿アプリ>]
>>> db.session.delete(jiro)
>>> db.session.commit()
>>> print(p.created_by)
None
>>> db.session.delete(p)
>>> db.session.commit()
>>> db.session.execute(db.select(Project)).scalars().all()
[]
```

上から順に読みます。

`db.session.add(p)` は `p` だけを足しています。それでも `commit` で jiro も保存されました。`p.creator` が jiro を指しているので SQLAlchemy が一緒に保存したからです。保存した後の `p.created_by` は `3` です。これは jiro の `id` です。数はあなたの画面では違うことがあります。

`jiro.created_projects` は `created_by` が jiro の番号のプロジェクトを表から探したリストです。`<Project 家計簿アプリ>` は Step 2 の `__repr__` の形です。

jiro を消すと `p.created_by` が `None` になりました。プロジェクトは残っています。`ondelete="SET NULL"` の決まりのとおりです。このアプリの設定では手元の SQLite は表の外部キーの決まりを確かめません。代わりに SQLAlchemy が jiro を消す前に `created_by` を空にする命令を送っています。本番の PostgreSQL では表に書いた決まりも働きます。

最後に試しのプロジェクトを消し、表が空 `[]` に戻ったことを確かめました。`exit()` で閉じます。

![flask shell でプロジェクトを保存してたどった結果](./screenshots/day14/flask-shell-project.png)

#### 確認ポイント

- `flask db migrate` に `Detected added table 'project'` が出る
- `flask db upgrade` に `Running upgrade （1 本目の番号） -> （2 本目の番号）, create project table` が出る
- `jiro.created_projects` が `[<Project 家計簿アプリ>]` を返し、jiro を消すと `p.created_by` が `None` になる

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `INFO  [alembic.env] No changes in schema detected.` | Step 4 の `from app.models.project import Project` の行が無い | Step 4 をやり直してから `flask db migrate` を打ち直す |
| `ERROR [flask_migrate] Error: Target database is not up to date.` | `flask db upgrade` の前に `flask db migrate` をもう 1 回打った | `poetry run flask db upgrade` を打つ |
| `sqlalchemy.exc.IntegrityError: (sqlite3.IntegrityError) UNIQUE constraint failed: user.name` | 前に jiro を作って消さずに残っている | `db.session.rollback()` を打って失敗した保存を取り消す。次に `jiro = db.session.execute(db.select(User).filter_by(name="jiro")).scalar_one_or_none()` で取り出し、`p = …` の行から打つ |
| `no such table: project` | `flask db upgrade` を打っていない | `poetry run flask db upgrade` を打つ |

### Step 7: flask run で画面を開いて確かめる（10分）

Step 1 のナビのリンクをブラウザで順に押して確かめます。

```text
poetry run flask run --debug
```

Chrome か Edge で `http://127.0.0.1:5000/` を開き、ナビの右端を見ます。Day 13 の最後に hanako でログインしました。ブラウザを開いたままならナビには `はなこ` と「ログアウト」が出ます。ブラウザを閉じていた場合は「ログイン」と「登録」が出ます。そのときは 2 から始めます。

1. ナビの「ログアウト」を押す
2. ナビの「登録」を押す
3. ナビの「ログイン」を押し、`taro@example.com` と `himitsu123` でログインする
4. ナビの `taro` を押す

1 の「ログアウト」を押すとログイン画面に移り、「ログアウトしました。」が出ます。ナビの右端は「ログイン」と「登録」に変わりました。

![ログアウトした後のナビにログインと登録が出た画面](./screenshots/day14/nav-guest.png)

2 の「登録」で見出し「登録」の画面に移ります。3 ではトップページに移ります。`おかえりなさい、taroさん！` が出て、ナビの右端が `taro` と「ログアウト」になります。今日のゴールの画像の画面です。4 の `taro` で見出し「プロフィール」の画面に移ります。

ターミナルには次の記録が出ます。

```text
127.0.0.1 - - [31/Oct/2026 15:57:14] "GET / HTTP/1.1" 200 -
127.0.0.1 - - [31/Oct/2026 15:57:14] "GET /logout HTTP/1.1" 302 -
127.0.0.1 - - [31/Oct/2026 15:57:14] "GET /login HTTP/1.1" 200 -
127.0.0.1 - - [31/Oct/2026 15:57:14] "GET /register HTTP/1.1" 200 -
127.0.0.1 - - [31/Oct/2026 15:57:14] "GET /login HTTP/1.1" 200 -
127.0.0.1 - - [31/Oct/2026 15:57:15] "POST /login HTTP/1.1" 302 -
127.0.0.1 - - [31/Oct/2026 15:57:15] "GET / HTTP/1.1" 200 -
127.0.0.1 - - [31/Oct/2026 15:57:15] "GET /profile HTTP/1.1" 200 -
```

![ナビのリンクを順に押したときのターミナルの記録](./screenshots/day14/flask-run.png)

URL を 1 度も打っていません。それでも `/logout`・`/register`・`/login`・`/profile` が開かれています。どれもナビの `url_for` が作った URL をブラウザがリンクとして開いたものです。`GET /logout` が `302` なのは Day 13 の `logout` がログイン画面へ `redirect` するからです。時刻はあなたの画面と違います。途中に `GET /favicon.ico` が `404` の行が混じることもあります。Step 5 で見たタブのアイコンを探す記録です。確かめたら Ctrl+C で止めます。

#### 確認ポイント

- ログインしていないとき、ナビの右端に「ログイン」と「登録」が出る
- taro でログインするとナビの右端に `taro` と「ログアウト」が出て、「ログイン」は出ない
- ナビの `taro` を押すとプロフィールの画面に移る

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| ログインした後のどの画面も `InvalidRequestError: When initializing mapper Mapper[User(user)] …` になる | Step 4 の 1 行が無い | Step 4 をやり直し、`flask run` を起動し直す |
| 「メールアドレスまたはパスワードが正しくありません。Invalid credentials.」が出る | taro がいない、またはパスワードが違う | パスワードは Day 12 に入れた `himitsu123` で打ち直す。それでも入れなければ、ナビの「登録」からユーザー名 `taro`・メールアドレス `taro@example.com`・パスワード `himitsu123` で作ってからログインする |
| ナビに名前ではなく何も無いリンクが出る | `{{ current_user.name }}` の綴りが違う | Step 1 のブロックと見比べる |
| `Address already in use` | 別のターミナルで `flask run` が動いたままになっている | そのターミナルで Ctrl+C を押して止める |

### Step 8: git add と git commit でこの Day の終わりを残す（3分）

今日の変更を記録します。先に `git status` で変わったファイルを見ます。

```text
git status
```

```text
On branch main
Changes not staged for commit:
  (use "git add <file>..." to update what will be committed)
  (use "git restore <file>..." to discard changes in working directory)
	modified:   app/models/__init__.py
	modified:   app/models/user.py
	modified:   app/templates/base.html

Untracked files:
  (use "git add <file>..." to include in what will be committed)
	app/models/project.py
	gunicorn.conf.py
	migrations/versions/5fbec48112af_create_project_table.py

no changes added to commit (use "git add" and/or "git commit -a")
```

`migrations/versions` の 2 本目の記録も入っています。記録は Git に入れます。Day 9 で見たとおりです。公開した先のデータベースにも同じ記録を当てて手元と同じ `project` の表を作るためです。

```mermaid
flowchart LR
    A["base.html・project.py・user.py<br>__init__.py・gunicorn.conf.py<br>2 本目の記録"] -->|git add .| B["次の記録に入れるもの"]
    B -->|git commit| C["今日の記録"]
```

```text
git add .
git commit -m "ナビの仕上げとProjectモデルとgunicornの設定を足す"
git log --oneline -1
```

```text
[main 1efb80a] ナビの仕上げとProjectモデルとgunicornの設定を足す
 6 files changed, 97 insertions(+)
 create mode 100644 app/models/project.py
 create mode 100644 gunicorn.conf.py
 create mode 100644 migrations/versions/5fbec48112af_create_project_table.py
1efb80a ナビの仕上げとProjectモデルとgunicornの設定を足す
```

`6 files changed, 97 insertions(+)` の 97 行にはコマンドが作った記録のファイルの行も入っています。先頭の 7 文字と記録の番号はあなたの画面では違う文字になります。

![git status から git log までの結果](./screenshots/day14/git-commit.png)

#### 確認ポイント

- `git log --oneline -1` に `ナビの仕上げとProjectモデルとgunicornの設定を足す` が出る
- `git status` を打ち直すと `nothing to commit, working tree clean` が出る

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `git log --oneline -1` に昨日のメッセージが出る | `git commit` の前に `git add .` を打たなかった | `git add .` を打ってから `git commit` を打ち直す |
| `git status` に `migrations/versions` のファイルが出ない | Step 6 の `flask db migrate` を打っていない | Step 6 をやり直す |

## 今日手に入れたもの

ナビの右端がログインしているかどうかで変わるようになりました。ログインしていない人には「ログイン」と「登録」、ログインした人には自分の名前と「ログアウト」が出ます。昨日作った画面へ URL を打たずに移れます。

データベースに `project` の表ができました。`created_by` の列にはユーザーの番号だけを入れ、`p.creator` と `taro.created_projects` で両方向にたどれます。ユーザーが消えてもプロジェクトは残り、`created_by` が空になることも自分の手で確かめました。

`gunicorn.conf.py` もそろいました。公開する Day には Render がこのファイルを読み、ワーカー 2 つでアプリを動かします。

## 今日学んだ用語

| 用語 | 意味 |
|------|------|
| 外部キー | 別の表の行の番号を入れておく列。`db.ForeignKey("user.id")` で、`user` の表の `id` のどれかが入ると決める |
| 一対多 | 1 人のユーザーに、いくつものプロジェクトがつながる形 |
| `relationship` | 外部キーの番号から相手の行を探し、オブジェクトで渡す道。表の列にはならない |
| `back_populates` | 2 本の `relationship` を対にする引数。片方を変えると、もう片方も合わせて変わる |
| `ondelete="SET NULL"` | 指している相手の行が消えたら、外部キーの列を空にする決まり |
| インデックス（索引） | 列の値で探すときのために、データベースが先に並べておく表。`index=True` で作る |
| gunicorn | 公開したアプリへのリクエストを受け、ワーカーに配る Web サーバー |
| ワーカー | gunicorn の親からリクエストを受け取り、アプリで返事を作る子のプロセス |
| ポート | 1 台のパソコンの中で、どのプログラムあてのリクエストかを分ける番号 |
| `0.0.0.0` | このパソコンのすべての入口で待ち受けることを表す書き方 |

## 理解チェック

今日書いたコードと出た結果を思い出しながら答えてみてください。答えは各問のすぐ下にあります。

**Q1. プロジェクトの表には作った人の名前を入れません。代わりに `user` の表の `id` を入れるのはなぜですか。**

A. 名前を書き写すとユーザーが名前を変えたときに写しが古いまま残るからです。番号だけを入れておけば名前はいつも `user` の表の今の値を `p.creator.name` で読めます。

**Q2. Step 3 の後、`from app.models.project import Project` を打たずにユーザーを探すとエラーになりました。Step 4 の 1 行で直ったのはなぜですか。**

A. `User` の `created_projects` は `"Project.created_by"` を文字で書いています。SQLAlchemy は読み込み済みのクラスから `Project` を探します。`app/models/__init__.py` は `create_app` が必ず読み込むファイルです。そこに 1 行足せばアプリが起きた時点で `Project` が読み込まれます。

**Q3. 手元で gunicorn を起動すると `Listening at` の行に `0.0.0.0:8000` が出ました。Render では何番のポートで待ち受けますか。**

A. Render が環境変数 `PORT` で渡した番号です。`bind` は `os.environ.get('PORT', '8000')` です。`PORT` があればその値を、無ければ `8000` を使います。

## 次回予告

明日はプロジェクトのメンバーを入れる表を作ります。1 つのプロジェクトに何人ものメンバーがいて、1 人のユーザーがいくつものプロジェクトに入る形です。今日の一対多ではこの形を表せません。2 つの表の間にもう 1 つ表を置いて表します。

プロジェクトの状態と優先度に使う選択肢の決まりと、プロジェクトを作るフォームも書きます。

---

## 次に読むもの

- 前の日: [Day 13](./day13_ユーザー登録・ログアウト・プロフィール.md)
- 次の日: [Day 15](./day15_プロジェクトのメンバー・状態と優先度のEnum・フォーム.md)
- 最初の日: [Day 1](./day01_ターミナルを開きPythonを入れて値と変数を試す.md)

<!-- textlint-disable ja-technical-writing/ja-no-mixed-period, ja-technical-writing/no-doubled-conjunction, ja-technical-writing/no-exclamation-question-mark -->

---

## 奥付

| | |
|---|---|
| タイトル | Day 14: ナビの仕上げ、Project モデル、gunicorn |
| 著者 | 磯貝光佑 |
| 版 | 第1版（2026年10月31日） |

© 2026 磯貝光佑

本書は購入者個人の利用に限ります。本書に掲載されたコードの写経、および自分のプロジェクトへの転用・改変は自由です。本書（PDF・Markdown）および付属コードの再配布・転売・第三者との共有は、形態を問わず禁止します。

<!-- textlint-enable ja-technical-writing/ja-no-mixed-period, ja-technical-writing/no-doubled-conjunction, ja-technical-writing/no-exclamation-question-mark -->
