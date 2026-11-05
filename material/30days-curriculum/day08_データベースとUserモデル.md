# Day 8: データベースと User モデル

今のアプリはトップページとエラーの画面を返せます。ただし何も覚えていません。アプリが変数に入れていた値は `flask run` を Ctrl+C で止めた時点で全部消えます。タスク管理のアプリは登録した人やタスクを次の日にも出せなければ使えません。

今日はデータを残しておく場所としてデータベースをアプリにつなぎます。最初に入れるデータはアプリを使う人（ユーザー）です。ユーザーの表の形を Python のクラスで書きます。

## 今日のゴール

Day 8 を終えると `User` クラスから作られる表の形を対話モードで表示できるようになります。表そのものを作るのは明日です。

![対話モードで User の表を作る命令を表示した結果](./screenshots/day08/repl-user-table.png)

- [ ] `app/__init__.py` にデータベースとのやり取りを受け持つ `db` を作り、`create_app` でアプリにつなぐ
- [ ] `app/models/user.py` に `User` クラスを書き、対話モードで表の形を見る
- [ ] 対話モードでエラーを起こし、`try` と `except` で受け止める
- [ ] `flask run --debug` で起動し、`/` と `/no-such-page` が昨日と同じに出ることを確かめる
- [ ] `app/__init__.py` と `app/models/user.py` を commit にする

## なぜこれをやるのか

Python の変数に入れた値はプログラムが動いている間しか残りません。アプリを止めると消えます。次に起動したときは空から始まります。

データベース（データを表の形でファイルに書いて残しておく場所）に入れた値はアプリを止めても消えません。このアプリでは次のような表にユーザーを 1 人 1 行で並べます。

| id | name | email | is_admin |
|----|------|-------|----------|
| 1 | admin | admin@example.com | True |
| 2 | taro | taro@example.com | False |

| 用語 | 上の表で指すもの |
|------|-----------------|
| テーブル（表） | 表全体。このアプリではユーザーの表に `user` という名前を付ける |
| 行（レコード） | 横の 1 行。ユーザー 1 人分のデータ |
| 列（カラム） | 縦の 1 列。`name` や `email` のような項目 |
| 主キー | 行を 1 つに決める列。`id` の番号は行ごとに必ず違う |

このアプリでは同じ `name` を 2 人が使えない決まりにします（Step 2 の `unique=True`）。一方で表示名や部署のように同じ値の人が何人いてもよい列もあります。だから行を指すときは列の中身ではなく `id` の番号を使います。`id` はどの表でも行ごとに必ず違うからです。

データベースにはいくつも種類があります。手元では SQLite（エスキューライト。1 つのファイルに表を全部書き込むデータベース）を使います。ファイルの置き場は `instance/site.db` です。Day 5 で `.env` に書いた `DATABASE_URL=sqlite:///instance/site.db` がこのファイルを指しています。

### 新しく学ぶ概念

| 概念 | 読み方 | 役割 | 例え |
|------|--------|------|------|
| データベース | データベース | 表の形でデータを残しておく場所。テーブル・行・列・主キーで中身を指す | 学校の出席簿。生徒 1 人が 1 行。出席番号で行を探す |
| モデル | モデル | 表の形を Python のクラスで書いたもの。クラスの属性 1 つが列 1 つになる | 入学願書の用紙。記入欄（列）は全員同じ。1 枚が 1 人分（行）になる |
| 例外 | れいがい | プログラムが先へ進めなくなったときに Python が出す知らせ。`try` と `except` で受け止められる | 授業中の火災報知器。鳴ると授業は止まる。決めておいた係が対応すれば学校は動き続ける |

## 実装ステップ一覧

| ステップ | 作業内容 | 所要時間 |
|---------|---------|---------|
| Step 1 | create_app に DB をつなぐ | 22分 |
| Step 2 | User モデルを書く | 19分 |
| Step 3 | flask run で画面を開いて確かめる | 10分 |
| Step 4 | git add と git commit でこの Day の終わりを残す | 3分 |

**合計時間**: 約 54 分です。

表と見出しの DB はデータベース（英語の database）の略です。表の分は手を動かす時間です。今日はデータベースとクラスの説明を読む時間が長くなります。エラーを直す時間と合わせて 50 分ほどを足してください。全部で約 104 分です。

### Step 1: create_app に DB をつなぐ（22分）

アプリからデータベースを使うための値 `db` を作り、`create_app` の中でアプリにつなぎます。

Python からデータベースを使うには SQLAlchemy（エスキューエル・アルケミー。Python のクラスとデータベースの表を対応させる部品）を使います。Flask-SQLAlchemy は SQLAlchemy を Flask から使いやすくした部品です。どちらも Day 3 の `poetry install` で入っています。

`app/__init__.py` に足すコードは 4 つのブロックに分けて載せます。上から順に足してください。

#### import と db を書く

```python
# filepath: app/__init__.py
# ◆ import に追加
from flask import Flask, current_app
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase

from app.core.error_handler import register_error_handlers
# ◆ create_app の前に追加
# db.Model は実行時に作られるクラスで、mypy が親クラスとして扱えない。
# DeclarativeBase を継承した Base を SQLAlchemy(model_class=Base) に渡し、モデルは Base を継承する
class Base(DeclarativeBase):
    pass


# データベースとログインマネージャーの初期化
db: SQLAlchemy = SQLAlchemy(model_class=Base)
```

このブロックには印が 2 つあります。`# ◆ import に追加` は Day 5 で見た印です。`from flask import Flask, current_app` と `from app.core.error_handler import register_error_handlers` は今あるファイルの行です。足す場所の目印として載せています。この 2 行の間に `from flask_sqlalchemy` と `from sqlalchemy.orm` の 2 行を足します。2 つ目の `from` の後ろの空行は今のまま残します。

`# ◆ create_app の前に追加` は今日初めて出る印です。「この印より下の行を `def create_app` の行の上に足す」という意味です。

今のファイルの import の並びは `import os` で始まり `from app.logging_config import setup_logging` で終わります。`class Base` はこの最後の import の行より下に置きます。上のブロックは `from app.core.error_handler` の行のすぐ下に `class Base` があるように見えます。ですが `from app.core.error_handler` の行と `from app.logging_config` の行の間には入れません。

