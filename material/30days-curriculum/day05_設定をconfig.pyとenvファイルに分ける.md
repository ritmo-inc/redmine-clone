# Day 5: 設定を config.py と .env に分ける

Day 4 では `create_app` を書いてアプリを起動しました。今のアプリは自分で決めた設定を 1 つも持っていません。今日はアプリに設定を持たせます。

設定には 2 種類あります。誰が使っても同じ値と、パソコンごとに変える秘密の値です。前者は `config.py` に書いて Git の記録に入れます。後者は `.env` に書いて記録から外します。

## 今日のゴール

Day 5 を終えると `create_app` が `config.py` と `.env` の両方から設定を読み込むようになります。読み込んだ値を対話モードで 1 つずつ取り出して確かめられるようにもなります。

- [ ] 配布の `.env.example` を写して `.env` を作り、`SECRET_KEY` に自分だけの値を入れる
- [ ] `config.py` に `Config` クラスを書き、対話モードで値を取り出す
- [ ] `create_app` に設定を読み込む行を足し、対話モードで `app.config` の値を確かめる
- [ ] `flask run --debug` で起動し、`.env` が読まれた印の 1 行を見る
- [ ] `config.py` と `app/__init__.py` を 3 回目の commit にする

## なぜこれをやるのか

Day 12 から作るログインは、ログインした人の記録を Cookie（ブラウザがサイトごとに預かる小さなデータ）に入れます。Cookie はブラウザを使う人が自分で書き換えられます。そこで Flask は Cookie の中身に「署名」を付けます。署名は `SECRET_KEY` という鍵の値から計算します。鍵を知らない人は正しい署名を作れません。だから書き換えた Cookie はアプリに見破られます。

この鍵は人に見られた時点で役に立たなくなります。鍵をコードに直接書けば Git の記録を見た人にも鍵が見えます。Day 4 で `.gitignore` の `*.env*` の行を読みました。あの行は今日作る `.env` を記録から外すためのものです。

ログインはまだ先です。それでも鍵を今日用意するのは、設定の置き場を今日作るからです。秘密の値の置き場と読み込む行を一度に作っておけば、Day 12 では鍵のことを考えずにログインの処理だけを書けます。

一方でアップロードの上限のような値は誰のパソコンでも同じです。秘密でもありません。こちらは `config.py` にまとめて記録に入れます。今日は 2 つの置き場を作ります。そして `create_app` が両方を読む順番を決めます。

### 新しく学ぶ概念

| 概念 | 読み方 | 役割 | 例え |
|------|--------|------|------|
| クラス | クラス | 名前の付いた値（属性）と関数をひとまとめにする入れ物。`class 名前:` で作る | 学校の時間割表。1 枚の表に「1 時間目は国語」のような項目がまとまっている |
| アプリの設定（`app.config`）と辞書（`dict`） | アップ・コンフィグ・じしょ | `app.config` はアプリの本体が持つ設定の一覧。辞書（`{"名前": 値}` で書き、`[]` に名前を入れて値を取り出す型）と同じ書き方で値を出し入れする | 家の決まりを書いた紙。冷蔵庫に貼っておけば家族の誰でも「ゴミ出しの曜日」のような項目の名前で読める |

今日の辞書は `app.config` を読むための書き方です。だから `app.config` と 1 つの概念にまとめて学びます。辞書だけを使う場面は Day 7 にも出てきます。
| 環境変数と `.env` | かんきょうへんすう・ドット・エンブ | 環境変数はプログラムの外からプログラムに渡す名前付きの値。`.env` はその値を書いておくファイル | 学校の連絡帳。家で書いた内容を学校で先生が読む。家がプログラムの外、学校がプログラムの中にあたる |

## 実装ステップ一覧

| ステップ | 作業内容 | 所要時間 |
|---------|---------|---------|
| Step 1 | 配布の .env.example を .env に写して SECRET_KEY を入れる | 8分 |
| Step 2 | Config クラスを書く | 12分 |
| Step 3 | create_app に設定を読み込ませる | 14分 |
| Step 4 | flask run で画面を開いて確かめる | 10分 |
| Step 5 | git add と git commit でこの Day の終わりを残す | 3分 |

**合計時間**: 約 47 分です。

表の分は手を動かす時間です。今日はクラスと環境変数の説明を読む時間が長くなります。エラーを直す時間と合わせて 40 分ほどを足してください。全部で約 87 分です。

