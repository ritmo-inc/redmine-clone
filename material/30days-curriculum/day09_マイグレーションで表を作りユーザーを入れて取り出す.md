# Day 9: flask db upgrade で表を作り、ユーザーを入れて取り出す

昨日はユーザーの表に並べる列（名前・メールアドレスなど）を `User` クラスに書きました。ただし `instance/site.db` の中にはまだ表が 1 つもありません。クラスは表の設計図です。表そのものを作る命令はまだ誰も出していません。

今日は設計図から本物の表を作ります。表ができたらユーザーを 2 人入れます。入れた 2 人を使って取り出す・書き換える・消すの 3 つも試します。

## 今日のゴール

Day 9 を終えると `instance/site.db` に `user` の表ができます。`flask shell` からユーザーを入れる・探す・書き換える・消すの 4 つができるようになります。

![flask shell でユーザーを入れて取り出した結果](./screenshots/day09/flask-shell.png)

- [ ] `create_app` に Flask-Migrate（表の変更を記録してデータベースに当てる部品）を足して `flask db` の命令を使えるようにする
- [ ] `app/models/__init__.py` を作ってアプリに `user` の表を知らせる
- [ ] `flask db init`・`flask db migrate`・`flask db upgrade` で `user` の表を作る
- [ ] `flask shell` でユーザーを入れる・取り出す・書き換える・消す
- [ ] `flask run --debug` でトップページが今までどおり出ることを確かめる
- [ ] 今日の変更を commit にする

## なぜこれをやるのか

表は 1 回作って終わりではありません。このアプリは後の Day でプロジェクト・タスク・コメントの表を足します。`user` の表にも列を足していきます。同じ変更を同じ順番で当てる先は 2 つあります。手元の `instance/site.db` と最後に載せる本番のサーバーのデータベースです。

そこで「表をどう変えたか」を 1 回ごとにファイルへ書き残します。このファイルをマイグレーション（データベースの表の変更を 1 回分ずつ書いた記録）と呼びます。空のデータベースに記録を最初から順に当てると同じ表ができます。手元でも本番のサーバーでも同じです。

```mermaid
flowchart LR
    A["User クラス<br>（昨日書いた設計図）"] -->|flask db migrate| B["migrations/versions/<br>の記録ファイル"]
    B -->|flask db upgrade| C["instance/site.db<br>の user の表"]
    B -->|後の Day で同じ記録を当てる| D["本番のデータベース<br>の user の表"]
```

表ができたら行を入れたり探したりする書き方も覚えます。後の Day のログイン・タスクの一覧・タスクの編集は全部今日の書き方の組み合わせでできています。

### 新しく学ぶ概念

| 概念 | 読み方 | 役割 | 例え |
|------|--------|------|------|
| マイグレーションと Flask-Migrate | マイグレーション・フラスク・マイグレート | モデルのクラスと今の表の差を記録ファイルにする。その記録を順にデータベースへ当てる | 教室の席替えの記録。1 回ごとに紙に書いて順に綴じておけば新しい教室でも同じ並びを作れる |
| セッション（`db.session`）と add・commit・delete・rollback | セッション・アド・コミット・デリート・ロールバック | データベースへの変更を一度ためておく。`commit` でまとめて書き込む。失敗したら `rollback` でためた変更を捨てる | スーパーの買い物かご。かごに入れても（add）レジを通す（commit）までは自分の物にならない。やめるなら棚に戻す（rollback） |
| `db.select` で取り出す | ディービー・セレクト | 「どの表から・どの条件で・どの順に」を組み立てる。`db.session.execute` で実行して行を受け取る | 図書館の検索。条件を書いた紙を渡すと合う本を並べて持ってきてもらえる |

## 実装ステップ一覧

| ステップ | 作業内容 | 所要時間 |
|---------|---------|---------|
| Step 1 | Migrate を create_app に足す | 10分 |
| Step 2 | models パッケージを作る | 9分 |
| Step 3 | flask db init・migrate・upgrade を実行する | 25分 |
| Step 4 | flask shell でユーザーを add・commit し、db.select で取り出す | 15分 |
| Step 5 | flask run で画面を開いて確かめる | 10分 |
| Step 6 | git add と git commit でこの Day の終わりを残す | 3分 |

**合計時間**: 約 72 分です。

上の一覧の時間は手を動かす時間です。今日は新しい命令が多いので出力を読む時間が長くなります。エラーを直す時間と合わせて 45 分ほどを足してください。全部で約 117 分です。

### Step 1: Migrate を create_app に足す（10分）

Flask-Migrate をアプリにつなぎます。ターミナルで `flask db` の命令を使えるようにするためです。Flask-Migrate は Day 3 の `poetry install` で Flask と一緒に入っています。入っているだけでは `flask` の命令は増えません。アプリに「この部品を使う」と知らせる行が要ります。

#### 足す前に flask の命令の一覧を見る

`redmine-clone` の中で次の命令を打って今使える命令を見ておきます。

```text
poetry run flask --help
```

出力の最後の `Commands:` の下は次の 3 行です。

```text
Commands:
  routes  Show the routes for the app.
  run     Run a development server.
  shell   Run a shell in the app context.
```

`db` の行はまだありません。この Step を終えると 1 行増えます。

