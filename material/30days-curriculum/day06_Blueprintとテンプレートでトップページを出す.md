# Day 6: Blueprint とテンプレートでトップページを出す

Day 5 では `create_app` に設定を読み込ませました。今ブラウザで `http://127.0.0.1:5000/` を開くと、まだ `Not Found` が出ます。`/` を受け持つ関数がアプリのどこにも無いからです。

今日はその関数を書きます。関数が返す画面は Day 3 で読んだ `base.html` を外枠にして作ります。

## 今日のゴール

Day 6 を終えると `http://127.0.0.1:5000/` に、白い帯と大きな `Redmine Clone` の見出しが付いたトップページが出ます。URL を受け持つ関数と画面のファイルを決まったフォルダに分けて置けるようにもなります。

- [ ] `app/routes/main.py` に `main_bp` と `/` を受け持つ関数 `index` を書く
- [ ] `app/templates/main/index.html` に `base.html` を外枠にしたトップページを書く
- [ ] `create_app` で `main_bp` をアプリに登録する。`flask routes` に `/` の行が増えたことを確かめる
- [ ] `flask run --debug` で起動する。ブラウザでトップページとページのソースを確かめる
- [ ] 3 つのファイルを 4 回目の commit にする

## なぜこれをやるのか

このアプリは最後にはログイン・プロジェクト・タスク・コメント・検索など 40 を超える URL を持ちます。それを全部 `app/__init__.py` に書くと、1 つのファイルが数百行になります。タスクの画面を直したいときに、関係の無いログインの行まで読むことになります。

そこで URL を受け持つ関数を機能ごとのファイルに分けます。分けた 1 つのまとまりを Flask では Blueprint（ブループリント）と呼びます。今日はトップページ用の `main_bp` を 1 つ作ります。後の Day ではログイン用やタスク用の Blueprint を同じ形で増やします。今日の形を覚えておけば、その日は中身の違いだけを読めば済みます。

画面の HTML も Python のコードとは別のファイルに置きます。Day 3 で読んだ `base.html` には `{% block content %}` の空きがありました。今日はその空きに入れる中身を書きます。上の帯や下の帯は `base.html` に 1 回だけ書いてあります。だからトップページのファイルには中身の 4 行だけを書けば済みます。

### 新しく学ぶ概念

| 概念 | 読み方 | 役割 | 例え |
|------|--------|------|------|
| Blueprint | ブループリント | URL を受け持つ関数を機能ごとにまとめた入れ物。アプリに登録すると中の関数がルートの一覧に加わる | 学校の教科ごとの時間割。国語の先生の受け持ちを 1 枚にまとめ、学校全体の時間割に貼り付ける |
| テンプレートと `render_template` | テンプレート・レンダー・テンプレート | `app/templates` に置いた HTML のひな形を読む。`{{ }}` や `{% %}` を実行した結果の HTML を作る | 年賀状の印刷の型。決まった型に名前と住所を流し込んで 1 枚ずつ刷る |
| テンプレートの継承 | けいしょう | `{% extends %}` で外枠のファイルを指定する。外枠の `{% block %}` の空きを自分の中身で埋める | お弁当箱。箱と仕切りは毎日同じで、仕切りの中のおかずだけを毎日入れ替える |

Step 1 で `@` で始まる行（デコレーター）も出てきます。これは Blueprint を使うときの決まった書き方として読むだけにします。デコレーターを自分で作る方法はこの教材では扱いません。

## 実装ステップ一覧

| ステップ | 作業内容 | 所要時間 |
|---------|---------|---------|
| Step 1 | main_bp とトップのルートを書く | 11分 |
| Step 2 | トップのテンプレートを書く | 11分 |
| Step 3 | main_bp を登録する | 9分 |
| Step 4 | flask run で画面を開いて確かめる | 10分 |
| Step 5 | git add と git commit でこの Day の終わりを残す | 3分 |

**合計時間**: 約 44 分です。

表の分は手を動かす時間です。Blueprint とテンプレートの説明を読む時間と、エラーを直す時間に 40 分ほどを足してください。全部で約 84 分です。

### Step 1: main_bp とトップのルートを書く（11分）

`/` を受け持つ関数 `index` を、Blueprint の `main_bp` に入れて書きます。置き場は新しく作る `app/routes` フォルダです。URL を受け持つファイルを全部このフォルダに集めます。そうすれば「URL の関数はどこか」と迷ったときに開く場所が 1 つに決まります。

#### routes フォルダと main.py を作る