### Step 1: 配布の .env.example を .env に写して SECRET_KEY を入れる（8分）

秘密の設定を書くファイル `.env` を作ります。配布物には見本の `.env.example` が入っています。見本を写して名前を `.env` にします。中の `SECRET_KEY` は自分だけの値に変えます。見本は記録に入っていて誰でも読めます。だから見本の値のまま使ってはいけません。

#### 見本を写す

`redmine-clone` の中で次の 1 行を打ちます。OS ごとに打つ命令が違います。どちらも「`.env.example` を写して `.env` という名前で置く」命令です。何も表示されなければ成功です。

Windows の PowerShell では次の 1 行を打ちます。

```powershell
Copy-Item .env.example .env
```

macOS と Linux のターミナルでは次の 1 行を打ちます。

```bash
cp .env.example .env
```

#### 鍵にする値を作る

鍵には人が思いつかない長い文字の並びを使います。Python に最初から入っている `secrets` モジュール（推測されにくい乱数を作る関数をまとめたもの）に作らせます。

```text
poetry run python -c "import secrets; print(secrets.token_hex(32))"
```

```text
af7d0a5a667636f0d7f356e4da649f487173d6c12ecd591c3eef46cdce19ae91
```

`-c` は「後ろの `"…"` を Python のプログラムとして 1 回だけ実行する」という指定です。`token_hex(32)` は 0〜9 と a〜f の 64 文字を返します。打つたびに出る文字が変わります。上の値はこの教材を作ったときの 1 回分です。あなたの画面の値を使ってください。

#### .env を書き換える

VS Code の左の一覧で `.env` を開きます。`.env` の名前は薄い色で表示されます。`.gitignore` に当てはまって記録に入らないファイルを VS Code はこの色で示します。4 行目の `your-secret-key-here` を消します。そこへさっき出た 64 文字を貼り付けて保存します。

```text
# flask コマンドが読み込むアプリ（app/ パッケージの create_app）
FLASK_APP=app
# セッションの署名に使う鍵。本番では必ず長い乱数に変える
SECRET_KEY=af7d0a5a667636f0d7f356e4da649f487173d6c12ecd591c3eef46cdce19ae91

# データベースの URL。未設定なら instance/site.db（SQLite）を使う。
# PostgreSQL は postgresql://ユーザー:パスワード@ホスト:5432/DB名 の形で書く
DATABASE_URL=sqlite:///instance/site.db
```

`.env` は `名前=値` の行を並べたファイルです。`=` の左が名前、右が値です。`#` で始まる行はメモです。読むときは飛ばされます。

| 名前 | 値の意味 | 使い始める日 |
|------|---------|-------------|
| `FLASK_APP` | Flask の命令が読み込むアプリ。`app` は `app` フォルダのこと | 今日（Step 4 で確かめる） |
| `SECRET_KEY` | Cookie の署名に使う鍵 | 今日（Step 3 で読み込む） |
| `DATABASE_URL` | データベース（データを表の形で残しておく場所）の場所。手元では SQLite（1 つのファイルに表を全部書き込むデータベース）のファイルを指す | Day 8 |

メモの行に出てくる言葉も確かめておきます。

| メモの言葉 | 意味 | 今日の扱い |
|-----------|------|-----------|
| セッション | ブラウザとの何回ものやり取りをまたいで、アプリが覚えておく情報。ログインしている人が誰かを覚えておくのに使う。Flask はこの情報を Cookie に入れてブラウザに持たせる | 署名の鍵だけを今日入れる |
| 本番 | アプリをインターネットに公開し、実際に人が使うサーバー。今は自分のパソコンだけで動かしている | 後の Day で公開する |
| PostgreSQL | 本番のサーバーで使うデータベース。手元の SQLite と違い、ファイルではなく別のプログラムとして動く | 使わない。手元は SQLite |

#### 確認ポイント