#### create_app のあるファイルに 3 か所足す

`app/__init__.py` を開いて次のとおりに書き換えます。1 行目の `# filepath:` の行は打ちません。

```python
# filepath: app/__init__.py
# ◆ ファイルを書き換え（... の行は残す）
# ...
from flask import Flask, current_app
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy
# ...
db: SQLAlchemy = SQLAlchemy(model_class=Base)
# render_as_batch: SQLite は ALTER TABLE でできることが少ないので、列の変更を「作り直してコピー」の形で生成させる
migrate: Migrate = Migrate(render_as_batch=True)


def normalize_database_url(database_url: str, project_root: str) -> str:
# ...
    db.init_app(app)
    migrate.init_app(app, db)

    # 403・404・500 のエラーページ
    register_error_handlers(app)

    # モデルのインポート（マイグレーション実行のため）
    from app import models

    # ロギング設定
# ...
```

2 行目の `# ◆ ファイルを書き換え（... の行は残す）` と `# ...`（ここにある行は今のまま残す印）は Day 7 と同じ書き方です。どちらも打ちません。省略記号の前後の行は今のファイルにある行です。足す場所の目印になります。足すのは次の 3 か所です。

1. `from flask import Flask, current_app` の下に `from flask_migrate import Migrate` を足す
2. `db: SQLAlchemy = …` の行の下に `# render_as_batch:` のコメントと `migrate: Migrate = …` の 2 行を足す。`def normalize_database_url` との間の空行は 2 行のまま残す
3. `create_app` の中の `db.init_app(app)` の下に `migrate.init_app(app, db)` を足す。`register_error_handlers(app)` の下に空行を 1 行入れてから `# モデルのインポート…` と `from app import models` の 2 行を足す

書いたら Ctrl+S（macOS は Command+S）で保存します。

#### 部品を外で作って create_app の中でつなぐ

`migrate = Migrate(...)` は `db = SQLAlchemy(...)` と同じく `create_app` の外に置きました。部品はファイルを読み込んだときに 1 回だけ作ります。つなぐ先のアプリは `create_app` の中の `init_app`（部品をアプリにつなぐメソッド）で決めます。

```mermaid
flowchart LR
    A["ファイルを読み込む<br>db と migrate を 1 つずつ作る"] --> B["create_app が呼ばれる<br>app を作る"]
    B --> C["db.init_app(app)<br>app と DB をつなぐ"]
    C --> D["migrate.init_app(app, db)<br>app に flask db の命令を足す"]
```

`migrate.init_app(app, db)` には `app` と `db` の 2 つを渡します。Flask-Migrate は `db` からモデルのクラスの一覧とデータベースの URL を読んで表の差を調べるからです。だから `db.init_app(app)` の後ろに置きます。

`Migrate(render_as_batch=True)` の `render_as_batch=True` は後の Day で列を変えるときのための設定です。SQLite（このアプリが手元で使うデータベース）にはできた表の列を後から変える命令が少ししかありません。この設定があると Flask-Migrate は「新しい形の表を作る → 中身を写す → 古い表を消す」という手順で記録を書きます。今日は表を新しく作るだけです。この設定はまだ記録の中身を変えません。

#### from app import models を create_app の中に書く理由

`from app import models` は次の Step で作る `app/models` パッケージを読み込む行です。読み込むと中の `User` クラスがアプリに知られます。

この行はファイルの先頭の `import` の並びに置いてはいけません。今は先頭に置いてもエラーは出ません。`app/models` に `__init__.py` が無いので `user.py` が実行されないからです。エラーが出るのは Step 2 で `app/models/__init__.py` を作った後です。

`app/models/user.py` の中には `from app import Base, db` の行があります。先頭に置くと `app/__init__.py` が `db` を作り終える前に `user.py` が `db` を取りに来ます。`create_app` の中なら呼ばれた時点で `db` はもうできています。先頭に置いたときのエラーは Step 2 の「よくあるエラー」の最後の行で説明します。

#### 確認方法

もう一度命令の一覧を見ます。

```text
poetry run flask --help
```

```text
Commands:
  db      Perform database migrations.
  routes  Show the routes for the app.
  run     Run a development server.
  shell   Run a shell in the app context.
```

`db` の行が増えました。`migrate.init_app(app, db)` が `flask` の命令に `db` を足したからです。

#### 確認ポイント

- `poetry run flask --help` の `Commands:` に `db      Perform database migrations.` の行が出る

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `NameError: name 'Migrate' is not defined` | `from flask_migrate import Migrate` の行が無い | `from flask import …` の下に足す |
| `Error: While importing 'app', an ImportError was raised:` の下に `ModuleNotFoundError: No module named 'flask_migrations'` | `flask_migrate` の綴りが違う（`flask_migrations` など） | `from flask_migrate import Migrate` に直す |
| エラーは出ないが `Commands:` に `db` の行が無い | `migrate.init_app(app, db)` の行が無い | `db.init_app(app)` の下に足す |

### Step 2: models パッケージを作る（9分）

`app/models` フォルダに `__init__.py` を作って `User` を読み込む 1 行を書きます。Step 1 の `from app import models` はこのファイルを読みます。

#### パッケージの入口のファイルが無いと表が見つからない