VS Code の左の一覧で `app` フォルダを右クリックします。`New Folder...` を選んで `routes` と打ちます。できた `routes` を右クリックして `New File...` を選び、`main.py` と打ちます。

```text
redmine-clone/
├── app/
│   ├── __init__.py
│   ├── routes/
│   │   └── main.py   ← 今作る
│   ├── static/
│   └── templates/
├── config.py
└── pyproject.toml など
```

`routes` には `__init__.py` を作りません。Day 2 では `__init__.py` を置いたフォルダをパッケージと呼びました。`app` に `__init__.py` があるのは、その中に `create_app` を書くためです。`routes` のほうには `__init__.py` に書くものがありません。今の Python は `__init__.py` が無いフォルダも `import` で読み込めます（名前空間パッケージと呼ぶ形です）。だからファイルを増やさずにおきます。

作った `main.py` に次の内容を書きます。コードの 1 行目の `# filepath:` の行は打ちません。下の説明の「〜行目」は、Day 4 と同じく `# filepath:` の行を数えない、あなたのファイルの行番号です。

```python
# filepath: app/routes/main.py
# -*- coding: utf-8 -*-

from flask import Blueprint, current_app, render_template

# Blueprintの作成 - これがFlaskの基本的な仕組み
main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    # 後の Day に作るエンドポイントへ redirect せず、最初の Day から出せる案内ページを返す
    return render_template("main/index.html")
```

書いたら Ctrl+S（macOS は Command+S）で保存します。

#### 上から順に読む

ファイルの 1 行目の `# -*- coding: utf-8 -*-` は「このファイルの文字は UTF-8（日本語も表せる文字の決まり）で書いた」という印です。今の Python は印が無くても UTF-8 として読みます。動きは変わりませんが、このアプリの Python のファイルはもとからこの行で始まる書き方をしています。それにそろえて書いておきます。

`from flask import` の行で 3 つの名前を取り出します。`Blueprint` は今日の入れ物を作るクラス（Day 5 で見た、値と関数をまとめたもの）、`render_template` は画面のファイルから HTML を作る関数です。`current_app` は今日は使いません。後の Day でアプリの状態を確かめる URL を作るときに使う名前です。Day 4 の `app/__init__.py` と同じく、後で `import` の行を書き直さずに済むように今日のうちに書いておきます。VS Code はまだ使っていない名前を薄い色で表示します。エラーではありません。


5 行目のコメントは次の行で Blueprint を作ることを書いたメモです。

`main_bp = Blueprint("main", __name__)` で Blueprint を 1 つ作り、変数 `main_bp` に入れます。1 つ目の `"main"` はこの Blueprint の名前です。中の関数は `main.index` のように「Blueprint の名前.関数の名前」で呼ばれます。この呼び名をエンドポイント（URL を受け持つ関数に付いた名前）と呼びます。Day 4 の `flask routes` の表の `Endpoint` の列に出ていた名前です。2 つ目の `__name__` は Day 4 の `Flask(__name__, ...)` と同じです。このファイルのモジュール名 `app.routes.main` に置き換わります。

#### @ で始まる行は関数に役目を付ける

`@main_bp.route("/")` のように `@` で始まり、すぐ下の `def` に掛かる行をデコレーター（関数に役目を付け足す書き方）と呼びます。この行は「下の関数 `index` を `/` の受け持ちとして `main_bp` に書き留める」という意味です。`@` の行と `def` の行の間には何も挟みません。

```mermaid
flowchart LR
    A["@main_bp.route(#quot;/#quot;)"] -->|書き留める| B["main_bp の中の<br>ルートの一覧<br>/ → index"]
    B -.->|Step 3 で登録するまで<br>アプリは知らない| C["アプリの<br>ルートの一覧"]
```

書き留める先は `main_bp` です。この時点のアプリはまだ何も知りません。後の Day で作るタスク用の Blueprint は `url_prefix="/tasks"` の引数を足して作ります。そうすると中の関数の URL の頭に `/tasks` がそろって付きます。`main_bp` はトップページの `/` を受け持つので、頭に何も付けません。

`index` の中身は `render_template("main/index.html")` の結果を返す 1 行です。`render_template` は `app/templates` の中から `main/index.html` を探します。見つけたファイルを HTML の文字の並びにして返します。返した HTML がそのままブラウザへの返事になります。そのファイルは次の Step で作ります。

11 行目のコメントにある redirect（ブラウザに別の URL を開き直させる返事）は、ログインの画面ができた後で使う返し方です。トップページは Day 6 の時点で出せる画面にしたいので、ここでは画面のファイルを返します。