- VS Code の左の一覧に `.env` と `.env.example` の 2 つが並ぶ
- `.env` の `SECRET_KEY=` の右が `your-secret-key-here` ではなく 64 文字になっている

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `Cannot find path` を含む文（Windows） | `redmine-clone` の外で打った | `cd ~/projects/redmine-clone` で中に入ってから打ち直す |
| `zsh: command not found: Copy-Item`（macOS） | Windows の PowerShell 用の命令を macOS のターミナルで打った | macOS 用の `cp .env.example .env` を打つ |
| `No such file or directory` を含む文（macOS・Linux） | `redmine-clone` の外で打った | `cd ~/projects/redmine-clone` で中に入ってから打ち直す |
| `Poetry could not find a pyproject.toml file in` で始まる文 | `redmine-clone` の外で `poetry run` を打った | `cd ~/projects/redmine-clone` で中に入ってから打ち直す |
| VS Code の一覧に `.env` が見えない | 写す命令を打つ前の一覧のまま | 一覧の上にある丸い矢印（Refresh Explorer）を押して表示し直す |

### Step 2: Config クラスを書く（12分）

誰のパソコンでも同じ値の設定を `config.py` にまとめます。まとめる入れ物にクラスを使います。

#### クラスは名前の付いた値をまとめる入れ物

Day 2 で書いた関数は「処理」に名前を付けました。クラスは「値の集まり」に名前を付けます。`class Config:` の下に字下げして `名前 = 値` を並べます。並べた値は `Config` に属します。クラスに属する名前を属性（アトリビュート）と呼びます。取り出すときは `Config.名前` と `.` でつなぎます。Day 2 の `math.ceil` と同じ書き方です。

#### config.py を作る

`config.py` は `app` フォルダの中ではなく `redmine-clone` の直下に作ります。VS Code の左の一覧で何も無い所を右クリックします。出てきたメニューで `New File...` を選んで `config.py` と打ちます。

```text
redmine-clone/
├── .env              ← Step 1 で作った
├── .env.example
├── app/
│   ├── __init__.py
│   └── templates/ など
├── config.py         ← 今作る
└── pyproject.toml など
```

`app` フォルダには配布の `templates` や `static` なども入っています。図では `__init__.py` のほかを「など」にまとめました。

作ったファイルに次の内容を書きます。1 行目の `# filepath:` の行は打ちません。

```python
# filepath: config.py
# create_app() が最初に読み込み、そのあと環境変数と create_app(config_object=...) の値で上書きする
from datetime import timedelta


class Config:
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    # ログインの有効期限
    PERMANENT_SESSION_LIFETIME = timedelta(days=1)
    # JavaScript からセッションの Cookie を読ませない・別サイトからの POST に Cookie を付けない
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    # アップロードされるリクエストの上限（16MB）
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024
```

書いたら Ctrl+S（macOS は Command+S）で保存します。

属性の名前は全部大文字です。Flask は設定を読み込むとき大文字の名前だけを拾います。だから小文字で書いた名前は設定になりません。名前の綴りも Flask が決めたものです。1 文字違うと Flask はその設定を知らない名前として扱います。

| 属性 | 値 | 意味 |
|------|----|------|
| `SQLALCHEMY_TRACK_MODIFICATIONS` | `False` | データベースの部品が持つ「データの書き換えを 1 件ずつ見張って知らせる」機能を切る。この教材ではその知らせを使わないので切っておく。データベースの部品をアプリに組み込む日（Day 8）から読まれる |
| `PERMANENT_SESSION_LIFETIME` | `timedelta(days=1)` | ログインが続く長さ。`timedelta` は「時間の長さ」を表す型で、ここでは 1 日 |
| `SESSION_COOKIE_HTTPONLY` | `True` | ページの中で動くプログラム（JavaScript）からログインの Cookie を読ませない |
| `SESSION_COOKIE_SAMESITE` | `"Lax"` | 別のサイトから送られてきたフォームの送信に、ログインの Cookie を付けない |
| `MAX_CONTENT_LENGTH` | `16 * 1024 * 1024` | ブラウザから受け取るデータの上限。1024 を 2 回掛けたものが 1MB なので、16MB になる |

ログインとアップロードはまだ作っていません。それでも全部の行を今日書くのは設定を 1 か所に集めておくためです。後の Day でログインを作るときに「どこに設定を書いたか」を探さずに済みます。

`SECRET_KEY` はここに書きません。`config.py` は Git の記録に入るからです。

#### 対話モードで属性を取り出す

`redmine-clone` の中で `poetry run python` を打って対話モードを開きます。`>>>` の後ろを 1 行ずつ打ちます。