今の `app/models` フォルダには `user.py` しかありません。`__init__.py` が無いフォルダも `import` できることは Day 6 で見ました。ただし読み込んでもフォルダの中のファイルは 1 つも実行されません。`user.py` が実行されないので `User` クラスはアプリに知られないままです。

このままだと次の Step の `flask db migrate` が `user` の表を見つけられません。Step 3 で `flask db init` を打ち、`__init__.py` が無いまま `flask db migrate` を打つと、最後の行に次の「変更は見つからなかった」が出ます。今はまだ `flask db init` を打っていないので、ここでは試しません。

```text
INFO  [alembic.env] No changes in schema detected.
```

「変更は見つからなかった」という意味です。今は試さなくて構いません。`flask db init` をまだ打っていないので別のエラーになります。

表の差を調べる Flask-Migrate は Python が読み込んだモデルのクラスしか見ません。`__init__.py` はパッケージを読み込んだときに必ず実行されます。だからここに `User` を読み込む行を置きます。

#### ファイルを作って書く

VS Code の左の一覧で `app` の中の `models` フォルダを右クリックして `New File...` を選びます。名前に `__init__.py` と打ちます。

```text
redmine-clone/
├── app/
│   ├── __init__.py
│   ├── models/
│   │   ├── __init__.py   ← 今作る
│   │   └── user.py
│   └── routes/
├── config.py
└── pyproject.toml など
```

作ったファイルに次の内容を書きます。1 行目の `# filepath:` の行は打ちません。

```python
# filepath: app/models/__init__.py
# create_app が from app import models でこのパッケージを読むと、ここに並べたモデルの表が
# db.metadata に載り、flask db migrate が見つけられる。モデルを足した Day に1行ずつ足す
from app.models.user import User
```

書いたら保存します。

上の 2 行はコメントです。`db.metadata`（`db` が持っている表の一覧）はモデルのクラスが読み込まれるたびに 1 つずつ増えます。後の Day でタスクのモデルを作ったら `from app.models.task import Task` のような行をこのファイルに 1 行足します。

#### 確認方法

`redmine-clone` の中で `poetry run python` を打って対話モードを開きます。次の 3 行を打って `db` が知っている表の名前を並べます。

```text
>>> from app import create_app, db
>>> app = create_app()
>>> sorted(db.metadata.tables)
['user']
```

`sorted(…)` は中身を名前の順に並べたリストを返します。`['user']` が出れば、アプリは `user` の表を知っています。`__init__.py` が無いと、同じ行は `[]`（空のリスト）を返します。`user.py` が読み込まれず、`User` の表が `db.metadata` に載らないからです。確かめたら `exit()` で閉じます。

#### 確認ポイント

- `sorted(db.metadata.tables)` が `['user']` を返す

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `sorted(db.metadata.tables)` が `[]` を返す | ファイルの名前が `__init__.py` ではない（`init.py`・`_init_.py` など）か `models` の外に作った | `Rename...` で `__init__.py`（`_` は前後に 2 つずつ）に直す |
| `ModuleNotFoundError: No module named 'app.models.User'` | `from app.models.user` の `user` を大文字で書いた | ファイルの名前と同じ小文字の `user` に直す |
| `ImportError: cannot import name 'user' from 'app.models.user'` | `import User` の `User` を小文字で書いた | クラスの名前と同じ `User` に直す |
| `ImportError: cannot import name 'Base' from partially initialized module 'app' (most likely due to a circular import)` | Step 1 の `from app import models` を `app/__init__.py` の先頭の `import` の並びに書いた | 先頭の行を消す。`create_app` の中の `register_error_handlers(app)` の下に書く |

### Step 3: flask db init・migrate・upgrade を実行する（25分）

3 つの命令を順に打って `user` の表を作ります。どの命令もコードは書きません。命令が `migrations` フォルダとファイルを作ります。

| 命令 | すること | 打つ回数 |
|------|---------|---------|
| `flask db init` | 記録をしまう `migrations` フォルダを作る | このアプリで 1 回だけ |
| `flask db migrate` | モデルのクラスと今の表を比べて差を記録ファイルに書く | 表の形を変えた Day ごと |
| `flask db upgrade` | まだ当てていない記録をデータベースに順に当てる | 記録が増えたら毎回 |

#### flask db init で置き場を作る

```text
poetry run flask db init
```

```text
Creating directory /Users/taro/projects/redmine-clone/migrations ...  done
Creating directory /Users/taro/projects/redmine-clone/migrations/versions ...  done
Generating /Users/taro/projects/redmine-clone/migrations/script.py.mako ...  done
Generating /Users/taro/projects/redmine-clone/migrations/README ...  done
Generating /Users/taro/projects/redmine-clone/migrations/env.py ...  done
Generating /Users/taro/projects/redmine-clone/migrations/alembic.ini ...  done
Please edit configuration/connection/logging settings in /Users/taro/projects/redmine-clone/migrations/alembic.ini before proceeding.
```

`/Users/taro/projects/` の部分はあなたの画面ではあなたのフォルダの場所になります。Windows では `C:\Users\…` で始まります。

`Creating directory` はフォルダを、`Generating` はファイルを作ったという意味です。最後の `Please edit …` は「必要なら設定を書き換えてから進んで」という案内です。データベースの場所は `create_app` が Flask-Migrate に渡しています。だから今回は何も書き換えません。