空行は 2 行にします。足す行と `def create_app` の間も、足す行と `from app.logging_config` の行の間も同じです。

足し終わると `app/__init__.py` の上の方は次の順に並びます。

```mermaid
flowchart TB
    A["import の並び（2 行増えた）"] --> B["class Base（今足した）"]
    B --> C["db = SQLAlchemy(...)（今足した）"]
    C --> D["def create_app（Day 4 から書いてきた関数）"]
```

#### Base と db が受け持つこと

`class Base(DeclarativeBase):` はクラスを作る行です。Day 5 の `class Config:` と違い、名前の後ろの `()` に別のクラスの名前があります。`class 子(親):` と書くと、子のクラスは親のクラスの属性と関数を全部受け継ぎます。これを継承（けいしょう）と呼びます。`Base` は中身が `pass`（何もしない行）だけです。それでも親の `DeclarativeBase` の働きを受け継いでいます。`Base` を親にしたクラスを書くと、SQLAlchemy はそのクラスの属性を 1 つずつ読み、表の列の一覧を組み立てます。Step 2 の `User` クラスがこの働きを使います。

上の 2 行のコメントは mypy（型の書き間違いを探す道具。作者だけが使います）向けの事情です。今は「後で書くモデルのクラスは全部 `Base` を親にする」とだけ読めば足ります。

`db` は `SQLAlchemy` クラスから作った値で、データベースとのやり取りを全部引き受けます。後の Day で表を作る・行を足す・行を探すときは、どれも `db.` から始まる書き方をします。

`db: SQLAlchemy = …` の `: SQLAlchemy` は型ヒント（変数にどの型の値が入るかを書いておく印）です。Python は型ヒントを見て動きを変えません。読む人と mypy のための注記です。

コメントの「ログインマネージャー」はログインの機能を作る Day にこの近くへ足す `login_manager`（ログインしている人を覚えておく値）のことです。今日の時点ではまだありません。

`db` を `create_app` の外に置くのには理由があります。Step 2 で書く `User` クラスは `db` を使います。`create_app` の中で作ると、アプリを作る前の `User` クラスから `db` が見えません。そこで `db` だけを先に作り、アプリとは後でつなぎます。アプリを作る関数の中で `db` のような値をつなぐこの形は、アプリケーションファクトリでよく使う書き方です。

#### DB の URL を直す関数を書く

```python
# filepath: app/__init__.py
# ◆ db の後に追加
def normalize_database_url(database_url: str, project_root: str) -> str:
    # sqlite:/// の相対パスは、起動した場所ではなくプロジェクト直下を起点にする
    if database_url in ("sqlite://", "sqlite:///:memory:"):
        return database_url
    if database_url.startswith("sqlite:///"):
        db_path = database_url[len("sqlite:///") :]
        if not os.path.isabs(db_path):
            db_path = os.path.join(project_root, db_path)
        return f"sqlite:///{db_path}"
    return _postgres_url(database_url)
```

`# ◆ db の後に追加` は「`db = …` の行の下に足す」という印です。`db` の行と `def normalize_database_url` の間も、この関数と `def create_app` の間も空行を 2 行にします。

この関数は DB の URL（どのデータベースにつなぐかを書いた文字）を受け取ってアプリが使える形に直して返します。`-> str` は「戻り値は文字」という型ヒントです。

`.env` の `sqlite:///instance/site.db` の `instance/site.db` は相対パス（今いるフォルダから数えた場所）です。相対パスのままだと `flask run` を打ったフォルダによって指すファイルが変わります。たとえば `redmine-clone` の外で起動したときは外の `instance/site.db` を探しに行きます。そこで前に `redmine-clone` のフォルダの場所（`project_root`）を付けます。どこで起動しても同じファイルを指すようにするためです。

| 渡した URL | 通る行 | 返す URL |
|-----------|--------|---------|
| `sqlite:///:memory:` | 1 つ目の `if` | そのまま。ファイルを作らず、メモリの中だけに置くデータベースになる。メモリはプログラムが動いている間だけ値を置いておく場所で、止めると中身が消える |
| `sqlite://` | 1 つ目の `if` | そのまま（`sqlite:///:memory:` と同じデータベースの短い書き方） |

| `sqlite:///instance/site.db` | 2 つ目の `if` | `sqlite:///` の後ろに `redmine-clone` までの場所を付けたもの |
| `postgresql://…` | 最後の `return` | Day 12 で書く `_postgres_url` に任せる |

`database_url[len("sqlite:///") :]` は文字の切り出しです。`len("sqlite:///")` は `10` です。`[10:]` は「位置 10 の文字から最後まで」を取り出します。位置は 0 から数えます。だから位置 10 は 11 文字目の `i` です。`sqlite:///instance/site.db` から `instance/site.db` が取り出されます。`:` の前の空白は black（コードの書き方をそろえる道具。作者が使います）が入れたものです。空白の有無で意味は変わりません。

`os.path.isabs(db_path)` は「`/` や `C:\` から始まる場所か（絶対パスか）」を `True` か `False` で返します。`os.path.join(project_root, db_path)` は 2 つの場所をつなぎます。Windows では `\`、macOS では `/` で区切ってつなぎます。

最後の `return _postgres_url(database_url)` は本番のサーバーで使う PostgreSQL（ポストグレスキューエル。サーバーで動かすデータベース）の URL のための行です。呼んでいる関数はまだどこにも書いていません。PostgreSQL の URL を扱う関数はアプリを公開する準備の Day 12 で書きます。それまでは SQLite の URL しか使いません。だからこの行まで来ることはありません。VS Code が `_postgres_url` に波線を付けることがあります。今はそのままにします。

#### create_app で URL を決める

次のコードの印も `# ◆ create_app を置き換え` ですが、Day 6・Day 7 と同じく関数は打ち直しません。`# ...` の行は今の行をそのまま残す印です。足す場所は、`app.config.from_object(config_object)` の行と `# 403・404・500 のエラーページ` の行の間です。足すのは `# データベース設定` から `f"sqlite:///{db_path}"` までの行だけです。