```text
>>> from config import Config
>>> Config.MAX_CONTENT_LENGTH
16777216
>>> Config.SESSION_COOKIE_SAMESITE
'Lax'
>>> Config.PERMANENT_SESSION_LIFETIME
datetime.timedelta(days=1)
>>> Config.SECRET_KEY
Traceback (most recent call last):
  File "<python-input-4>", line 1, in <module>
    Config.SECRET_KEY
AttributeError: type object 'Config' has no attribute 'SECRET_KEY'
```

`from config import Config` は `config.py` から `Config` を取り出す行です。Day 2 の `from math import floor` と同じ形です。`redmine-clone` の直下で開いた対話モードは同じフォルダの `config.py` を見つけられます。

`16 * 1024 * 1024` は計算した結果の `16777216` で返ってきました。クラスの中の行は `config.py` を読み込んだときに 1 回だけ実行されます。属性には実行した結果の値が入ります。

最後の `AttributeError` は「`Config` にその名前の属性は無い」というエラーです。`SECRET_KEY` を書かなかったので正しい結果です。確かめたら `exit()` と打って対話モードを閉じます。`exit()` は Day 1 の `exit` に括弧を付けた形で、どちらでも閉じられます。

#### 確認ポイント

- `Config.MAX_CONTENT_LENGTH` が `16777216` を返す
- `Config.SECRET_KEY` が `AttributeError` になる

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `ModuleNotFoundError: No module named 'config'` | `config.py` を `app` フォルダの中に作った。または `redmine-clone` の直下ではない場所で対話モードを開いた | VS Code の一覧で `config.py` を `redmine-clone` の直下へドラッグして移す。`exit()` で閉じ、`redmine-clone` の直下で開き直す |
| `ImportError: cannot import name 'Config' from 'config'` で始まる文 | `class config:` のように先頭を小文字で書いた | `class Config:` に直して保存し、対話モードを開き直す |
| `IndentationError: unindent does not match any outer indentation level` | 字下げの空白の数が行によって違う | `class Config:` の下の行を全部、空白 4 つの字下げにそろえる |
| `NameError: name 'Lax' is not defined` | `"Lax"` の `"` を付け忘れた | `SESSION_COOKIE_SAMESITE = "Lax"` に直す |

### Step 3: create_app に設定を読み込ませる（14分）

`create_app` が作るアプリの本体に Step 1 と Step 2 の設定を読み込ませます。読み込む順番は次の図のとおりです。後から読んだ値が前の値を上書きします。

```mermaid
flowchart LR
    A[".env の値を<br>環境変数にする"] --> B["config.py の<br>Config を読む"]
    B --> C["環境変数の<br>SECRET_KEY を読む"]
    C --> D["config_object が<br>あれば上書きする"]
```

環境変数の `SECRET_KEY` は `config.py` の後に読みます。だから同じ名前が両方にあれば環境変数の値が残ります。この順番なら本番のサーバーの設定画面で入れた鍵が `config.py` の値より優先されます。

#### import に 2 行足す

今日からすでにあるファイルの一部だけを変えるコードが出てきます。そのときはコードの 2 行目に `# ◆` で始まる印を置きます。印は「どこをどう変えるか」の指示です。この行も打ちません。

```python
# filepath: app/__init__.py
# ◆ import に追加
import os

from dotenv import load_dotenv
from flask import Flask, current_app
```

`# ◆ import に追加` は「ファイルの先頭の `import` の並びにこの行を足す」という意味です。最後の `from flask import Flask, current_app` は Day 4 で書いた行です。足す場所の目印として載せています。この行の上に `import os` と空行と `from dotenv import load_dotenv` を足します。足した後の `app/__init__.py` の先頭は上のコードと同じ 4 行になります。

`os` は Python に最初から入っているモジュールです。環境変数を読む `os.environ` を持っています。`dotenv` は Day 3 の `poetry install` が入れた部品です。`.env` の行を環境変数にする `load_dotenv` を持っています。Python に最初から入っているものを上に書きます。後から入れた部品は空行を挟んでその下に書きます。読む人が「どれを `poetry install` で入れたか」を見分けられるようにする並べ方です。

#### create_app を置き換える

```python
# filepath: app/__init__.py
# ◆ create_app を置き換え
def create_app(config_object=None, instance_path=None):
    # .envファイルを読み込む
    load_dotenv()

    app = Flask(__name__, instance_path=instance_path)

    # 基本設定（config.py の Config）。そのあと環境で決まる値を足す
    app.config.from_object("config.Config")
    # セキュリティ上重要: 本番環境では必ず環境変数で強力なキーを設定してください
    app.config["SECRET_KEY"] = os.environ.get(
        "SECRET_KEY", "dev-key-change-in-production-warning"
    )

    # config_object（テストの設定など）が指定されていれば上書きする
    if isinstance(config_object, dict):
        app.config.update(config_object)
    elif config_object is not None:
        app.config.from_object(config_object)

    return app
```