`index` の上のメモにある redirect は、Day 3 の表で見た `302` の返事を返し、ブラウザを別の URL へ移らせることです。トップページを開いたら、タスクの一覧のような別の画面へすぐ移す作り方もあります。その一覧の画面は後の Day まで作りません。そこでこのアプリのトップページは移さずに、その場で案内の画面を返します。

#### 対話モードで main_bp を取り出す

`redmine-clone` の中で次の命令を打って対話モードを開きます。

```text
poetry run python
```

`>>>` が出たら、その後ろに次の 4 行を 1 行ずつ打ちます。`>>>` は打ちません。`>>>` の付いていない行は Python が返した値です。

```text
>>> from app.routes.main import main_bp
>>> main_bp
<Blueprint 'main'>
>>> main_bp.name
'main'
>>> exit()
```

`from app.routes.main import main_bp` は「`app` フォルダの `routes` フォルダの `main.py` から `main_bp` を取り出す」行です。フォルダの区切りを `.` で書きます。`.` がフォルダの区切りに使われているので、ファイル名の `.py` は書きません。`<Blueprint 'main'>` は「名前が `main` の Blueprint」という表示です。最後の `exit()` で対話モードを閉じます。

続けてアプリのルートの一覧を見ます。

```text
poetry run flask routes
```

```text
Endpoint  Methods  Rule
--------  -------  -----------------------
static    GET      /static/<path:filename>
```

表は Day 4 と同じ 1 行のままです。`main.py` を書いただけでは、アプリは `main_bp` を読み込みません。`create_app` の中にまだ `main_bp` の名前が 1 回も出てこないからです。アプリに知らせる行は Step 3 で足します。

#### 確認ポイント

- 対話モードで `main_bp` を打つと `<Blueprint 'main'>` が出る
- `poetry run flask routes` の表はまだ `static` の 1 行だけ

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `ModuleNotFoundError: No module named 'app.routes'` | `routes` フォルダを `redmine-clone` の直下に作った。`app` の中にあるべきフォルダ | VS Code の一覧で `routes` フォルダを `app` フォルダの上へドラッグして移す |
| `ModuleNotFoundError: No module named 'app.routes.main'` | ファイルの名前が `main.py` になっていない（`mian.py` など） | 一覧でファイルを右クリックし、`Rename...` で `main.py` に直す |
| `NameError: name 'main_bp' is not defined. Did you mean: 'mian_bp'?` のように `Did you mean:` の後ろに打ち間違えた名前が出る | 6 行目の `main_bp =` の名前を打ち間違えた | 6 行目を `main_bp = Blueprint("main", __name__)` に直す |
| `NameError: name 'mian_bp' is not defined. Did you mean: 'main_bp'?` のように `Did you mean:` の後ろに正しい名前が出る | 9 行目の `@main_bp.route` の名前を打ち間違えた | 9 行目を `@main_bp.route("/")` に直す |
| `SyntaxError: invalid syntax` の上に `@main_bp.route("/"):` の行が出る | `@` の行の最後に `:` を付けた | `@` の行の最後には何も付けない。`:` を付けるのは `def` の行だけ |

### Step 2: トップのテンプレートを書く（11分）

`index` が返す画面のファイルを書きます。画面の HTML は Python のファイルと分けて `app/templates` に置きます。Day 4 で見たとおり、`Flask(__name__, ...)` は `app` フォルダの中の `templates` フォルダを見つけます。`render_template` が探すのはこのフォルダの中だけです。

#### templates の中に main フォルダを作る

`app/templates` を右クリックして `New Folder...` を選び、`main` と打ちます。できた `main` を右クリックして `New File...` を選び、`index.html` と打ちます。

```text
redmine-clone/
└── app/
    ├── routes/
    │   └── main.py
    └── templates/
        ├── base.html       ← 配布のファイル（外枠）
        ├── errors/
        │   └── error.html
        └── main/
            └── index.html  ← 今作る
```

`index.html` は `templates` の中の `main` フォルダに入れます。Blueprint ごとに画面のファイルを分けるためです。後の Day で作るタスクの一覧の画面は `task/list.html` になります。プロジェクトの一覧の画面は `project/list.html` です。フォルダを分けておけば同じ `list.html` の名前でもぶつかりません。

作った `index.html` に次の内容を書きます。1 行目の `{# filepath: … #}` の行は打ちません。

```jinja
{# filepath: app/templates/main/index.html #}
{% extends "base.html" %} {% block title %}Redmine Clone{% endblock %}
{% block content %}
<div class="hero">
  <h1 class="hero-title">Redmine<span class="brand-mark"> Clone</span></h1>
  <p class="hero-body">プロジェクトとタスクを管理するアプリです。上のメニューから始めてください。</p>
</div>
{% endblock %}
```