```python
# filepath: app/__init__.py
# ◆ create_app を置き換え
        # ...
        app.config.from_object(config_object)

    # データベース設定（config_object に SQLALCHEMY_DATABASE_URI があればそれを、
    # 無ければ環境変数 DATABASE_URL を使う。どちらも無ければ instance/site.db）
    os.makedirs(app.instance_path, exist_ok=True)
    project_root = os.path.dirname(os.path.dirname(__file__))
    database_url = app.config.get("SQLALCHEMY_DATABASE_URI") or os.environ.get(
        "DATABASE_URL"
    )
    if database_url:
        app.config["SQLALCHEMY_DATABASE_URI"] = normalize_database_url(
            database_url, project_root
        )
    else:
        db_path = os.path.join(app.instance_path, "site.db")
        app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{db_path}"

    # 403・404・500 のエラーページ
    # ...
```

`# ◆ create_app を置き換え` は Day 5 で見た印です。Day 5 では `def create_app` の行から `return app` の行までを全部書いて入れ替えました。今日のブロックには Day 7 で見た省略記号 `# ...` が入っています。`# ...` の行は今のファイルの行をそのまま残すという意味です。印の名前は「置き換え」です。それでも実際にするのは書いてある 2 か所の行の間に行を足すことだけです。関数の残りの行は消しません。後の 3 つのブロックの「置き換え」も同じ読み方です。

1 つ目の `# ...` は `def create_app` の行から `elif config_object is not None:` の行までを今のまま残します。最後の `# ...` は `# 403・404・500 のエラーページ` より下の行を今のまま残します。

足すのは `app.config.from_object(config_object)` の行と `# 403・404・500 のエラーページ` の行の間です。空行 1 行の後に `# データベース設定` から `f"sqlite:///{db_path}"` の行までを書きます。その後にもう 1 行空けます。

ここで決めるのは `SQLALCHEMY_DATABASE_URI`（Flask-SQLAlchemy がつなぎに行く URL を入れる設定の名前）です。値は次の順に探します。

```mermaid
flowchart TB
    A["create_app に渡した設定に<br>SQLALCHEMY_DATABASE_URI があるか"] -->|ある| D["normalize_database_url で直して使う"]
    A -->|無い| B[".env の DATABASE_URL があるか"]
    B -->|ある| D
    B -->|無い| C["instance/site.db を使う"]
```

`app.config.get("SQLALCHEMY_DATABASE_URI")` は設定に無ければ `None` を返します。`A or B` は「A が `None` や空なら B」という意味です。だから `create_app` に渡した値が先、`.env` の値が後になります。試験用のプログラムが `create_app` に渡した別の URL は `.env` より先に使われます。

`__file__` は今読んでいるファイル（`app/__init__.py`）の場所です。`os.path.dirname` は「1 つ上のフォルダ」を返します。2 回重ねると `app` の 1 つ上の `redmine-clone` になります。

`os.makedirs(app.instance_path, exist_ok=True)` は `redmine-clone` の中に `instance` フォルダを作ります。`exist_ok=True` は「もうあれば何もしない」という指定です。これが無いと 2 回目の起動で「もうある」というエラーになります。

#### db をアプリにつなぐ

このコードも同じ印で、足すのは `# 基本設定の初期化` と `db.init_app(app)` の 2 行だけです。ほかの行は今のまま残します。

```python
# filepath: app/__init__.py
# ◆ create_app を置き換え
    # ...
        app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{db_path}"

    # 基本設定の初期化
    db.init_app(app)

    # 403・404・500 のエラーページ
    # ...
```

`f"sqlite:///{db_path}"` の行と `# 403・404・500 のエラーページ` の行の間に 2 行を足します。足した 2 行の上と下には空行を 1 行ずつ入れます。

`db.init_app(app)` が `db` とアプリをつなぐ行です。このとき Flask-SQLAlchemy は `SQLALCHEMY_DATABASE_URI` を読みます。だから URL を決める行より下に置きます。上に置いた `db.init_app(app)` はまだ URL の入っていない設定を読みます。そのため `RuntimeError` で止まります。

#### 対話モードで URL を確かめる

`redmine-clone` の中で `poetry run python` を打って対話モードを開きます。

```text
>>> from app import create_app, normalize_database_url
>>> app = create_app()
>>> app.config["SQLALCHEMY_DATABASE_URI"]
'sqlite:////Users/taro/projects/redmine-clone/instance/site.db'
>>> normalize_database_url("sqlite:///:memory:", "どこでもよい")
'sqlite:///:memory:'
>>> normalize_database_url("postgresql://taro:pw@db.example.com:5432/redmine", "どこでもよい")
Traceback (most recent call last):
  File "<python-input-4>", line 1, in <module>
    normalize_database_url("postgresql://taro:pw@db.example.com:5432/redmine", "どこでもよい")
    ~~~~~~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/Users/taro/projects/redmine-clone/app/__init__.py", line 31, in normalize_database_url
    return _postgres_url(database_url)
           ^^^^^^^^^^^^^
NameError: name '_postgres_url' is not defined
```