`# ◆ create_app を置き換え` は「`def create_app` の行から `return app` の行までを、できあがりがこの中身と同じになるように直す」という意味です。今日のコードには省いた行が無いので、関数の全体がそのまま載っています。Day 4 の 4 行を消してからこの 20 行を書いても、足りない行を差し込んでも、できあがりは同じです。保存したら上のコードと 1 行ずつ見比べます。

明日からは同じ「置き換え」の印のコードに `# ...` の行が混ざります。`# ...` は「ここにある今の行はそのまま残す」という印です。その場合は関数を打ち直さずに、指示された行だけを足します。読み方は Day 6 で、そのコードの直前に説明します。

上から順に何をしているかを見ていきます。

`load_dotenv()` は `.env` を探して `名前=値` の行を環境変数にします。環境変数はプログラムを起動した側から渡される値です。プログラムの中からは `os.environ` で読めます。`.env` の値をわざわざ環境変数に入れるのは本番のサーバーでも同じ書き方で鍵を読むためです。本番では `.env` を置きません。サーバーの設定画面で環境変数を直接入れます。その場合も `os.environ` から読む行はそのまま使えます。

`app.config` はアプリの本体が持つ設定の一覧です。`app.config["名前"]` で値を出し入れします。`[]` の中に名前を書いて値を取り出す型を辞書（`dict`）と呼びます。`[]` の中に書く名前を、辞書のキー（key）と呼びます。`app.config` も辞書と同じ書き方で値を出し入れできます。

`app.config.from_object("config.Config")` は「`config.py` の `Config` の大文字の属性を全部 `app.config` に写す」命令です。`from_object` は `app.config` に `.` でつないで呼ぶ関数です。`Config.MAX_CONTENT_LENGTH` で属性を取り出したのと同じ `.` の使い方です。

`os.environ.get("SECRET_KEY", "dev-key-…")` は環境変数の `SECRET_KEY` を読みます。見つからなければ 2 つ目の値を使います。`.env` を作り忘れても起動はします。そのかわり `dev-key-change-in-production-warning` という誰でも読める値が鍵になります。Step 1 で `.env` に自分の値を入れたのはこのためです。

最後の `if` で使うのは Day 4 で引数だけ用意した `config_object` です。`isinstance(config_object, dict)` は「`config_object` が辞書かどうか」を `True` か `False` で返します。辞書なら `update` でその中身を上書きします。クラスなら `from_object` で写します。何も渡されなければ `None` です。そのときはどちらも行いません。この教材の完成形では試験用のプログラムがここに別の設定を渡します。上書きを最後に置くのは渡した値をほかのどの値よりも優先させるためです。

#### 対話モードで設定を確かめる

`redmine-clone` の中で `poetry run python` を打って対話モードを開きます。

```text
>>> from app import create_app
>>> app = create_app()
>>> app.config["SECRET_KEY"]
'af7d0a5a667636f0d7f356e4da649f487173d6c12ecd591c3eef46cdce19ae91'
>>> app.config["MAX_CONTENT_LENGTH"]
16777216
>>> app.config["PERMANENT_SESSION_LIFETIME"]
datetime.timedelta(days=1)
>>> test_app = create_app({"SECRET_KEY": "test"})
>>> test_app.config["SECRET_KEY"]
'test'
>>> app.config["SECRET_KEY"] == test_app.config["SECRET_KEY"]
False
```

`SECRET_KEY` の値は Step 1 で `.env` に書いた 64 文字と同じです。`.env` の 64 文字が `app.config["SECRET_KEY"]` に入ったと分かります。`MAX_CONTENT_LENGTH` と `PERMANENT_SESSION_LIFETIME` は `config.py` の値です。`from_object` が写しました。

`create_app({"SECRET_KEY": "test"})` の `{"名前": 値}` は辞書の書き方です。辞書を渡して作った `test_app` だけが鍵を `test` にしました。最後の行の `False` は 2 つのアプリの鍵が違うことを示しています。`create_app` を関数にしておいたので設定の違うアプリを 2 つ同時に作れました。確かめたら `exit()` で閉じます。