書いたら保存します。HTML のファイルに書く `{# … #}` は Jinja のメモの書き方です。Python のファイルの `#` にあたります。

#### extends と block で外枠に中身を入れる

1 行目の `{% extends "base.html" %}` は「このファイルは `base.html` を外枠にする」という指定です。外枠を指定したファイルで使われるのは、`{% block 名前 %}` と `{% endblock %}` で囲んだ部分だけです。囲んだ中身は外枠の同じ名前の `{% block %}` の場所に入ります。

```mermaid
flowchart LR
    subgraph I["main/index.html"]
        T["block title<br>Redmine Clone"]
        C["block content<br>見出しと 1 行の説明"]
    end
    subgraph B["base.html（外枠）"]
        BT["#lt;title#gt; の中の<br>block title"]
        BC["帯の下の<br>block content"]
    end
    T --> BT
    C --> BC
    B --> H["ブラウザに返す<br>1 枚の HTML"]
```

| block の名前 | `base.html` での場所 | `index.html` で入れる中身 |
|-------------|---------------------|-------------------------|
| `title` | 6 行目の `<title>` の中。ブラウザのタブに出る | `Redmine Clone` |
| `content` | 31 行目。上の帯と下の帯の間 | 見出しと 1 行の説明 |

1 行目には `{% extends %}` と `{% block title %}…{% endblock %}` の 2 つが並んでいます。この並びは元のアプリのファイルの書き方のままです。Jinja は `{% %}` の間の空白や改行を区切りとして読むだけなので、2 行に分けても同じ画面になります。ただ確認ポイントで 1 行目を見比べるので、上のとおり 1 行に書いておきます。

`base.html` の `title` の block には、もともと `Redmine Clone` が書いてありました。中身を入れなかった block は外枠に書いてあった中身のまま使われます。今日は同じ文字なので画面は変わりません。タスクの画面を作る日には、タブの題名をその画面の名前に入れ替えます。

`hero`・`hero-title`・`hero-body`・`brand-mark` は、配布の `app/static/tokens.css` に書いてある class です。`hero` は中身を中央にそろえて上下に広い余白を取り、`hero-title` は見出しを大きく太くし、`hero-body` は説明の文を少し大きな灰色の文字にします。`brand-mark` は ` Clone` の文字をアプリの色（赤）にします。CSS は作者が書いて配布物に入れたので、あなたはテンプレートに class の名前を書くだけです。

見出しを `<h1>` にするのは、1 つのページのいちばん上の見出しは `<h1>` 1 つにする決まりがあるからです。ブラウザや検索サイトは `<h1>` をそのページの題名として読みます。見た目の大きさは `hero-title` の class が決めます。

`index.html` には `<html>` も `<body>` も上の帯も書いていません。どれも `base.html` が持っています。新しい画面を作るたびに書くのは block の中身だけです。帯に並べる物を変えたくなったら `base.html` の 1 か所を直します。それだけで全部の画面に反映されます。色は配布の `tokens.css` が決めていて、Day 30 で書き換えます。

#### 確認ポイント

- VS Code の一覧で `app/templates/main/index.html` の位置にファイルがある
- 1 行目が `{% extends "base.html" %}` で始まり、最後の行が `{% endblock %}` になっている

ブラウザで確かめるのは Step 4 です。今は `main_bp` がアプリに登録されていないので、ファイルが正しくても画面には出ません。

#### よくあるエラー

ここで書いた間違いは Step 4 でブラウザを開いたときにエラーの画面として出ます。`--debug` で起動していれば、画面のいちばん上にエラーの名前と文が出ます。その文を左の列と比べます。

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `jinja2.exceptions.TemplateNotFound: main/index.html` | `index.html` を `templates` の直下に作った。`main` フォルダに入っていない | 一覧で `index.html` を `main` フォルダの上へドラッグして移す |
| `jinja2.exceptions.TemplateNotFound: base.htm` のように名前が出る | `{% extends "…" %}` の中の名前を打ち間違えた | 出た名前を見て `"base.html"` に直す |
| `jinja2.exceptions.TemplateSyntaxError: Unexpected end of template.` で始まる文 | 最後の `{% endblock %}` が無い | ファイルの最後に `{% endblock %}` の行を足す |

### Step 3: main_bp を登録する（9分）