#### flask db migrate で差を記録する

```text
poetry run flask db migrate -m "create user table"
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
INFO  [alembic.autogenerate.compare.tables] Detected added table 'user'
Generating /Users/taro/projects/redmine-clone/migrations/versions/0e4a9030c590_create_user_table.py ...  done
```

`-m "create user table"` は記録に付ける短い説明です。ファイルの名前の後ろ半分になります。

行の先頭の `alembic` は Flask-Migrate が中で使っている部品の名前です。Alembic（アレンビック）はモデルと表の比べ方と記録の書き方を受け持ちます。Flask-Migrate はそれを `flask db` の命令から呼べるようにしています。`INFO` の行は作業の知らせです。大事なのは最後の 2 行です。`Detected added table 'user'` は「`user` の表がデータベースに無いので足す記録を書く」という意味です。

ファイルの名前の頭の `0e4a9030c590` は記録の番号です。番号は命令を打つごとに変わるランダムな 12 文字です。あなたの画面では違う文字になります。

#### 記録ファイルを読む

`migrations/versions` の中にできたファイルを VS Code で開きます。このファイルは読むだけです。打ちません。真ん中の `upgrade` の部分は次のとおりです。

```text
def upgrade():
    # ### commands auto generated by Alembic - please adjust! ###
    op.create_table('user',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('name', sa.String(length=120), nullable=False),
    sa.Column('email', sa.String(length=120), nullable=False),
    sa.Column('password_hash', sa.String(length=255), nullable=False),
    sa.Column('display_name', sa.String(length=120), nullable=True),
    sa.Column('department', sa.String(length=120), nullable=True),
    sa.Column('is_admin', sa.Boolean(), nullable=False),
    sa.Column('is_active', sa.Boolean(), nullable=False),
    sa.Column('created_at', sa.DateTime(), nullable=False),
    sa.Column('updated_at', sa.DateTime(), nullable=False),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('email'),
    sa.UniqueConstraint('name')
    )
    # ### end Alembic commands ###
```

`op.create_table('user', …)` は「`user` の表を作る」命令です。中の `sa.Column` の行は昨日 `User` クラスに書いた列と 1 対 1 で並んでいます。`nullable=False` は空にできない列、`UniqueConstraint('email')` は同じ値を 2 行に入れられない列です。

この 2 つは `User` クラスの書き方から写されました。多くの列はクラスに書いた `nullable=False` と `unique=True` がそのまま写っています。`is_admin` と `is_active` の行はクラスに `nullable` を書いていません。この 2 行の `nullable=False` は `Mapped[bool]` の型ヒントから来ています。`Optional` の付かない型ヒントは空を許さない列になることを Day 8 で見ました。

ファイルの下の方には `def downgrade():` もあります。`upgrade` を取り消す命令（`op.drop_table('user')`）が書いてあります。記録を 1 つ戻すときに使う命令です。この教材では戻す操作はしません。

#### flask db upgrade で表を作る

ここまででできたのは記録のファイルだけです。データベースの中はまだ空です。記録をデータベースに当てます。

```text
poetry run flask db upgrade
```

```text
INFO  [alembic.runtime.migration] Context impl SQLiteImpl.
INFO  [alembic.runtime.migration] Will assume non-transactional DDL.
INFO  [alembic.runtime.migration] Running upgrade  -> 0e4a9030c590, create user table
```

`Running upgrade  -> 0e4a9030c590` は「何も当たっていない状態から `0e4a9030c590` の記録まで進めた」という意味です。このとき `instance/site.db` に `user` の表ができました。

![flask db init・migrate・upgrade の結果](./screenshots/day09/flask-db.png)

次の命令でデータベースにどの記録まで当てたかを見られます。

```text
poetry run flask db current
```

```text
INFO  [alembic.runtime.migration] Context impl SQLiteImpl.
INFO  [alembic.runtime.migration] Will assume non-transactional DDL.
0e4a9030c590 (head)
```

`(head)` は「いちばん新しい記録まで当たっている」という印です。Flask-Migrate はデータベースの中の `alembic_version` という小さな表に当てた記録の番号を書いておきます。次に `upgrade` を打ったときはその番号より後ろの記録だけを当てます。

#### できたフォルダ

```text
redmine-clone/
├── instance/
│   └── site.db                   ← upgrade で user の表ができた
└── migrations/                   ← flask db init が作った
    ├── README
    ├── alembic.ini
    ├── env.py
    ├── script.py.mako
    └── versions/
        └── 0e4a9030c590_create_user_table.py   ← flask db migrate が作った
```

`migrations` の中のファイルは自分で書き換えません。`env.py` などは命令が使う設定です。`versions` の中は表の変更の記録です。

#### 確認ポイント