![対話モードで app.config の値を取り出した結果](./screenshots/day05/repl-config.png)

画像は Linux のパソコンで採りました。`SECRET_KEY` の 64 文字はあなたの `.env` の値と違います。

#### 確認ポイント

- `app.config["SECRET_KEY"]` が `.env` に書いた 64 文字を返す
- `app.config["MAX_CONTENT_LENGTH"]` が `16777216` を返す
- `test_app.config["SECRET_KEY"]` が `'test'` を返す

#### よくあるエラー

エラーの文は最後の行を表の左の列と比べます。

表の直し方でファイルを直しても、同じ対話モードのまま打ち直すと同じエラーが出ます。Python は一度読み込んだ `app/__init__.py` の中身を覚えています。同じ対話モードの中では直す前の中身を使い続けます。`exit()` で対話モードを閉じてから `poetry run python` で開き直します。そのあと `from app import create_app` から打ち直します。

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `app.config["SECRET_KEY"]` が `'dev-key-change-in-production-warning'` を返す | `.env` が無い。名前が `.env.txt` などになっている。`redmine-clone` の外に作った、のどれか | Step 1 をやり直し、VS Code の一覧の `redmine-clone` の直下に `.env` があることを確かめる |
| `NameError: name 'os' is not defined. Did you forget to import 'os'?` | `import os` の行が無い | `import` の並びのコードを見直し、1 行目に `import os` を足す |
| `NameError: name 'load_dotenv' is not defined` | `from dotenv import load_dotenv` の行が無い | `import` の並びのコードを見直して足す |
| `ImportError: module 'config' has no attribute` で始まる文 | `"config.Config"` の後ろの `Config` の綴りが違う（`'Confg'` のように打った名前が出る）か、`config.py` のクラス名が `Config` ではない | `from_object` の行の `"config.Config"` と `class Config:` の行の綴りと大文字小文字をそろえる |
| `ModuleNotFoundError: No module named 'config'` | `config.py` が `redmine-clone` の直下に無い | Step 2 の図の場所に `config.py` を移す |
| `ModuleNotFoundError: No module named 'Config'` | `"Config.Config"` のように前の `config` まで大文字で打った | `from_object` の行を `"config.Config"` に直す。前はファイル名なので小文字、後ろはクラス名なので大文字 |
| `KeyError: 'SECRET_KYE'` のように名前が出る | `[]` の中の名前を打ち間違えた | `KeyError:` の後ろの名前を見て、綴りを直して打ち直す |

### Step 4: flask run で画面を開いて確かめる（10分）

設定を読み込むようになったアプリを `flask run` で起動します。設定の行を足しても起動できることと、`.env` の `FLASK_APP` が読まれたことを確かめます。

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
 * Debugger PIN: 108-333-460
```

Day 4 の出力と比べると 1 行目の `* Serving Flask app 'app'` が増えています。Flask の命令は起動するときに `create_app` とは別に `.env` を読みます。そして `FLASK_APP=app` の値から読み込むアプリを決めます。指定された名前を 1 行目に表示しました。Day 4 の時点では `FLASK_APP` がありませんでした。Flask の命令は決まった順番で `wsgi` と `app` の名前を試して `app` を見つけていました。だからこの行は出ませんでした。

| 読む側 | いつ `.env` を読むか |
|--------|--------------------|
| Flask の命令（`flask run`・`flask routes`） | 命令を打ったとき。`FLASK_APP` を知るため |
| `create_app` の `load_dotenv()` | `create_app()` が呼ばれたとき。Step 3 の対話モードのように Flask の命令を使わない起動でも鍵を読むため |

`.env` を 2 回読んでも値は同じです。`load_dotenv` はすでに環境変数にある名前を上書きしません。

#### ブラウザで開く

Chrome か Edge で `http://127.0.0.1:5000/` を開きます。Day 4 と同じ `Not Found` の見出しと、`The requested URL was not found on the server.` で始まる文が出ます。

```mermaid
sequenceDiagram
    participant B as ブラウザ
    participant F as Flask のアプリ
    Note over F: 起動のとき create_app() が<br>設定を読み込み済み
    B->>F: GET /
    F->>F: ルートの一覧から / を探す（static しか無い）
    F-->>B: 404 Not Found
```