3 行目の結果は `.env` の相対パスに `redmine-clone` までの場所が付いた URL です。`/Users/taro/projects` の部分はあなたのパソコンの場所になります。Windows では `'sqlite:///C:\\Users\\taro\\projects\\redmine-clone\\instance/site.db'` のような形です。対話モードは文字の中の `\` を `\\` と 2 つ重ねて見せます。

2 行目の `create_app()` を呼んだこの時点で、`redmine-clone` の中に空の `instance` フォルダができています。`create_app` の中の `os.makedirs` が作りました。中身は Step 3 で確かめます。

![対話モードで DB の URL を確かめた結果](./screenshots/day08/repl-database-url.png)

最後の命令は PostgreSQL の URL を渡しました。`_postgres_url` がまだ無いので止まりました。このように Python が先へ進めなくなったときに出す知らせを例外と呼びます。`Traceback` から下が例外の報告です。

| 報告の行 | 読み方 |
|---------|--------|
| 最後の `NameError: name '_postgres_url' is not defined` | 例外の種類（`NameError`）と中身。「`_postgres_url` という名前が定義されていない」 |
| `File "…/app/__init__.py", line 31` | 止まった場所。`app/__init__.py` の 31 行目 |
| `File "<python-input-4>", line 1` | 対話モードで打った命令。ここから 31 行目へ呼び出しが進んだ |

報告は下から読みます。最後の行を見ると何が起きたかが分かります。その上の `File` の行を見るとどこで起きたかが分かります。今日のアプリでは SQLite の URL しか渡さないので、この例外は起きません。

閉じる前に、`db.init_app(app)` の行が働いたかも確かめます。この行が抜けていても今日の画面はエラーにならず、明日データベースを使うときに初めて止まります。だから今日のうちに見ておきます。続けて次の 1 行を打ちます。

```text
>>> "sqlalchemy" in app.extensions
True
```

`app.extensions` は、`init_app` でアプリにつないだものの一覧です。中身は Day 5 で見た辞書です。Flask-SQLAlchemy はつながったときに `"sqlalchemy"` というキーを足します。`"キー" in 辞書` は「辞書にそのキーがあるか」を `True` か `False` で返す書き方です。`True` なら `db` はアプリにつながっています。確かめたら `exit()` で閉じます。

#### 確認ポイント

- `app = create_app()` がエラーにならない
- `app.config["SQLALCHEMY_DATABASE_URI"]` が `sqlite:///` で始まり `instance/site.db` で終わる文字を返す
- `"sqlalchemy" in app.extensions` が `True` を返す

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `ModuleNotFoundError: No module named 'flask_sqlalchmy'` | `from flask_sqlalchemy` の綴りが違う | `flask_sqlalchemy` に直す。`alchemy` の `e` が抜けやすい |
| `NameError: name 'Base' is not defined.` で始まる文 | `class Base` の 2 行が無いか、`db = …` の行より下にある | `class Base` を 1 つ目のブロックのとおり `db` の行より上に置く |
| `NameError: name 'db' is not defined` | `db: SQLAlchemy = SQLAlchemy(model_class=Base)` の行が無い | 1 つ目のブロックを見直して足す |
| `NameError: name 'normalize_database_url' is not defined.` で始まる文 | 2 つ目のブロックの関数が無いか、`def` の行の綴りが違う | `def normalize_database_url(` の行を上のコードと 1 文字ずつ見比べる |
| `RuntimeError: Either 'SQLALCHEMY_DATABASE_URI' or 'SQLALCHEMY_BINDS' must be set.` | `db.init_app(app)` を URL を決める行より上に書いた | `db.init_app(app)` を `f"sqlite:///{db_path}"` の行より下へ移す |
| `"sqlalchemy" in app.extensions` が `False` を返す | `db.init_app(app)` の行が無いか、書いた後に保存していない。このままだと明日 `RuntimeError: The current Flask app is not registered with this 'SQLAlchemy' instance.` で止まる | 4 つ目のブロックのとおり `db.init_app(app)` を足して保存し、`exit()` で閉じてから対話モードを開き直す |
| `NameError: name '_postgres_url' is not defined` が `create_app()` で出る | `.env` の `DATABASE_URL` を `postgresql://` で始まる値に書き換えた | `.env` の行を `DATABASE_URL=sqlite:///instance/site.db` に戻す |

### Step 2: User モデルを書く（19分）

ユーザーの表の形を `User` クラスで書きます。表に置く列を 1 つずつクラスの属性として並べます。表を作る命令はこのクラスから SQLAlchemy が組み立てます。だから表の形を変えたくなったときに直すのはこのファイル 1 つで済みます。

#### models フォルダと user.py を作る

表の形を書いたファイルは `app/models` フォルダに集めます。VS Code の左の一覧で `app` フォルダを右クリックして `New Folder...` を選びます。名前は `models` と打ちます。次に `models` フォルダを右クリックして `New File...` を選びます。名前は `user.py` と打ちます。

```text
redmine-clone/
├── app/
│   ├── __init__.py
│   ├── core/
│   │   └── error_handler.py
│   ├── models/
│   │   └── user.py        ← 今作る
│   ├── routes/
│   │   └── main.py
│   └── templates/
├── config.py
└── pyproject.toml など
```

`models` フォルダには今日は `__init__.py` を置きません。Day 2 では `__init__.py` を置いたフォルダをパッケージと呼びました。今の Python は `__init__.py` の無いフォルダも import で中のファイルを読み込める場所として扱います。だから `from app.models.user import User` は `app` の中の `models` フォルダの中の `user.py` を読み込めます。`core` フォルダも `__init__.py` が無いまま `from app.core.error_handler import …` で読み込めています。

#### ファイルの前半: import と 4 つの列

```python
# filepath: app/models/user.py
from datetime import datetime
from typing import Optional

from flask_login import UserMixin
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app import Base, db


class User(UserMixin, Base):

    __tablename__ = "user"

    # 基本フィールド
    id: Mapped[int] = mapped_column(db.Integer, primary_key=True)
    name: Mapped[str] = mapped_column(db.String(120), unique=True, nullable=False)
    email: Mapped[str] = mapped_column(db.String(120), unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(db.String(255), nullable=False)
```

`from app import Base, db` は Step 1 で `app/__init__.py` に作った `Base` と `db` を読み込む行です。`class User(UserMixin, Base):` は `Base` を親にしています。だから SQLAlchemy は `User` の属性を読んで `user` の表の列を組み立てます。

`()` の中には親を 2 つ並べられます。もう 1 つの `UserMixin` は、Flask-Login（ログインの機能を作る部品集。Day 3 の `poetry install` で入っています）のクラスです。ログイン画面を作る Day で説明します。今日の動きには関わりません。

`__tablename__ = "user"` はデータベースの中での表の名前です。前後の `__`（アンダースコア 2 つ）は SQLAlchemy が読む決まった名前の印です。

列の行は全部同じ形です。

```text
列の名前: Mapped[Python の型] = mapped_column(データベースの型, 条件, …)
```

| 書いたもの | 意味 |
|-----------|------|
| `Mapped[int]` | この属性は表の列。Python では `int` として読み書きする |
| `db.Integer` | データベースの中では整数として書く |
| `db.String(120)` | 120 文字までの文字として書く |
| `primary_key=True` | この列が主キー。番号は行を足すときにデータベースが 1・2・3 と振る |
| `unique=True` | 同じ値の行を 2 つ作れない。同じ名前やメールアドレスの登録を断るため |
| `nullable=False` | 空（`None`）を入れられない。名前の無いユーザーを作らせないため |