- `flask db migrate` の出力に `Detected added table 'user'` が出る
- `flask db upgrade` の出力に `Running upgrade  -> （記録の番号）, create user table` が出る
- `flask db current` の出力の最後の行が `（記録の番号） (head)` になる

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `Error: No such command 'db'.` | Step 1 の `migrate.init_app(app, db)` の行が無い | Step 1 の「よくあるエラー」を見る |
| `INFO  [alembic.env] No changes in schema detected.` | `app/models/__init__.py` が無いか `from app.models.user import User` の行が無い | Step 2 をやり直す。`migrations/versions` にファイルはできていない。そのまま `flask db migrate` を打ち直す |
| `Error: Path doesn't exist: migrations.` | `flask db init` を打つ前に `flask db migrate` を打った | `poetry run flask db init` を先に打つ |
| `Error: Directory migrations already exists and is not empty` | `flask db init` を 2 回打った | 1 回目で作れている。気にせず `flask db migrate` へ進む |
| `ERROR [flask_migrate] Error: Target database is not up to date.` | `flask db upgrade` を打つ前に `flask db migrate` をもう 1 回打った | `poetry run flask db upgrade` を打つ。`versions` には 1 つ目のファイルだけが残っている |

### Step 4: flask shell でユーザーを add・commit し、db.select で取り出す（15分）

できた `user` の表にユーザーを入れて取り出します。ユーザーを登録する画面はまだありません。`flask shell` から Python の行を打って試します。

`flask shell` は `create_app` でアプリを作ってから開く対話モードです。`.env` の設定とデータベースの場所を読み込んだ状態で始まります。`poetry run python` の対話モードではアプリが作られません。そのため `db` で表を読み書きできません。

#### ユーザーを 2 人入れる

`redmine-clone` の中で次の命令を打ちます。`>>>` の後ろを 1 行ずつ打ちます。

```text
poetry run flask shell
```

```text
Python 3.14.6 (main, …) [Clang …] on darwin
App: app
Instance: /Users/taro/projects/redmine-clone/instance
>>> db
<SQLAlchemy sqlite:////Users/taro/projects/redmine-clone/instance/site.db>
>>> User
<class 'app.models.user.User'>
>>> taro = User(name="taro", email="taro@example.com", password_hash="dummy")
>>> print(taro.id)
None
>>> db.session.add(taro)
>>> db.session.commit()
>>> taro.id
1
>>> hanako = User(name="hanako", email="hanako@example.com", password_hash="dummy")
>>> db.session.add(hanako)
>>> db.session.commit()
>>> hanako.id
2
```

最初の 3 行は `flask shell` が開いたときに出す案内です。打つ行ではありません。`Python 3.14.…` の行の細かい中身と `Instance:` の場所はあなたの画面では違います。Windows では `on win32` で終わります。`db` の行も `<SQLAlchemy sqlite:///C:\Users\…\instance\site.db>` のような形で出ます。

`db` と `User` は `import` を書かなくても使えました。`flask shell` を開いた時点で Flask-SQLAlchemy が `db` とモデルのクラスを用意するからです。

`password_hash="dummy"` は仮の値です。`password_hash` の列は空にできないので何か入れる必要があります。パスワードを安全な形に変えて入れる方法は Day 10 で作ります。今日入れたユーザーはこの Step の最後に消します。

`User(…)` でユーザーを作った直後の `taro.id` は `None` です。まだ表に入っていないので番号がありません。対話モードは `None` を打っても何も表示しません。だから `print(…)` で包んで `None` を出しています。

`db.session.add(taro)` は `taro` をセッションという変更のかごに入れます。`db.session.commit()` はかごの中身を表に書き込みます。書き込んだときにデータベースが番号を付けるので `taro.id` は `1` になりました。2 人目の `hanako` は `2` です。

```mermaid
sequenceDiagram
    participant S as flask shell
    participant K as db.session（かご）
    participant D as instance/site.db
    S->>K: add(taro)
    Note over K: まだ表には入っていない
    S->>K: commit()
    K->>D: INSERT INTO user …
    D-->>K: 番号 1 を付けた
    K-->>S: taro.id が 1 になる
```

`add` だけで `commit` を打たずに `flask shell` を閉じた場合はかごの中身が捨てられます。表には何も残りません。何人分かをかごに入れてから `commit` 1 回でまとめて書き込むこともできます。

#### 条件を付けて取り出す

同じ `flask shell` で続けて打ちます。

```text
>>> db.session.execute(db.select(User)).scalars().all()
[User('taro', 'taro@example.com'), User('hanako', 'hanako@example.com')]
>>> db.session.execute(db.select(User).order_by(User.name)).scalars().all()
[User('hanako', 'hanako@example.com'), User('taro', 'taro@example.com')]
>>> db.session.execute(db.select(User).filter_by(name="taro")).scalar_one_or_none()
User('taro', 'taro@example.com')
>>> print(db.session.execute(db.select(User).filter_by(name="jiro")).scalar_one_or_none())
None
>>> db.session.execute(db.select(User).filter(User.id >= 2)).scalars().all()
[User('hanako', 'hanako@example.com')]
>>> db.session.get(User, 1)
User('taro', 'taro@example.com')
>>> print(db.session.get(User, 99))
None
```

`User('taro', 'taro@example.com')` という見え方は昨日 `User` クラスに書いた `__repr__`（対話モードでの見え方を決めるメソッド）で決まっています。

1 行目は 3 つの部分に分けて読みます。

| 部分 | すること |
|------|---------|
| `db.select(User)` | 「`user` の表から全部の行を取る」という注文を組み立てる。この時点ではまだ表を読まない |
| `db.session.execute(…)` | 注文をデータベースに出して結果を受け取る |
| `.scalars().all()` | 結果の各行を `User` にしてリストにまとめる |