画面は Day 4 と変わりません。今日足したのは設定だけです。URL を受け持つルートは足していません。設定はブラウザの画面には出ません。値が入ったことは Step 3 の対話モードで確かめました。ここで確かめるのは 2 つです。設定の行を足してもアプリが起動することと、頼まれた URL に返事ができることです。

![flask run の 1 行目に Serving Flask app が出て、GET / に 404 を返したログ](./screenshots/day05/flask-run.png)

ターミナルの下の 2 行がブラウザから頼まれたときのログです。頼まれた URL は `/` と `/favicon.ico` です。返事はどちらも Day 4 のときのまま `404` です。時刻と `Debugger PIN` の数字はあなたの画面と違います。確かめたら Ctrl+C で止めます。

#### 確認ポイント

- `poetry run flask run --debug` の 1 行目に `* Serving Flask app 'app'` が出る
- `http://127.0.0.1:5000/` で `Not Found` の画面が出る

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| 1 行目に `Serving Flask app` が出ない | `.env` が `redmine-clone` の直下に無い | Step 1 をやり直す |
| `Traceback` の後の最後の行が `NameError`・`ImportError`・`ModuleNotFoundError` のどれかで始まる | Step 3 のコードに打ち間違いがあるか、`config.py` が `redmine-clone` の直下に無い | Step 3 のよくあるエラーの表で、最後の行と同じ文を探して直す。直したら `poetry run flask run --debug` を打ち直す |
| `Address already in use` と `Port 5000 is in use by another program.`（macOS・Linux） | 別のターミナルで `flask run` が動いたままになっている | そのターミナルで Ctrl+C を押して止める |
| `Port 5000 is in use by another program.` の前に `[WinError 10048]` の日本語の文が出る。またはエラーが出ずに 2 つ目の `flask run` も起動する（Windows） | 別のターミナルで `flask run` が動いたままになっている | どちらかのターミナルで Ctrl+C を押して止める。`flask run` は 1 つだけにする |
| 上の行の後に `On macOS, try searching for and disabling 'AirPlay Receiver'` が続く（macOS） | macOS の AirPlay レシーバー（画面を受け取る機能）が 5000 番を使っている | システム設定の「一般」→「AirDrop と Handoff」で「AirPlay レシーバー」をオフにしてから起動し直す |

### Step 5: git add と git commit でこの Day の終わりを残す（3分）

今日の変更を記録します。その前に `.env` が記録から外れていることを `git status` で確かめます。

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
	config.py

no changes added to commit (use "git add" and/or "git commit -a")
```

`modified:` は「前の記録から中身が変わったファイル」の印です。`app/__init__.py` は Day 4 に記録してから書き足したのでここに並びます。`config.py` は今日初めて作ったので `Untracked files` に並びます。

`.env` はどこにも並びません。`.gitignore` の `*.env*` の行に当てはまるからです。鍵は記録に入りません。

```mermaid
flowchart LR
    A["config.py<br>app/__init__.py"] -->|git add .| B["次の記録に入れるもの"]
    E[".env"] -.->|.gitignore で外れる| X["記録に入らない"]
    B -->|git commit| C["3 回目の記録"]
```

```text
git add .
git commit -m "設定を config.py と .env に分ける"
git log --oneline
```

`git commit` を打つと次の 3 行が出ます。

```text
[main 019453c] 設定を config.py と .env に分ける
 2 files changed, 32 insertions(+)
 create mode 100644 config.py