`password_hash` の列にはパスワードそのものを入れません。入れるのはパスワードから作った元に戻せない文字（ハッシュ）です。作り方はパスワードの Day で説明します。作った文字は 120 文字を超えます。そのためこの列だけ 255 文字まで入れられます。

SQLite は文字の長さを確かめません。本番の PostgreSQL は長さを超えた値を断ります。だから手元から上限を書いておきます。本番で初めて断られるのを防ぐためです。

`relationship` は今日は使いません。ユーザーとタスクを結びつける Day に使う名前です。VS Code は Day 4 の `current_app` のときと同じく薄い色で表示します。

#### 後半 1: 空でもよい列と、既定値のある列

```python
# filepath: app/models/user.py
# ◆ User を置き換え
    # ...
    password_hash: Mapped[str] = mapped_column(db.String(255), nullable=False)

    # プロファイル情報
    display_name: Mapped[Optional[str]] = mapped_column(db.String(120), nullable=True)
    department: Mapped[Optional[str]] = mapped_column(db.String(120), nullable=True)

    # 権限・状態
    is_admin: Mapped[bool] = mapped_column(db.Boolean, default=False)
    is_active: Mapped[bool] = mapped_column(db.Boolean, default=True)
```

`# ◆ User を置き換え` の `# ...` は `class User` の行から `email` の行までを今のまま残します。することは Step 1 の「置き換え」と同じく行を足すことだけです。`password_hash` の行の下に空行を 1 行入れます。その下に `# プロファイル情報` から `is_active` の行までを足します。

`Mapped[Optional[str]]` の `Optional[str]` は「`str` か `None`」という型ヒントです。表示名（`display_name`）と部署（`department`）は登録のときに書かなくてもよい項目です。だから `nullable=True` で空を許します。

`default=False` は既定値（何も入れずに行を足したときに入る値）です。新しく登録した人の `is_admin`（管理者か）は `False` から始まります。`is_active`（使える状態か）は `True` から始まります。

`is_admin` の行には `nullable` を書いていません。それでも空は許されません。`Mapped[bool]` のように `Optional` の付かない型ヒントは「空を許さない」とみなされるからです。この後の対話モードで確かめます。

#### 後半 2: 時刻の列と、表示の形

```python
# filepath: app/models/user.py
# ◆ User を置き換え
    # ...
    is_active: Mapped[bool] = mapped_column(db.Boolean, default=True)

    # タイムスタンプ
    created_at: Mapped[datetime] = mapped_column(
        db.DateTime, nullable=False, default=datetime.utcnow
    )
    updated_at: Mapped[datetime] = mapped_column(
        db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    def __repr__(self) -> str:
        return f"User('{self.name}', '{self.email}')"
```

このブロックも足すだけです。`is_active` の行の下に空行を 1 行入れます。その下に `# タイムスタンプ` から最後の `return` の行までを足します。`def __repr__` の上も空行を 1 行にします。

`created_at` は行を足した時刻、`updated_at` は行を最後に直した時刻です。`datetime.utcnow` は今の時刻を世界標準時（UTC。日本の時刻より 9 時間遅れている）で返す関数です。

Python 3.12 から `datetime.utcnow` には「いずれ消す予定の古い書き方」という印（DeprecationWarning）が付きました。Python 3.14 でも動きは同じです。`flask run` や対話モードで行を足しても画面に注意は出ません。この教材ではアプリのコードに合わせてこのまま使います。

`default=datetime.utcnow` の後ろに `()` が無いことが大事です。`()` を付けた `datetime.utcnow()` は `user.py` を読み込んだ瞬間に 1 回だけ呼ばれます。そのとき取った時刻が全員の既定値になってしまいます。`()` を付けずに渡すのは関数そのものです。SQLAlchemy は行を足すたびにこの関数を呼び直します。だから足した時の時刻が入ります。`onupdate=` は行を直すたびに呼ぶ関数です。

`def __repr__(self)` はクラスの中に書いた関数です。クラスの中の関数をメソッドと呼びます。`self` はメソッドを呼んだ値そのものを指します。`__repr__` は対話モードで値を表示するときに Python が呼ぶ決まった名前のメソッドです。これが無いと `<app.models.user.User object at 0x…>` のような読みにくい表示になります。

#### 対話モードで表の形を見る

`poetry run python` で対話モードを開きます。

```text
>>> from app.models.user import User
>>> User.__tablename__
'user'
>>> [column.name for column in User.__table__.columns]
['id', 'name', 'email', 'password_hash', 'display_name', 'department', 'is_admin', 'is_active', 'created_at', 'updated_at']
>>> from sqlalchemy.schema import CreateTable
>>> print(CreateTable(User.__table__))

CREATE TABLE "user" (
        id INTEGER NOT NULL,
        name VARCHAR(120) NOT NULL,
        email VARCHAR(120) NOT NULL,
        password_hash VARCHAR(255) NOT NULL,
        display_name VARCHAR(120),
        department VARCHAR(120),
        is_admin BOOLEAN NOT NULL,
        is_active BOOLEAN NOT NULL,
        created_at DATETIME NOT NULL,
        updated_at DATETIME NOT NULL,
        PRIMARY KEY (id),
        UNIQUE (name),
        UNIQUE (email)
)


```

`User.__table__.columns` は SQLAlchemy がクラスから組み立てた列の一覧です。Day 7 では内包表記を読むだけでした。今日は自分で打ちます。`[column.name for column in User.__table__.columns]` は「一覧の列を 1 つずつ `column` に入れて `column.name`（その列の名前）を集めたリスト」と読みます。結果は書いた順に 10 個の名前が並びます。

`print(CreateTable(User.__table__))` は「この表を作るときにデータベースへ送る命令」を表示します。命令は SQL（エスキューエル。データベースに送る命令の言葉）で書かれています。今日は送らずに表示するだけです。

表の名前の `"user"` だけが `"` で囲まれています。`user` は SQL の予約語（命令の言葉として使い道が決まっている語）です。PostgreSQL では「今つないでいる人」を指す言葉として使われます。だから SQLAlchemy は表の名前だと分かるように `"` で囲みます。ほかの列の名前は予約語ではないので囲みません。