Step 1 で作った `main_bp` を `create_app` の中でアプリに登録します。`main_bp` に書き留めた `/ → index` は、登録した時点でアプリのルートの一覧に写されます。

#### create_app に 3 行足す

次のコードの印は Day 5 と同じ `# ◆ create_app を置き換え` です。ただし今日は関数を打ち直しません。コードの中の `# ...` は「ここにある今の行はそのまま残す」という印で、`def create_app` の次の行から `elif config_object is not None:` の手前までの Day 5 の行を指しています。

あなたがすることは、`app.config.from_object(config_object)` の行の下に 3 行を足すことだけです。関数を消してこのコードを丸ごと貼ると、Day 5 の行が消えて Step 3 のよくあるエラーの表の 1 行目のエラーになります。

```python
# filepath: app/__init__.py
# ◆ create_app を置き換え
def create_app(config_object=None, instance_path=None):
    # ...
    elif config_object is not None:
        app.config.from_object(config_object)
    from app.routes.main import main_bp

    app.register_blueprint(main_bp)

    return app
```

`# ...` の行は打ちません。`def create_app` の行から `elif config_object is not None:` の行の手前までは、Day 5 で書いた行を 1 字も変えません。`# ...` の前後に載せた `def create_app` の行と `elif` の行は、足す場所を探すための目印です。

足すのは `app.config.from_object(config_object)` の下の 3 行です。`from app.routes.main import main_bp` と、空行と、`app.register_blueprint(main_bp)` です。`return app` の行は Day 5 のまま残します。足す行の字下げは空白 4 つで、`elif` の行と同じ深さです。`if` の中ではなく `create_app` の中に入れるためです。

| 行 | 意味 |
|----|------|
| `from app.routes.main import main_bp` | Step 1 の対話モードで打ったのと同じ行。`main.py` を読み込み、`main_bp` を取り出す |
| `app.register_blueprint(main_bp)` | `main_bp` に書き留めてあるルートを、アプリのルートの一覧に写す |

`import` の行は `create_app` の中に置きます。ファイルの先頭に置くとエラーになる日が来るからです。後の Day では `main.py` の側が `from app import db` のように `app/__init__.py` から名前を取り出します。`app/__init__.py` の先頭で `main.py` を読み込むと、`app/__init__.py` を読んでいる途中で `main.py` が `app` から名前を取り出そうとします。その名前はまだ作られていないのでエラーになります。`create_app` の中に書いておきます。`create_app()` が呼ばれる時点では `app/__init__.py` は最後まで読み終わっています。

#### flask routes で一覧が増えたことを見る

```text
poetry run flask routes
```

```text
Endpoint    Methods  Rule
----------  -------  -----------------------
main.index  GET      /
static      GET      /static/<path:filename>
```

`main.index` の行が増えました。`Endpoint` は Step 1 で決めた Blueprint の名前 `main` と関数の名前 `index` をつないだものです。`Rule` は `@main_bp.route("/")` に書いた `/` です。`Methods` の `GET` は、`route` に頼み方を指定しなかったときの決まりの値です。

```mermaid
sequenceDiagram
    participant C as Flask の命令
    participant A as create_app()
    participant M as app/routes/main.py
    C->>A: create_app() を呼ぶ
    A->>M: from app.routes.main import main_bp
    M-->>A: main_bp（中のルートの一覧に / → index）
    A->>A: register_blueprint(main_bp)<br>ルートの一覧に main.index を足す
    A-->>C: app を返す
```

#### 確認ポイント

- `poetry run flask routes` の表に `main.index  GET  /` の行がある

#### よくあるエラー

`flask routes` がエラーで止まると、`Traceback` から始まる 30 行ほどの文が出ます。途中には `click` や `flask/cli.py` のような自分で書いていないファイルの名前が並びます。エラーの名前と文は最後の行に出ます。読み方は Day 4 や Day 5 と同じです。最後の行を表の左の列と比べます。

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `SyntaxError: invalid syntax` で、その上に `elif config_object is not None:` の行と `^^^^` が出る | `create_app` を消して上のコードを丸ごと貼った。`# ...` の行が Day 5 の行の代わりに入り、`if` の無い `elif` が残った | Day 5 の Step 3 のコードで `create_app` を書き直し、`app.config.from_object(config_object)` の行の下に 3 行だけを足す |
| `NameError: name 'main_bp' is not defined` | `from app.routes.main import main_bp` の行が無い | `register_blueprint` の行の上に `import` の行を足す |
| `UnboundLocalError: cannot access local variable 'main_bp' where it is not associated with a value` | `import` の行だけを空白 8 つで字下げした。`import` の行が `elif` の中に入り、設定を渡されないときは実行されない | 足した行を `elif` の行と同じ空白 4 つにそろえる |
| 表が `static` の 1 行のまま | `app.register_blueprint(main_bp)` の行が無い。足した 3 行を全部空白 8 つで字下げしたときと保存していないときも同じになる | 行を足して空白 4 つにそろえる。保存してから `flask routes` を打ち直す |