注文を組み立てる段階と実行する段階は分かれています。だから `db.select(User)` の後ろに条件を `.` でつないで足せます。

| つなぐもの | 意味 | 上の例 |
|-----------|------|--------|
| `.order_by(User.name)` | 名前の順に並べる | `hanako` が先に来た |
| `.filter_by(name="taro")` | 列の値が等しい行だけにする | `taro` だけ |
| `.filter(User.id >= 2)` | `>=` や `<` のような比べ方で行を絞る | `id` が 2 以上の `hanako` だけ |

`filter_by` は「列の名前 = 値」だけを書ける短い形です。`filter` にはクラスの列と比べる式（`User.id >= 2` など）を書けます。

最後の受け取り方は何件返ってくるかで選びます。

| 受け取り方 | 返すもの | 使う場面 |
|-----------|---------|---------|
| `.scalars().all()` | リスト（0 件なら `[]`） | 一覧の画面 |
| `.scalar_one_or_none()` | 1 件ならその `User`、0 件なら `None` | 名前やメールアドレスで 1 人を探すとき |
| `db.session.get(User, 1)` | 主キー（行ごとに違う番号の列。ここでは `id`）が `1` の `User`、無ければ `None` | 番号が分かっているとき |

`None` が返る 2 つの行を `print(…)` で包んだのは `print(taro.id)` と同じ理由です。

#### 書き換える・失敗を取り消す

```text
>>> taro = db.session.get(User, 1)
>>> taro.department = "開発部"
>>> db.session.commit()
>>> db.session.get(User, 1).department
'開発部'
```

書き換えるときは取り出した `User` の属性に値を入れて `commit` します。セッションは自分が取り出した `User` の変化を覚えています。`commit` のときに変わった列を表に書き込みます。

次はわざと失敗させます。`name` の列は `unique=True` です。同じ `taro` をもう 1 人入れることはできません。

```text
>>> db.session.add(User(name="taro", email="other@example.com", password_hash="dummy"))
>>> db.session.commit()
Traceback (most recent call last):
（File で始まる行などが続きます）
sqlite3.IntegrityError: UNIQUE constraint failed: user.name

The above exception was the direct cause of the following exception:

Traceback (most recent call last):
（File で始まる行などが続きます）
sqlalchemy.exc.IntegrityError: (sqlite3.IntegrityError) UNIQUE constraint failed: user.name
[SQL: INSERT INTO user (name, email, password_hash, display_name, department, is_admin, is_active, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)]
[parameters: ('taro', 'other@example.com', 'dummy', None, None, 0, 1, '2026-…', '2026-…')]
(Background on this error at: https://sqlalche.me/e/20/gkpj)
```

`Traceback` から始まる長い出力が 2 回続きます。1 回目の最後の `sqlite3.IntegrityError` は SQLite が出したエラーです。間の `The above exception was the direct cause of the following exception:` は「上のエラーが原因で下のエラーが起きた」という意味です。2 回目の最後の `sqlalchemy.exc.IntegrityError` は同じ失敗を SQLAlchemy が伝え直したものです。

`UNIQUE constraint failed: user.name` は「`user` の表の `name` に同じ値が入るので断った」という意味です。最後の 3 行は断られた命令（`[SQL: …]`）・入れようとした値（`[parameters: …]`）・説明のページの URL（`(Background on this error …)`）です。

失敗した直後のセッションは失敗したかごを抱えたままです。そのまま次の行を打つと別のエラーになります。

```text
>>> db.session.execute(db.select(User)).scalars().all()
Traceback (most recent call last):
（File で始まる行などが続きます）
sqlalchemy.exc.PendingRollbackError: This Session's transaction has been rolled back due to a previous exception during flush. To begin a new transaction with this Session, first issue Session.rollback(). Original exception was: (sqlite3.IntegrityError) UNIQUE constraint failed: user.name
（[SQL: …] で始まる 3 行が続きます）
```

`first issue Session.rollback()` は「先に `rollback` を打って」という案内です。`rollback` はかごに入っていた失敗した変更を捨てます。

```text
>>> db.session.rollback()
>>> db.session.execute(db.select(User)).scalars().all()
[User('taro', 'taro@example.com'), User('hanako', 'hanako@example.com')]
```

表には元の 2 人だけが残っています。失敗した `commit` で書くはずだった変更は表に 1 つも入りません。後の Day の画面では `try` で `commit` を囲みます。失敗したら `except` の中で `db.session.rollback()` を呼ぶ形でこの手順を書きます。

#### 番号で探して無ければ 404 にする・消す

```text
>>> db.get_or_404(User, 1)
User('taro', 'taro@example.com')
>>> db.get_or_404(User, 99)
Traceback (most recent call last):
（File で始まる行などが続きます）
werkzeug.exceptions.NotFound: 404 Not Found: The requested URL was not found on the server. If you entered the URL manually please check your spelling and try again.
```

`db.get_or_404` は `db.session.get` と同じく番号で 1 件を探します。違うのは見つからなかったときです。`None` を返す代わりに 404 のエラーを起こします。後の Day の「タスクの詳細」のような画面で使います。無い番号の URL を開いた人には Day 7 で作った 404 の画面が出ます。`flask shell` には画面が無いのでエラーの文がそのまま出ました。