```

`2 files changed` は 2 つのファイルを記録に入れたという意味です。入ったのは `config.py` と `app/__init__.py` です。`.env` は入っていません。`create mode` の行は `config.py` が今回初めて記録に入ったファイルだという印です。

`git log --oneline` には記録が 3 行並びます。行の先頭の 7 文字は例で、あなたの画面では違う文字になります。下の 2 行は Day 4 の例と同じ番号です。

```text
019453c 設定を config.py と .env に分ける
721e1df create_app でアプリを起動できるようにする
b265638 配布物を展開した直後の状態
```

![git status から git log までの結果](./screenshots/day05/git-commit.png)

#### 確認ポイント

- `git status` の一覧に `.env` が出てこない
- `git log --oneline` に記録が 3 行並ぶ

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `git status` の一覧に `.env` が並ぶ | `.gitignore` の `*.env*` の行が消えたか、書き換わった | VS Code で `.gitignore` を開き、`*.env*` と `!.env.example` の 2 行があるかを見て直す |
| `git log --oneline` に 2 行しか出ない | `git commit` の前に `git add .` を打たなかった | `git add .` を打ってから `git commit` を打ち直す |
| `LF will be replaced by CRLF` を含む `warning:` の行（Windows） | Windows 用の Git が改行の書き方の違いを知らせている | エラーではない。そのまま進めてよい |

## 今日手に入れたもの

今日の終わりに手元でできるようになったことです。

- 自分だけの 64 文字の `SECRET_KEY` を、Git の記録の外の `.env` に置いておける
- 誰のパソコンでも同じ設定を `config.py` の `Config` クラスに大文字の名前で並べられる
- `create_app` に `.env`・`config.py`・`config_object` の順で設定を読み込ませられる
- 対話モードで `app.config["名前"]` から設定の値を取り出せる
- 辞書を渡して、鍵だけが違うアプリをもう 1 つ作れる

3 回目の記録には `config.py` と `app/__init__.py` が入りました。`.env` は `git status` の一覧に出ませんでした。

## 今日学んだ用語

| 用語 | 意味 |
|------|------|
| クラス | 属性（名前の付いた値）と関数をひとまとめにする入れ物。`class 名前:` で作る |
| 属性 | クラスに属する名前。`Config.MAX_CONTENT_LENGTH` のように `.` でつないで取り出す |
| 辞書（`dict`） | `{"名前": 値}` で書き、`[]` に名前を入れて値を取り出す型 |
| 環境変数 | プログラムを起動した側から渡す名前付きの値。`os.environ` で読む |
| `.env` | 環境変数にする `名前=値` を書いたファイル。`.gitignore` で記録から外す |
| `SECRET_KEY` | Cookie の署名に使う鍵。人に見せない |

## 理解チェック

今日打った命令と出た結果を思い出しながら答えてみてください。答えは各問のすぐ下にあります。

**Q1. `SECRET_KEY` を `config.py` の `Config` に書かないで `.env` に書いたのはなぜですか。**

A. `config.py` は Git の記録に入ります。記録を見た人に鍵を読まれてしまうためです。`.env` は `.gitignore` の `*.env*` で記録から外れます。鍵が記録に残りません。

**Q2. `.env` を消してから対話モードで `create_app().config["SECRET_KEY"]` を打つと何が返りますか。**

A. `'dev-key-change-in-production-warning'` が返ります。環境変数に `SECRET_KEY` が無いので `os.environ.get` の 2 つ目の値が使われます。エラーは出ずに起動します。この値は誰でも読めます。鍵がこの値になっていないかは自分で確かめる必要があります。

**Q3. `config.py` に `max_content_length = 1024` と小文字で書き足しました。`app.config["MAX_CONTENT_LENGTH"]` は何を返しますか。**

A. `16777216` のままです。`from_object` が写すのは大文字の名前だけです。小文字の `max_content_length` は設定になりません。

## 次回予告

明日の Day 6 ではブラウザで `/` を開いたときに出るトップページを作ります。使うのは Blueprint（URL を受け持つ関数を機能ごとにまとめた入れ物）とテンプレート（画面に出す HTML のひな形）です。

今日まで `Not Found` だった画面に Day 3 で読んだ `base.html` の見た目が付きます。

---

## 次に読むもの

- 前の日: [Day 4](./day04_Gitで記録を始めcreate_appでアプリを起動する.md)
- 次の日: [Day 6](./day06_Blueprintとテンプレートでトップページを出す.md)
- 最初の日: [Day 1](./day01_ターミナルを開きPythonを入れて値と変数を試す.md)

<!-- textlint-disable ja-technical-writing/ja-no-mixed-period, ja-technical-writing/no-doubled-conjunction, ja-technical-writing/no-exclamation-question-mark -->

---

## 奥付

| | |
|---|---|
| タイトル | Day 5: 設定を config.py と .env に分ける |
| 著者 | 磯貝光佑 |
| 版 | 第1版（2026年10月31日） |

© 2026 磯貝光佑

本書は購入者個人の利用に限ります。本書に掲載されたコードの写経、および自分のプロジェクトへの転用・改変は自由です。本書（PDF・Markdown）および付属コードの再配布・転売・第三者との共有は、形態を問わず禁止します。

<!-- textlint-enable ja-technical-writing/ja-no-mixed-period, ja-technical-writing/no-doubled-conjunction, ja-technical-writing/no-exclamation-question-mark -->