### Step 4: flask run で画面を開いて確かめる（10分）

アプリを起動し、`/` にトップページが出ることを確かめます。Day 4 と Day 5 で `Not Found` だった URL です。

```text
poetry run flask run --debug
```

Chrome か Edge で `http://127.0.0.1:5000/` を開きます。上の白い帯の左に、赤い四角の印と `Redmine Clone` の文字が出ます。その下の灰色の背景の中央に、赤い印と大きな `Redmine Clone` の見出しと 1 行の説明が出ます。見出しは `Clone` の部分だけが赤です。Day 3 では白いだけだった画面に色が付きました。Flask が `base.html` の 9 行目の `{{ url_for('static', filename='tokens.css') }}` を `/static/tokens.css` に書き換えたからです。ブラウザがその URL を頼むと、Flask は `app/static` の中の `tokens.css` を返します。

![白い帯の下の灰色の背景に、赤い印と Redmine Clone の見出しと説明の 1 行が出たトップページ](./screenshots/day06/top-page.png)

帯の左の `Redmine Clone` をクリックすると、同じトップページが開き直します。帯の右側のメニューはまだ空です。説明の文にある「上のメニュー」は、ログインやタスクの画面ができた日に 1 つずつ並びます。

![flask routes と flask run の結果と、ブラウザから頼まれたときのログ](./screenshots/day06/flask-run.png)

ターミナルの下の 2 行がブラウザから頼まれたときのログです。`"GET / HTTP/1.1" 200` は「`/` を `GET` で頼まれ、`200`（うまく返せた）を返した」という意味です。Day 5 まではここが `404` でした。`/favicon.ico` は今日もルートが無いので `404` のままです。画像は Linux のパソコンで採りました。時刻と `Debugger PIN` の数字はあなたの画面と違います。

#### ページのソースで {% %} が消えたことを見る

ページの何も無い所を右クリックします。`ページのソースを表示`（英語の画面では `View page source`）を選びます。ブラウザが受け取った HTML が新しいタブに出ます。その中から 4 か所を抜き出したのが次の行です。読むだけで、打ちません。

```text
    <title>Redmine Clone</title>
    <link href="/static/tokens.css" rel="stylesheet" />
        <a class="navbar-brand" href="/">Redmine<span class="brand-mark"> Clone</span></a>
  <h1 class="hero-title">Redmine<span class="brand-mark"> Clone</span></h1>
```

Day 3 でファイルのまま開いた `base.html` には `{% block title %}` や `{{ url_for('main.index') }}` がそのまま出ていました。今日の HTML からはどちらも消えています。ブラウザへ返す前に `render_template` が実行したからです。

| `base.html` に書いてあるもの | 返した HTML での姿 | 何が起きたか |
|---------------------------|------------------|-------------|
| `{% block title %}Redmine Clone{% endblock %}` | `Redmine Clone` | block の印が消え、中身だけが残った |
| `{{ url_for('main.index') }}` | `/` | `{{ }}` の中を実行し、結果の値を書き込んだ |
| `{{ url_for('static', filename='tokens.css') }}` | `/static/tokens.css` | 同じく実行した。`static` は `app/static` のファイルを返す URL の名前 |
| `{% block content %}{% endblock %}` | `<h1 class="hero-title">Redmine<span class="brand-mark"> Clone</span></h1>` ほか | `index.html` の block の中身が入った |

`{{ }}` は「中の式を実行して、結果をその場所に書く」という Jinja の印です。`url_for('main.index')` は「エンドポイントが `main.index` の関数を受け持つ URL を返す」関数です。Step 3 の表から `/` を見つけて返しました。

```mermaid
sequenceDiagram
    participant B as ブラウザ
    participant F as Flask のアプリ
    participant T as app/templates
    B->>F: GET /
    F->>F: ルートの一覧で / を探す → main.index
    F->>T: render_template("main/index.html")
    T-->>F: base.html に index.html の中身を入れた HTML
    F-->>B: 200 と HTML
```

確かめたらページのソースのタブを閉じます。ターミナルで Ctrl+C を押してアプリを止めます。

#### 確認ポイント