最後に今日入れた 2 人を消します。`for` の行を打って Enter を押すと `...` が出ます。空白 4 つに続けて `db.session.delete(user)` を打ってから Enter を 2 回押します。

```text
>>> for user in db.session.execute(db.select(User)).scalars().all():
...     db.session.delete(user)
...
>>> db.session.commit()
>>> db.session.execute(db.select(User)).scalars().all()
[]
```

`db.session.delete(user)` もかごに「この行を消す」と入れるだけです。`commit` で表から消えます。最後の `[]` で表が空に戻ったことが分かります。確かめたら `exit()` で閉じます。

#### 確認ポイント

- `taro.id` が `commit` の前は `None`、後は `1` になる
- `filter_by(name="taro")` の行が `User('taro', 'taro@example.com')` を返す
- 同じ名前を入れた `commit` が `IntegrityError` になる
- `rollback` の後の一覧が 2 人に戻る
- 最後の一覧が `[]` になる

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `NameError: name 'db' is not defined` | `poetry run python` で対話モードを開いた | `exit()` で閉じて `poetry run flask shell` で開き直す |
| `sqlalchemy.exc.OperationalError: (sqlite3.OperationalError) no such table: user` | Step 3 の `flask db upgrade` を打っていない | `exit()` で閉じて `poetry run flask db upgrade` を打ってから開き直す |
| `sqlalchemy.exc.IntegrityError: (sqlite3.IntegrityError) NOT NULL constraint failed: user.password_hash` | `User(…)` に `password_hash="dummy"` を書き忘れた | `db.session.rollback()` を打ってから `password_hash="dummy"` を足した行を打ち直す |
| `sqlalchemy.exc.PendingRollbackError` で始まる文 | エラーの後で `rollback` を打たずに続けた | `db.session.rollback()` を打ってから続ける |
| 最初の `db.session.commit()` が `sqlalchemy.exc.IntegrityError: (sqlite3.IntegrityError) UNIQUE constraint failed: user.name` で失敗する | この Step を前に途中まで試し、最後に 2 人を消す前に `flask shell` を閉じた。表に taro が残っている | `db.session.rollback()` を打つ。続けて、この Step の最後の `for` の 3 行と `db.session.commit()` で表を空にしてから、`taro = User(…)` の行から打ち直す。表が空に戻れば、番号はまた `1` から付く |
| `IndentationError: expected an indented block` | `...` の後ろに空白 4 つを打たずに `db.session.delete(user)` を打った | もう一度 `for` の行から打ち、`...` の後ろに空白 4 つを入れる |


### Step 5: flask run で画面を開いて確かめる（10分）

アプリを起動してトップページが今までどおり出ることを確かめます。今日足した `from app import models` と `migrate.init_app(app, db)` は起動のたびに `create_app` の中で実行されます。この 2 行で起動が止まらないことを本物の画面で見ておきます。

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
 * Debugger PIN: 163-917-822
```

Chrome か Edge で `http://127.0.0.1:5000/` を開きます。見出し `Redmine Clone` のトップページが出ます。

![今日の変更の後も出るトップページ](./screenshots/day09/top.png)

```mermaid
sequenceDiagram
    participant T as ターミナル
    participant F as create_app
    participant B as ブラウザ
    T->>F: flask run --debug
    F->>F: db と migrate をアプリにつなぐ
    F->>F: from app import models で User を読む
    B->>F: GET /
    F-->>B: 200 とトップページ
```

ターミナルには次の行が増えます。

```text
127.0.0.1 - - [31/Oct/2026 06:15:11] "GET / HTTP/1.1" 200 -
127.0.0.1 - - [31/Oct/2026 06:15:12] "GET /favicon.ico HTTP/1.1" 404 -
```

`GET /` の行の最後が `200`（成功）です。トップページはまだデータベースを読みません。ユーザーの表を画面で使うのはログインの画面を作る Day 12 からです。`/favicon.ico` の行は Day 7 で見たとおり、タブに出す小さな絵をブラウザが自分で頼んだ記録です。このアプリはその URL を受け持っていないので `404` のままです。

![flask run で GET / に 200 を返した記録](./screenshots/day09/flask-run.png)

時刻と `Debugger PIN` の数字はあなたの画面と違います。確かめたら Ctrl+C で止めます。

#### 確認ポイント

- `http://127.0.0.1:5000/` で見出し `Redmine Clone` のトップページが出る
- ターミナルの `GET /` の行の最後が `200` になる

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| ターミナルに `Traceback` が出て起動しない | Step 1 か Step 2 のコードに打ち間違いがある | 最後の行の文を Step 1 と Step 2 の「よくあるエラー」で探す |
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

Untracked files:
  (use "git add <file>..." to include in what will be committed)
	app/models/__init__.py
	migrations/

no changes added to commit (use "git add" and/or "git commit -a")
```

一覧に `migrations/` はありますが `instance/` はありません。配布の `.gitignore` に `instance/` と `*.db` の行があるからです。

| ファイル | Git に入れるか | 理由 |
|---------|---------------|------|
| `migrations/` | 入れる | 表の作り方の記録。本番のサーバーも同じ記録で表を作る |
| `instance/site.db` | 入れない | あなたの手元で入れたデータ。人ごと・サーバーごとに中身が違う |

```mermaid
flowchart LR
    A["app/__init__.py<br>app/models/__init__.py<br>migrations/"] -->|git add .| B["次の記録に入れるもの"]
    B -->|git commit| C["今日の記録"]