| 表示された行 | クラスに書いたもの |
|-------------|-------------------|
| `VARCHAR(120)` | `db.String(120)` |
| `NOT NULL` | `nullable=False`、または `Optional` の付かない型ヒント |
| `PRIMARY KEY (id)` | `primary_key=True` |
| `UNIQUE (name)` | `unique=True` |

`is_admin BOOLEAN NOT NULL` の行に `NOT NULL` が付いています。`nullable` を書かなかった列にも `Mapped[bool]` の型ヒントから付いたことが分かります。`display_name` の行には付いていません。

```mermaid
erDiagram
    user {
        INTEGER id PK
        VARCHAR name UK "120 文字まで・必須"
        VARCHAR email UK "120 文字まで・必須"
        VARCHAR password_hash "255 文字まで・必須"
        VARCHAR display_name "空でもよい"
        VARCHAR department "空でもよい"
        BOOLEAN is_admin "既定は False"
        BOOLEAN is_active "既定は True"
        DATETIME created_at "足した時刻"
        DATETIME updated_at "直した時刻"
    }
```

図の `PK` は主キー（primary key）、`UK` は同じ値の行を 2 つ作れない列（unique key）の略です。表の `primary_key=True` と `unique=True` にあたります。

続けて同じ対話モードでユーザーを 1 人作ります。

```text
>>> taro = User(name="taro", email="taro@example.com")
>>> taro
User('taro', 'taro@example.com')
>>> print(taro.id, taro.is_admin)
None None
```

`User(name=…, email=…)` は `User` クラスから値を 1 つ作ります。この値をインスタンス（クラスを型紙にして作った 1 つの値）と呼びます。`taro` を打つと `__repr__` が返した形で表示されました。Step 1 の `instance` フォルダ（`app.instance_path`）とは名前が似ていますが、関係はありません。あちらは Flask がデータベースのファイルなどを置くフォルダの名前です。

`taro.id` も `taro.is_admin` も `None` です。主キーの番号と既定値はデータベースに行を足すときに入るからです。今の `taro` は Python の変数の中にいるだけです。表にはまだいません。行を足すのは明日です。確かめたら `exit()` で閉じます。

#### 例外を try と except で受け止める

Step 1 では例外が起きると命令がそこで止まりました。止めずに先へ進めたいときは `try` と `except` を使います。もう一度 `poetry run python` で対話モードを開きます。列に無い名前を渡してみます。

```text
>>> from app.models.user import User
>>> User(nickname="taro")
Traceback (most recent call last):
  File "<python-input-1>", line 1, in <module>
    User(nickname="taro")
    ~~~~^^^^^^^^^^^^^^^^^
  File "<string>", line 4, in __init__
  File "/Users/taro/projects/redmine-clone/.venv/lib/python3.14/site-packages/sqlalchemy/orm/state.py", line 596, in _initialize_instance
    with util.safe_reraise():
         ~~~~~~~~~~~~~~~~~^^
  File "/Users/taro/projects/redmine-clone/.venv/lib/python3.14/site-packages/sqlalchemy/util/langhelpers.py", line 122, in __exit__
    raise exc_value.with_traceback(exc_tb)
  File "/Users/taro/projects/redmine-clone/.venv/lib/python3.14/site-packages/sqlalchemy/orm/state.py", line 594, in _initialize_instance
    manager.original_init(*mixed[1:], **kwargs)
    ~~~~~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^
  File "/Users/taro/projects/redmine-clone/.venv/lib/python3.14/site-packages/sqlalchemy/orm/decl_base.py", line 2193, in _declarative_constructor
    raise TypeError(
        "%r is an invalid keyword argument for %s" % (k, cls_.__name__)
    )
TypeError: 'nickname' is an invalid keyword argument for User
```

報告が長くても読む場所は最後の行です。最後の行の `TypeError` は値の種類や渡し方が合わないときの例外です。続く文は「`nickname` は `User` に渡せる名前ではない」という意味です。`User` に `nickname` の列が無いからです。途中の `.venv` の中の行は SQLAlchemy の中で例外が伝わった道筋です。読み飛ばして構いません。Windows ではこの行の場所が `C:\Users\…\redmine-clone\.venv\Lib\site-packages\sqlalchemy\…` の形になります。

同じ命令を `try` の中に入れます。

```text
>>> try:
...     User(nickname="taro")
... except TypeError as error:
...     print("User を作れませんでした:", error)
...
User を作れませんでした: 'nickname' is an invalid keyword argument for User
>>> print("ここまで進みました")
ここまで進みました
```

打ち方は Day 2 の `if`・`else` と同じです。`try:` で Enter を押すと次の行に空白 4 つが入ります。`User(nickname="taro")` を打って Enter を押します。次の行の先頭にも空白 4 つが入ります。Backspace を 1 回押して空白を消してから `except TypeError as error:` を打ちます。`print` の行の後は何も打たずに Enter を押します。

```mermaid
flowchart TB
    A["try: の中を実行する"] -->|例外が起きない| C["except を飛ばして次の命令へ"]
    A -->|TypeError が起きる| B["except TypeError の中を実行する<br>error に例外が入る"]
    B --> C
```

Python は `try:` の中で例外が起きた時点で残りを飛ばして `except` の行へ移ります。`except TypeError as error:` は「`TypeError` が起きたらその例外を `error` に入れて中を実行する」という意味です。今度は `Traceback` が出ません。次の `print` まで進みました。`except` に書いていない種類の例外は受け止めません。Step 1 と同じに止まります。

例外は自分で起こすこともできます。`raise` の後ろに例外の種類と文を書きます。

```text
>>> raise ValueError("DATABASE_URL の形が違います")
Traceback (most recent call last):
  File "<python-input-4>", line 1, in <module>
    raise ValueError("DATABASE_URL の形が違います")
ValueError: DATABASE_URL の形が違います
```

`ValueError` は「値の中身がおかしい」ときの例外です。関数が受け取った値では先へ進めないと分かったときは `raise` で止めて理由を伝えます。確かめたら `exit()` で閉じます。

![対話モードで例外を try と except で受け止めた結果](./screenshots/day08/repl-exception.png)