- `http://127.0.0.1:5000/` に `Redmine Clone` の見出しが出る
- 白い帯の左に `Redmine Clone` の文字が出て、クリックすると `/` が開く
- 背景が薄い灰色になり、見出しの ` Clone` が赤い
- ターミナルに `"GET / HTTP/1.1" 200` の行が出る
- ページのソースに `{%` と `{{` が 1 つも出てこない

#### よくあるエラー

`--debug` で起動していると、エラーの画面のいちばん上にエラーの名前と文が出ます。ターミナルにも同じ文が `Traceback` の最後の行として出ます。

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `NameError: name 'render_template' is not defined` | `main.py` の `from flask import` の行に `render_template` が無い | 3 行目を `from flask import Blueprint, current_app, render_template` に直す |
| `werkzeug.routing.exceptions.BuildError: Could not build url for endpoint 'main.index'. Did you mean 'mian.index' instead?` | `Blueprint("…", __name__)` の名前を打ち間違えた（`'mian.index'` の部分に打った名前が出る） | `main.py` の 6 行目を `Blueprint("main", __name__)` に直す。`base.html` の `url_for('main.index')` はこの名前を使う |
| `Not Found` の画面のまま | `@main_bp.route("/")` の行が無いか、Step 3 の `register_blueprint` の行が無い | `flask routes` を打つ。`main.index` の行が無ければ Step 1 と Step 3 のコードを見比べる |
| `jinja2.exceptions.TemplateNotFound` で始まる文 | Step 2 のファイルの置き場か名前が違う | Step 2 のよくあるエラーの表を見る |
| `Address already in use` | 別のターミナルで `flask run` が動いたままになっている | そのターミナルで Ctrl+C を押して止める |
| 上の行の後に `On macOS, try searching for and disabling 'AirPlay Receiver'` が続く（macOS） | macOS の AirPlay レシーバー（画面を受け取る機能）が 5000 番を使っている | Day 4 と同じ直し方です。システム設定の「一般」→「AirDrop と Handoff」で「AirPlay レシーバー」をオフにしてから起動し直す |

### Step 5: git add と git commit でこの Day の終わりを残す（3分）

今日の変更を記録します。先に `git status` で何が記録に入るかを見ます。

```text
git status
```

```text
On branch main
Changes not staged for commit:
  (use "git add <file>..." to update what will be committed)
  (use "git restore <file>..." to discard changes in working directory)
	modified:   app/__init__.py

Untracked files:
  (use "git add <file>..." to include in what will be committed)
	app/routes/
	app/templates/main/

no changes added to commit (use "git add" and/or "git commit -a")
```

`Untracked files` にはフォルダの名前が並びます。`app/routes/` も `app/templates/main/` も、中身が全部初めて記録に入るものだからです。Git はそのときファイルの名前を出さず、フォルダの名前だけを見せます。

```mermaid
flowchart LR
    A["app/__init__.py<br>app/routes/main.py<br>app/templates/main/index.html"] -->|git add .| B["次の記録に入れるもの"]
    B -->|git commit| C["4 回目の記録"]
```

```text
git add .
git commit -m "Blueprint とテンプレートでトップページを出す"
git log --oneline
```

`git commit` を打つと次の 4 行が出ます。Windows では、その前に `LF will be replaced by CRLF` を含む `warning:` の行が出ることがあります。Day 4 で見たとおりエラーではありません。そのまま進めます。

```text
[main 30a09db] Blueprint とテンプレートでトップページを出す
 3 files changed, 22 insertions(+)
 create mode 100644 app/routes/main.py
 create mode 100644 app/templates/main/index.html
```

`3 files changed` の 3 つは、`app/__init__.py`・`app/routes/main.py`・`app/templates/main/index.html` です。`create mode` の 2 行は、今回初めて記録に入ったファイルの印です。

`git log --oneline` には記録が 4 行並びます。行の先頭の 7 文字はあなたの画面では違う文字になります。

```text
30a09db Blueprint とテンプレートでトップページを出す
019453c 設定を config.py と .env に分ける
8f38123 create_app でアプリを起動できるようにする
9a736e1 配布物を展開した直後の状態
```

![git status から git log までの結果](./screenshots/day06/git-commit.png)

#### 確認ポイント

- `git commit` の出力に `3 files changed` が出る
- `git log --oneline` に記録が 4 行並ぶ

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `git log --oneline` に 3 行しか出ない | `git commit` の前に `git add .` を打たなかった | `git add .` を打ってから `git commit` を打ち直す |
| `nothing to commit, working tree clean` | `git commit` をすでに打ち終えていて、記録に入れる変更が残っていない | `git log --oneline` を打つ。先頭の行が今日の記録なら何もしなくてよい |
| `LF will be replaced by CRLF` を含む `warning:` の行（Windows） | Windows 用の Git が改行の書き方の違いを知らせている | エラーではない。そのまま進めてよい（Day 4 の Step 2 と同じ） |