```

```text
git add .
git commit -m "Flask-Migrate で user の表を作る"
git log --oneline -1
```

```text
[main cb6f440] Flask-Migrate で user の表を作る
 7 files changed, 240 insertions(+)
 create mode 100644 app/models/__init__.py
 create mode 100644 migrations/README
 create mode 100644 migrations/alembic.ini
 create mode 100644 migrations/env.py
 create mode 100644 migrations/script.py.mako
 create mode 100644 migrations/versions/0e4a9030c590_create_user_table.py
cb6f440 Flask-Migrate で user の表を作る
```

`7 files changed` は `app` の 2 つと `migrations` の 5 つです。`migrations/versions` のファイルの名前と先頭の 7 文字はあなたの画面では違う文字になります。

![git add から git log までの結果](./screenshots/day09/git-commit.png)

#### 確認ポイント

- `git log --oneline -1` に `Flask-Migrate で user の表を作る` が出る
- `git status` を打ち直すと `nothing to commit, working tree clean` が出る

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `git log --oneline -1` に昨日のメッセージが出る | `git commit` の前に `git add .` を打たなかった | `git add .` を打ってから `git commit` を打ち直す |
| `git status` の一覧に `instance/` が出る | 配布の `.gitignore` を書き換えたか消した | 配布の ZIP から `.gitignore` を `redmine-clone` の直下へ戻す |

## 今日手に入れたもの

`instance/site.db` に `user` の表ができました。表の作り方は `migrations/versions` の記録ファイルとして Git に入っています。

`flask shell` からユーザーを入れる（`add` と `commit`）・探す（`db.select` と `db.session.get`）・書き換える・消す（`delete`）ができました。失敗した `commit` は `rollback` で取り消せることも見ました。

## 今日学んだ用語

| 用語 | 意味 |
|------|------|
| マイグレーション | データベースの表の変更を 1 回分ずつ書いた記録。`migrations/versions` に 1 ファイルずつ並ぶ |
| `flask db init`・`migrate`・`upgrade` | 記録の置き場を作る・モデルと表の差を記録する・記録を表に当てる命令 |
| Alembic | Flask-Migrate が中で使っている部品。記録を書いて当てる |
| `flask shell` | `create_app` でアプリを作ってから開く対話モード。`db` とモデルのクラスがすぐ使える |
| セッション（`db.session`） | 表への変更をためておくかご。`add`・`delete` でためて `commit` で書き込む。`rollback` で捨てる |
| `db.select` | 「どの表から・どの条件で・どの順に」を組み立てる注文。`db.session.execute` で実行する |
| `filter_by` と `filter` | 行を絞る条件。`filter_by` は `名前="値"`、`filter` は `User.id >= 2` のような式を書く |
| 主キー | 行ごとに違う値が入る列。`user` の表では `id`。`commit` のときにデータベースが番号を付ける |

## 理解チェック

今日書いたコードと出た結果を思い出しながら答えてみてください。答えは各問のすぐ下にあります。

**Q1. `app/models/__init__.py` を作らずに `flask db migrate` を打つと何が起きますか。**

A. `No changes in schema detected.` と出ます。記録ファイルはできません。`User` クラスを書いた `user.py` が読み込まれないので Flask-Migrate は `user` の表を知りません。

**Q2. `flask shell` で `db.session.add(User(…))` を打ってから `commit` を打たずに `exit()` で閉じました。表にユーザーは入っていますか。**

A. 入っていません。`add` はセッションのかごに入れるだけです。表に書き込むのは `commit` です。

**Q3. 後の Day で `User` クラスに列を 1 つ足しました。表にその列を作るにはどの命令をどの順で打ちますか。**

A. まず `poetry run flask db migrate -m "説明"` で差を記録します。次に `poetry run flask db upgrade` で当てます。`flask db init` は 1 回目だけなのでもう打ちません。

## 次回予告

明日の Day 10 ではパスワードを戻せない形へ変えてから表へ入れるメソッドを User クラスに足します。

ログインしているかどうかをアプリが覚えておくための部品もつなぎます。

---

## 次に読むもの

- 前の日: [Day 8](./day08_データベースとUserモデル.md)
- 次の日: [Day 10](./day10_パスワードのハッシュとLoginManager.md)
- 最初の日: [Day 1](./day01_ターミナルを開きPythonを入れて値と変数を試す.md)

<!-- textlint-disable ja-technical-writing/ja-no-mixed-period, ja-technical-writing/no-doubled-conjunction, ja-technical-writing/no-exclamation-question-mark -->

---

## 奥付

| | |
|---|---|
| タイトル | Day 9: flask db upgrade で表を作り、ユーザーを入れて取り出す |
| 著者 | 磯貝光佑 |
| 版 | 第1版（2026年10月31日） |

© 2026 磯貝光佑

本書は購入者個人の利用に限ります。本書に掲載されたコードの写経、および自分のプロジェクトへの転用・改変は自由です。本書（PDF・Markdown）および付属コードの再配布・転売・第三者との共有は、形態を問わず禁止します。