後の Day でデータベースに行を足す画面を作るときは、`try` と `except` を `db.session.rollback()` と組で使います。行を足す途中で例外が起きたら、書きかけの変更を取り消して元に戻すためです。この組は今日の書き方の続きで読めます。`db.session` は、データベースへ送る前の変更をためておく所の名前です。Day 5 の `.env` のメモにあったセッション（ブラウザとのやり取りをまたいで覚えておく情報）とは別のものです。

#### 確認ポイント

- `[column.name for column in User.__table__.columns]` が `'id'` から `'updated_at'` までの 10 個を返す
- `print(CreateTable(User.__table__))` の最後の 3 行が `PRIMARY KEY (id),`・`UNIQUE (name),`・`UNIQUE (email)` になる
- `try` と `except` で受け止めた後に `print("ここまで進みました")` が表示される

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `ModuleNotFoundError: No module named 'app.models'` | フォルダの名前が `models` ではない（`model` など）か、`app` の外に作った | VS Code の一覧でフォルダを右クリックし、`Rename...` で `models` に直す |
| `ModuleNotFoundError: No module named 'flask_logn'` のように名前が出る | `from flask_login import UserMixin` の `flask_login` の綴りが違う | 出た名前を `flask_login` と 1 文字ずつ見比べて直す。`flask` と `login` の間の記号は `_`（アンダースコア） |
| `ImportError: cannot import name 'base' from 'app'` で始まる文 | `from app import Base, db` の `Base` を小文字で打った | 大文字の `B` で `Base` と打ち直す |
| `sqlalchemy.exc.InvalidRequestError: Class <class 'app.models.user.User'> does not have a __table__ or __tablename__ specified` で始まる文 | `__tablename__` の綴りが違うか、前後の `_` が 2 つずつではない | `__tablename__` を上のコードと 1 文字ずつ見比べる |
| `sqlalchemy.exc.ArgumentError: Mapper Mapper[User(user)] could not assemble any primary key columns` で始まる文 | `id` の行の `primary_key=True` が抜けている | `id` の行の最後を `primary_key=True)` にする |
| `sqlalchemy.orm.exc.MappedAnnotationError: Could not resolve all types within mapped annotation` で始まる文 | `from typing import Optional` の行が無い | ファイルの 2 行目に `from typing import Optional` を足す |
| `AttributeError: string` | `db.String` の `S` を小文字で打った | `db.String` と大文字で打ち直す。`db.Integer`・`db.Boolean`・`db.DateTime` も先頭は大文字 |
| `TypeError: '…' is an invalid keyword argument for User` | `User(…)` に列に無い名前を渡した。`name` を `nmae` と打った場合もこうなる | `'…'` に出た名前を列の名前と見比べる |

### Step 3: flask run で画面を開いて確かめる（10分）

データベースの設定を足した後も今までの画面が今までどおり出ることを確かめます。

```text
poetry run flask run --debug
```

起動の表示は昨日と同じです。最後に `* Debugger PIN:` の行が出たら起動しています。

#### ブラウザで開く

Chrome か Edge で 2 つの URL を順に開きます。

| 開く URL | 出る見出し |
|----------|-----------|
| `http://127.0.0.1:5000/` | `Redmine Clone` |
| `http://127.0.0.1:5000/no-such-page` | `404 ページが見つかりません` |

どちらも昨日と同じ画面です。ターミナルには次の行が増えます。

```text
127.0.0.1 - - [31/Oct/2026 06:12:31] "GET / HTTP/1.1" 200 -
127.0.0.1 - - [31/Oct/2026 06:12:31] "GET /no-such-page HTTP/1.1" 404 -
```

![flask run で / と /no-such-page を開いたログ](./screenshots/day08/flask-run.png)

時刻と `Debugger PIN` の数字はあなたの画面と違います。Chrome や Edge では `"GET /favicon.ico HTTP/1.1" 404 -` の行も増えることがあります。Day 7 で見たタブの小さな絵をブラウザが自分で頼んだ記録です。このアプリはその URL を受け持っていないので `404` のままです。

画面が変わらないのは今日足した行がどれも「アプリを作るときの準備」だからです。トップページもエラーの画面もデータベースを読みません。

```mermaid
sequenceDiagram
    participant T as ターミナル
    participant C as create_app
    participant D as db
    T->>C: flask run で create_app を呼ぶ
    C->>C: 設定を読み、DB の URL を決める
    C->>D: db.init_app(app) で URL を渡す
    Note over D: ここではまだ<br>データベースのファイルを開かない
    C->>C: エラーの画面と main_bp を登録する
```

#### instance フォルダを見る

VS Code の左の一覧を見ると `redmine-clone` の中に `instance` フォルダがあります。Step 1 の対話モードで `create_app()` を呼んだときに、`os.makedirs` が作りました。`flask run` も起動のたびに `create_app()` を呼びますが、フォルダがもうあるので何もしません。中はまだ空です。

```text
redmine-clone/
├── app/
├── instance/        ← Step 1 で create_app() を呼んだときにできた（中は空）
├── config.py
└── pyproject.toml など
```

`site.db` のファイルはまだありません。Flask-SQLAlchemy は表を読んだり書いたりする最初の時に初めてファイルを開きます。今日の画面はデータベースを使いません。だからファイルは作られません。表を作るのは明日のコマンドです。

`instance` フォルダは Git の記録に入りません。理由は 2 つあります。

1 つ目は今の `instance` が空のフォルダだからです。Git が記録するのはファイルだけです。中身の無いフォルダは `git status` の一覧にも出ません。

2 つ目は `.gitignore` の 31 行目から 37 行目に次の行があるからです。Day 4 で見た 22 行目から 29 行目の少し下です。VS Code で `.gitignore` を開いて見ます。読むだけで打ちません。

```text
# Flask
instance/
.webassets-cache

# Databases
*.db
*.sqlite3
```

`instance/` はフォルダごと、`*.db` は名前が `.db` で終わるファイルを全部記録から外します。データベースのファイルには登録した人のメールアドレスやパスワードのハッシュが入ります。記録に入れてインターネット上の置き場に送れば他の人にも見えてしまいます。明日 `instance` の中に `site.db` ができてからはこの 2 行が記録から外します。

確かめたら Ctrl+C でアプリを止めます。