## 今日手に入れたもの

`app/routes/main.py` に Blueprint の `main_bp` を作り、`/` を受け持つ `index` を書きました。`app/templates/main/index.html` には `base.html` を外枠にした中身を書きました。`create_app` が `main_bp` を登録したので、`flask routes` の表に `main.index` が増えました。

ブラウザで開いた `/` は、Day 5 までの `Not Found` から帯と見出しの付いたトップページに変わりました。ページのソースを見ると `{% %}` と `{{ }}` は消え、実行した結果だけが届いていました。4 回目の記録も残りました。

## 今日学んだ用語

| 用語 | 意味 |
|------|------|
| Blueprint | URL を受け持つ関数を機能ごとにまとめた入れ物。`app.register_blueprint` でアプリに登録する |
| デコレーター | `@` で始まり、すぐ下の関数に役目を付け足す行。`@main_bp.route("/")` は関数を `/` の受け持ちにする |
| エンドポイント | URL を受け持つ関数に付いた名前。Blueprint の中では `main.index` のように「Blueprint の名前.関数の名前」になる |
| `render_template` | `app/templates` の中のファイルを読み、`{% %}` と `{{ }}` を実行した結果の HTML を返す関数 |
| `{% extends %}` と `{% block %}` | 外枠のファイルを指定し、外枠の同じ名前の空きに中身を入れる Jinja の書き方 |
| `{{ }}` | 中の式を実行し、結果をその場所に書き込む Jinja の印 |

## 理解チェック

今日書いたコードと出た結果を思い出しながら答えてみてください。答えは各問のすぐ下にあります。

**Q1. Step 1 の後に `flask routes` を打っても `/` の行が出なかったのはなぜですか。**

A. `main.py` に `@main_bp.route("/")` を書いても、書き留めた先は `main_bp` の中のルートの一覧だけです。アプリのルートの一覧に写すのは `create_app` の `app.register_blueprint(main_bp)` で、その行は Step 3 まで無かったからです。

**Q2. `index.html` には `<html>` も上の帯も書いていません。それでもブラウザに帯が出たのはなぜですか。**

A. 1 行目の `{% extends "base.html" %}` で `base.html` を外枠にしたからです。`render_template` は `base.html` の `{% block content %}` に `index.html` の block の中身を入れ、1 枚の HTML にして返しました。帯は `base.html` に書いてあります。

**Q3. `main.py` の `Blueprint("main", __name__)` を `Blueprint("top", __name__)` に変えると、`/` を開いたときに何が起きますか。**

A. エラーの画面になります。エンドポイントが `top.index` に変わり、`base.html` の `url_for('main.index')` が URL を見つけられないからです。画面の上に `BuildError: Could not build url for endpoint 'main.index'.` で始まる文が出ます。

## 次回予告

明日の Day 7 では、ページが見つからないときや、アプリの中で間違いが起きたときに出す画面を作ります。

今日の `/favicon.ico` のように受け持ちの無い URL を開いたとき、英語の `Not Found` の代わりに、帯の付いた画面が出るようになります。

---

## 次に読むもの

- 前の日: [Day 5](./day05_設定をconfig.pyとenvファイルに分ける.md)
- 次の日: [Day 7](./day07_エラーページ403・404・500.md)
- 最初の日: [Day 1](./day01_ターミナルを開きPythonを入れて値と変数を試す.md)

<!-- textlint-disable ja-technical-writing/ja-no-mixed-period, ja-technical-writing/no-doubled-conjunction, ja-technical-writing/no-exclamation-question-mark -->

---

## 奥付

| | |
|---|---|
| タイトル | Day 6: Blueprint とテンプレートでトップページを出す |
| 著者 | 磯貝光佑 |
| 版 | 第1版（2026年10月31日） |

© 2026 磯貝光佑

本書は購入者個人の利用に限ります。本書に掲載されたコードの写経、および自分のプロジェクトへの転用・改変は自由です。本書（PDF・Markdown）および付属コードの再配布・転売・第三者との共有は、形態を問わず禁止します。

<!-- textlint-enable ja-technical-writing/ja-no-mixed-period, ja-technical-writing/no-doubled-conjunction, ja-technical-writing/no-exclamation-question-mark -->