#### 確認ポイント

- `http://127.0.0.1:5000/` で見出し `Redmine Clone` のトップページが出る
- `http://127.0.0.1:5000/no-such-page` で見出し `404 ページが見つかりません` の画面が出る
- `redmine-clone` の中に空の `instance` フォルダがある

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| ターミナルに `Traceback` が出て起動しない | Step 1 のコードに打ち間違いがある | 最後の行の文を Step 1 のよくあるエラーの表で探す |
| `instance` フォルダが見当たらない | VS Code の一覧が新しいフォルダをまだ表示していない | 一覧の上の `redmine-clone` の右にある丸い矢印（Refresh Explorer）を押す |
| `Address already in use` | 別のターミナルで `flask run` が動いたままになっている | そのターミナルで Ctrl+C を押して止める |

### Step 4: git add と git commit でこの Day の終わりを残す（3分）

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

Untracked files:
  (use "git add <file>..." to include in what will be committed)
	app/models/

no changes added to commit (use "git add" and/or "git commit -a")
```

`app/__init__.py` は書き足したので `modified:` に並びます。`app/models/` は今日作ったフォルダです。Step 1 でできた `instance` フォルダは `.gitignore` で外しているので並びません。

```mermaid
flowchart LR
    A["app/models/user.py<br>app/__init__.py"] -->|git add .| B["次の記録に入れるもの"]
    B -->|git commit| C["今日の記録"]
    D["instance/（空）"] -.->|空のフォルダは並ばない| B
```

```text
git add .
git commit -m "データベースの設定と User モデルを足す"
git log --oneline -1
```

```text
[main 6c2e5bf] データベースの設定と User モデルを足す
 2 files changed, 79 insertions(+)
 create mode 100644 app/models/user.py
6c2e5bf データベースの設定と User モデルを足す
```

`2 files changed` は `app/models/user.py` と `app/__init__.py` の 2 つを記録したという意味です。先頭の 7 文字はあなたの画面では違う文字になります。

![git status から git log までの結果](./screenshots/day08/git-commit.png)

#### 確認ポイント

- `git log --oneline -1` に `データベースの設定と User モデルを足す` が出る
- `git status` を打ち直すと `nothing to commit, working tree clean` が出る

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `git log --oneline -1` に昨日のメッセージが出る | `git commit` の前に `git add .` を打たなかった | `git add .` を打ってから `git commit` を打ち直す |

## 今日手に入れたもの

アプリにデータベースとのやり取りを受け持つ `db` がつながりました。つなぐ先は `.env` の `DATABASE_URL` で決まり、どのフォルダで起動しても `redmine-clone/instance/site.db` を指します。

ユーザーの表の形は `User` クラスに 10 個の列として書いてあります。表を作る命令はこのクラスから組み立てられることも対話モードで見ました。

## 今日学んだ用語

| 用語 | 意味 |
|------|------|
| データベース | 表の形でデータを残しておく場所。このアプリの手元では SQLite のファイル `instance/site.db` |
| テーブル・行・列 | データベースの表、表の横 1 行（1 件分）、縦 1 列（1 項目） |
| 主キー | 行を 1 つに決める列。`User` では `id` |
| モデル | 表の形を書いたクラス。`Base` を親にする。属性 1 つが列 1 つになる |
| 継承 | `class 子(親):` と書いて親のクラスの属性と関数を子が受け継ぐこと |
| 型ヒント | `Mapped[int]` や `-> str` のように値の型を書いておく印 |
| インスタンス・メソッド | クラスから作った値と、クラスの中に書いた関数 |
| 例外 | 先へ進めなくなったときに Python が出す知らせ。受け止めるのは `try` と `except`。自分で起こすのは `raise` |

## 理解チェック

今日書いたコードと出た結果を思い出しながら答えてみてください。答えは各問のすぐ下にあります。

**Q1. `.env` の `DATABASE_URL` の行を消してから `create_app()` を呼びました。`SQLALCHEMY_DATABASE_URI` はどうなりますか。**

A. `create_app` の `else` に入ります。URL は `instance` フォルダの中の `site.db` を指します。`create_app` に渡した設定と `.env` のどちらにも URL が無いときの行き先です。

**Q2. `created_at` の行を `default=datetime.utcnow()` と `()` を付けて書きました。何が困りますか。**

A. エラーは出ません。`user.py` を読み込んだ時刻が 1 回だけ取られます。その後に登録した人は全員同じ時刻になります。`()` を付けずに渡した関数なら行を足すたびにその時の時刻が入ります。

**Q3. `try` の中で `NameError` が起きました。`except` には `TypeError` しか書いていません。どうなりますか。**

A. 受け止められずに `Traceback` が出て止まります。`except` は書いた種類の例外だけを受け止めます。

## 次回予告

明日は今日書いた `User` クラスから本物の表を作ります。表を作るときは、マイグレーション（データベースの表の変更を 1 回分ずつ書いたファイル）を使います。

表ができたら対話モードからユーザーを 1 人入れて取り出します。入れたユーザーは `instance/site.db` のファイルに残ります。

---

## 次に読むもの

- 前の日: [Day 7](./day07_エラーページ403・404・500.md)
- 次の日: [Day 9](./day09_マイグレーションで表を作りユーザーを入れて取り出す.md)
- 最初の日: [Day 1](./day01_ターミナルを開きPythonを入れて値と変数を試す.md)

<!-- textlint-disable ja-technical-writing/ja-no-mixed-period, ja-technical-writing/no-doubled-conjunction, ja-technical-writing/no-exclamation-question-mark -->

---

## 奥付

| | |
|---|---|
| タイトル | Day 8: データベースと User モデル |
| 著者 | 磯貝光佑 |
| 版 | 第1版（2026年10月31日） |

© 2026 磯貝光佑

本書は購入者個人の利用に限ります。本書に掲載されたコードの写経、および自分のプロジェクトへの転用・改変は自由です。本書（PDF・Markdown）および付属コードの再配布・転売・第三者との共有は、形態を問わず禁止します。

<!-- textlint-enable ja-technical-writing/ja-no-mixed-period, ja-technical-writing/no-doubled-conjunction, ja-technical-writing/no-exclamation-question-mark -->
