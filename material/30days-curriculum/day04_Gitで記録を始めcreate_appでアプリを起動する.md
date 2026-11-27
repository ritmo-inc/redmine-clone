# Day 4: Git で記録を始め、create_app でアプリを起動する

Day 3 では Python に入っている Web サーバーにページを頼んで `404` の返事を見ました。今日はその Web サーバーの代わりに自分で書いたアプリを起動します。

その前に Git（ファイルの変更を記録する道具）を入れて今の状態を記録しておきます。今日からコードを書きます。書き間違えて動かなくなったときに「どこを変えたか」を調べる手がかりが要ります。

## 今日のゴール

Day 4 を終えると `redmine-clone` の変更を Git で記録できるようになります。アプリを作る関数 `create_app` を書いて `poetry run flask run --debug` でアプリを起動できるようにもなります。

![Flask のアプリが返した Not Found の画面](./screenshots/day04/not-found.png)

- [ ] Git を入れて `git --version` で版を表示する
- [ ] `git init -b main` で記録を始めて配布物を最初の commit（記録の 1 回分）にする
- [ ] `app/__init__.py` に `create_app` を書いて `flask routes` でアプリの持つ URL の一覧を見る
- [ ] `flask run --debug` でアプリを起動してブラウザで `Not Found` の画面を確かめてから 2 回目の commit をする

## なぜこれをやるのか

明日から毎日コードを書き足します。打ち間違いで動かなくなったら昨日の記録から変えたファイルを Git で調べます。そうすれば探す場所はその日に変えたファイルだけに絞れます。Git は「いつ・どのファイルを・どう変えたか」を記録する道具です。記録はこのパソコンの `redmine-clone` の中だけに残ります。インターネットには送られません。

Flask の命令は `app` フォルダの中の `create_app` という名前の関数を呼んでアプリを作ります。今日はその関数を書きます。URL を受け持って画面を返す関数は、まだ 1 つも登録しません。だからブラウザには `404` が返ります。Day 3 の `404` は「そのファイルが無い」でした。今日の `404` は「その URL を受け持つ関数が無い」です。この違いをアプリの側から確かめます。

### 新しく学ぶ概念

| 概念 | 読み方 | 役割 | 例え |
|------|--------|------|------|
| Git と commit | ギット・コミット | Git はファイルの変更を記録する道具。commit はその時点のファイル全部を 1 回分の記録として残す操作 | 部屋を片付けるたびに写真を撮ってアルバムに貼る。写真の横には日付と一言を書く |
| ルート | ルート | URL と、その URL を受け持つ関数の対応。Flask はこの一覧を見てどの関数を呼ぶかを決める | 学校の時間割。何時間目（URL）にどの先生（関数）が来るかが書いてある |
| create_app（アプリを作る関数） | クリエイト・アップ | アプリの本体を作って返す関数。Flask の命令はこの名前の関数を探して呼ぶ | カレーのレシピ。レシピどおりに作れば何度でも同じカレーができる |

## 実装ステップ一覧

| ステップ | 作業内容 | 所要時間 |
|---------|---------|---------|
| Step 1 | Git を入れて git --version で版を確かめる | 15分 |
| Step 2 | git init で記録を始め、最初の commit をする | 30分 |
| Step 3 | create_app を書いて flask routes と flask run で確かめる | 10分 |
| Step 4 | ブラウザで 404 を確かめ、2 回目の commit をする | 10分 |

**合計時間**: 約 65 分です。

表の分は手を動かす時間です。説明を読む時間とエラーを直す時間に 45 分ほどかかります。全部で約 110 分を見ておいてください。Step 1 の 15 分に Git のダウンロードを待つ時間は入っていません。回線が遅いと macOS では 10 分以上待つことがあります。

### Step 1: Git を入れて git --version で版を確かめる（15分）

Git を入れます。ターミナルから `git` 命令を呼べることも確かめます。Git は Python と同じくパソコンに 1 回入れれば全部のフォルダで使えます。

#### Windows に入れる

PowerShell で次の 1 行を打ちます。

```powershell
winget install --id Git.Git -e --source winget
```

`winget` は Windows に入っているアプリのインストール用の命令です。`--id Git.Git` で「Git for Windows」（Windows 用の Git）を指定しています。`-e` は名前が 1 文字も違わないものだけを選ぶ指定です。`--source winget` は探す先を `winget` の一覧だけにする指定です。`winget` は Microsoft Store の一覧も探せます。Git for Windows は `winget` の一覧にあります。だから探す先をそこだけにしています。途中で「このアプリに変更を加えることを許可しますか」と聞かれたら「はい」を選びます。初めて `winget` を使うときは `Do you agree to all the source agreements terms?` と利用条件への同意を聞かれることがあります。そのときは `Y` と打って Enter を押します。

`winget` が使えないときはブラウザで `https://git-scm.com/downloads/win` を開きます。`Click here to download` からインストーラーをダウンロードします。ダウンロードしたファイルをダブルクリックして起動します。どの画面も何も変えずに `Next` を押していきます。最後の画面では `Install` を押します。

入れ終わったら PowerShell をいったん閉じて開き直します。PATH（命令を探しに行くフォルダの一覧）は PowerShell を開いたときに読まれるからです。Day 3 の Poetry と同じです。VS Code の中のターミナルを使っているときはターミナルだけを開き直しても PATH が読み直されません。VS Code ごと閉じて開き直します。

#### macOS に入れる

ターミナルで次の 1 行を打ちます。

```bash
git --version
```

Git がまだ入っていないと「コマンドライン・デベロッパ・ツール」を入れるかを聞く画面が出ます。「インストール」を押します。使用許諾の画面では「同意する」を押します。コマンドライン・デベロッパ・ツールは Apple が配っている開発用の道具のまとまりです。Git はその中に入っています。

入れ終わったらもう一度 `git --version` を打ちます。

#### 版を確かめる

どちらの OS でも次の 1 行を打ちます。

```text
git --version
```

| OS | 表示の例 |
|----|----------|
| Windows | `git version 2.` で始まって `.windows.1` のような文字で終わる |
| macOS | `git version 2.` で始まって後ろに `(Apple Git-` で始まる括弧書きが付く |

`2.` の後ろの数字は入れた日によって変わります。この教材で使う `git init -b` は 2.28 以降の版で使えます。今日入れた版ならどれも 2.28 以降です。

#### 確認ポイント

- `git --version` が `git version 2.` で始まる 1 行を返す
- Windows では開き直した PowerShell で打っても同じ結果になる

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `The term 'git' is not recognized` を含む文（Windows） | Git を入れる前に開いた PowerShell を使っている | PowerShell を閉じて開き直す。VS Code のターミナルなら VS Code ごと閉じて開き直す。それでも出るときはインストーラーの方法で入れ直す |
| `The term 'winget' is not recognized` を含む文（Windows） | Windows に `winget` が入っていない | `https://git-scm.com/downloads/win` のインストーラーで入れる |
| `xcrun: error: invalid active developer path` で始まる文（macOS） | macOS を新しくしたときにコマンドライン・デベロッパ・ツールが外れた | `xcode-select --install` と打ち、出た画面で「インストール」を押す |
| `ソフトウェアは現在入手できないため` を含む画面（macOS） | インストールの画面が Apple のサーバーにつながらなかった | インターネットにつながっていることを確かめてから `git --version` を打ち直す |

### Step 2: git init で記録を始め、最初の commit をする（30分）

`redmine-clone` を Git が記録するフォルダにします。配布物を展開した直後の状態を 1 回目の記録として残します。何もコードを書いていない状態を残しておけば「配布物から何を足したか」を後で Git から調べられます。

#### 名前とメールアドレスを登録する

Git は記録のたびに「誰が記録したか」を一緒に残します。そのための名前とメールアドレスをこのパソコンに 1 回だけ登録します。`Taro Yamada` と `taro@example.com` は自分のものに変えて打ちます。

```text
git config --global user.name "Taro Yamada"
git config --global user.email "taro@example.com"
```

`--global` は「このパソコンの全部のフォルダで使う」という指定です。登録した名前とメールアドレスは記録の中に残ります。後の Day でアプリをインターネットに置くときは記録も一緒に送ります。普段のアドレスを人に見られたくないときはこの教材のために作った別のアドレスを登録します。

#### 記録を始める

`redmine-clone` に入ってから記録を始める命令を打ちます。

```text
cd ~/projects/redmine-clone
git init -b main
```

`Initialized empty Git repository in` で始まり、`redmine-clone/.git/` で終わる 1 行が出ます。途中の場所はパソコンによって違います。行の終わりが `projects/.git/` やホームフォルダの名前で終わっていたら、`redmine-clone` ではない場所で打っています。この Step のよくあるエラーの表で直します。

`git init` は `redmine-clone` の中に `.git` という隠れたフォルダを作ります。これが記録の置き場です。このフォルダを消すと記録も全部消えます。中身には触らずに置いておきます。Git が記録するフォルダをリポジトリ（記録の置き場を持つフォルダ）と呼びます。

記録は 1 本の列のように後ろへ足されていきます。Git はこの記録の列をブランチ（branch。英語で「枝」の意味）と呼びます。`-b main` はブランチに `main` という名前を付ける指定です。後の Day でアプリをインターネットに置く場面でこの名前を使います。

#### 今の状態を見る

```text
git status
```

`git status` は「前の記録から何が変わったか」を表示する命令です。1 行目の `On branch main` はいま `main` ブランチに記録している状態を表します。まだ 1 回も記録していないので全部のファイルが `Untracked files`（まだ記録に入れたことの無いファイル）に並びます。

```text
On branch main

No commits yet

Untracked files:
  (use "git add <file>..." to include in what will be committed)
	.editorconfig
	.env.example
	.flake8
	.gitignore
	START_HERE.txt
	app/
	mypy.ini
	poetry.lock
	poetry.toml
	pyproject.toml

nothing added to commit but untracked files present (use "git add" to track)
```

今の `redmine-clone` には Day 3 の `poetry install` が作った `.venv` フォルダがあります。`ls -a`（Windows は `ls -Force`）を打つと見えます。それなのに上の一覧には `.venv` が並んでいません。配布物の `.gitignore` に `.venv` の名前が書いてあるからです。

#### 配布の .gitignore を読む

`.gitignore` は「記録に入れないファイル」の一覧です。VS Code で開いて 22 行目から 29 行目を見ます。読むだけで打ちません。

```text
# Virtual Environment
.venv
venv/
ENV/

# Environment
*.env*
!.env.example
```

`#` で始まる行はメモです。Git は読み飛ばします。名前を書いた行に当てはまるファイルとフォルダは `git status` の一覧から外れます。記録にも入りません。

| 書き方 | 当てはまるもの | 記録に入れない理由 |
|--------|---------------|-------------------|
| `.venv` | Day 3 の部品置き場 | 中身は部品で `poetry install` を打てば同じものがいつでも作り直せる。数千のファイルがあるので記録が重くなる |
| `*.env*` | 名前に `.env` を含むファイル。`*` は「どんな文字が何文字来てもよい」の印 | 明日作る `.env` には秘密の設定を書く。記録に入れると記録を見た人に秘密が見える |
| `!.env.example` | `.env.example` だけ | 先頭の `!` は「上の行に当てはまってもこれは記録に入れる」の印。見本には秘密が無いので入れる |

2 行目には `__pycache__/` があります。読み込みを速くするために Python が作るファイルの写しです。Step 3 で `poetry run flask routes` を打つと `app` の中にできます。これも記録に入れません。

#### 記録に入れるものを選び、記録する

記録は 2 段階で行います。次の図は、矢印で手順の順番を示しています。

VS Code のプレビューでは、この図が `flowchart LR` で始まる文字のまま出ることがあります。この形の図は、PDF やブラウザで開くと箱と矢印の絵になります。文字のままでも、`-->` が矢印、`|git add|` が矢印に添える言葉、`["…"]` が箱の中の文字と読めます。

```mermaid
flowchart LR
    A["作業中のファイル<br>（redmine-clone の中）"] -->|git add| B["次の記録に入れるもの"]
    B -->|git commit| C["記録<br>（.git の中）"]
```

`git add` で「次の記録に入れるもの」を選びます。`git commit` で選んだものを 1 回分の記録にします。冒頭の表のアルバムの例えでは `git add` が貼る写真を選ぶ操作です。`git commit` は選んだ写真をアルバムに貼って日付と一言を書く操作です。

```text
git add .
git status
```

`git add .` の `.` は「今いるフォルダの中の全部」の意味です。`.gitignore` に書いたものは除かれます。続けて打った `git status` ではファイルが `Changes to be committed`（次の記録に入るもの）の下に `new file:` の印つきで並びます。

```text
git commit -m "配布物を展開した直後の状態"
git log --oneline
```

`-m` の後ろの `"…"` はこの記録に付ける一言です。何をした記録かを後で読んで分かるように書きます。`git log --oneline` は記録の一覧を 1 行ずつ表示する命令です。

![最初の commit と git log の結果](./screenshots/day04/git-first-commit.png)

`16 files changed` は 16 個のファイルを記録に入れたという意味です。`git log --oneline` の行の先頭にある 7 文字の英数字は記録ごとに付く番号です。番号は記録した時刻や名前から作られます。だから画像とは違う文字になります。

最後に `git status` をもう一度打つと `nothing to commit, working tree clean` と出ます。「前の記録から何も変わっていない」という意味です。

#### 確認ポイント

- `git log --oneline` に `配布物を展開した直後の状態` の 1 行が出る
- `git status` が `nothing to commit, working tree clean` を返す
- `git status` の一覧に `.venv` が一度も出てこない

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `Author identity unknown` で始まる文 | 名前とメールアドレスを登録していない | この Step の最初の 2 行を打ってから `git commit` を打ち直す |
| `Your name and email address were configured automatically` を含む文が `git commit` の後に出る（macOS） | 名前とメールアドレスを登録していない。macOS では警告だけで記録が通り、名前とメールアドレスが Mac の利用者名とホスト名から作られる | 誤った名前が記録に残る。`git config` の 2 行を打ってから `git commit --amend --reset-author` でさっきの記録を付け直す |
| `fatal: not a git repository` で始まる文 | `redmine-clone` の外で打った | `cd ~/projects/redmine-clone` で中に入ってから打ち直す |
| `git init` の 1 行が `redmine-clone/.git/` ではなく `projects/.git/` などで終わる。`git status` の一覧に `redmine-clone/` や関係の無いフォルダが並ぶ | `cd ~/projects/redmine-clone` を打たずに、別のフォルダで `git init` を打った | 1 行に出た場所の `.git` が、今作った間違いの記録の置き場。そのフォルダで `git status` を打ち、`No commits yet` が出ることを確かめる。出たら macOS は `rm -rf .git`、Windows は `Remove-Item -Recurse -Force .git` でその `.git` だけを消す。`No commits yet` が出ないときは前からある記録なので消さない。消したら `cd ~/projects/redmine-clone` で入り直し、`git init -b main` から打ち直す |
| `nothing added to commit but untracked files present` | `git add .` を打たずに `git commit` を打った | `git add .` を打ってから `git commit` を打ち直す |
| `unknown switch` を含む文 | 古い Git が入っていて `-b` を知らない | Step 1 の方法で Git を入れ直す。`git --version` が 2.28 以降の版になってから打ち直す |
| `LF will be replaced by CRLF` を含む `warning:` の行（Windows） | Windows 用の Git が改行の書き方の違いを知らせている | エラーではない。そのまま進めてよい |
| 画面が `~` の並ぶ見慣れない表示に変わる。文字を打っても入らない | `-m "…"` を付けずに `git commit` を打ったので、一言を書くための画面が開いた | Esc キーを押してから `:q!` と打って Enter を押す。`Aborting commit due to empty commit message.` と出て元の画面に戻る。`-m` を付けて打ち直す |

### Step 3: create_app を書いて flask routes と flask run で確かめる（10分）

アプリの本体を作る関数を書きます。Flask の命令（`flask run` など）は起動したフォルダで `wsgi.py` と `app.py` を順に探します。探すときは `.py` を外した `wsgi` と `app` の名前で Python のモジュールとして読み込みます。だから `app.py` が無くても `app` という名前のフォルダ（パッケージ）があれば読み込まれます。読み込めたらその中の `create_app` という名前の関数を呼びます。返ってきたものをアプリとして使います。Flask の命令が探す関数の名前は `create_app` と `make_app` の 2 つだけです。この教材では `create_app` を使います。

```mermaid
flowchart LR
    A["poetry run flask run"] --> B["app を読み込む<br>（app/__init__.py）"]
    B --> C["create_app() を呼ぶ"]
    C --> D["返ってきた app を<br>アプリとして起動する"]
```

#### app フォルダにパッケージの入口のファイルを作る

Day 2 で見たとおり、パッケージのフォルダには入口のファイルとして `__init__.py` を置くことができます。`import app` で `app` を読み込むと、Python は最初に `app/__init__.py` を実行します。Flask の命令が `create_app` を探すのもこのファイルです。だから `app` には `__init__.py` を作ります。

VS Code の左の一覧で `app` フォルダを右クリックして `New File...` を選んで `__init__.py` と打ちます。`init` の前と後ろに `_`（アンダースコア）を 2 つずつ付けます。

```text
redmine-clone/
├── app/
│   ├── __init__.py   ← 今日作る
│   ├── logging_config.py
│   ├── seed.py
│   ├── static/
│   └── templates/
└── pyproject.toml など
```

作ったファイルに次の 7 行を書きます。コードの 1 行目の `# filepath:` は書き込み先を示す印です。この行は打ちません。だから、あなたのファイルの 1 行目は `from flask import Flask, current_app` になります。

この教材で「ファイルの 3 行目」のように行の番号を書くときは、`# filepath:` の行を数えない、あなたのファイルの行番号です。VS Code の左端に出る番号と同じです。

```python
# filepath: app/__init__.py
from flask import Flask, current_app


def create_app(config_object=None, instance_path=None):
    app = Flask(__name__, instance_path=instance_path)

    return app
```

書いたら Ctrl+S（macOS は Command+S）で保存します。

`from flask import Flask` は Day 2 の `from math import floor` と同じ書き方です。Flask の部品集から `Flask` を取り出します。`Flask(...)` を呼ぶとアプリの本体が 1 つ作られます。アプリの本体は受け持つ URL の一覧（ルート）や設定を持っています。それを変数 `app` に入れて `return app` で呼び出した側に返します。呼び出した側は Flask の命令です。

`Flask(__name__, ...)` の `__name__` はこのファイル自身のモジュール名に置き換わる特別な変数です。このファイルでは `"app"` になります。Flask はこの名前から `app` フォルダの場所を知ります。そしてその中の `static` フォルダと `templates` フォルダを見つけます。

`config_object=None` と `instance_path=None` は Day 2 で見た既定値つきの引数です。Flask の命令は引数を渡さずに `create_app()` を呼びます。だから今日はどちらも `None` のままです。`instance_path` は `Flask(...)` にそのまま渡しています。instance フォルダ（データベースのファイルのように、このパソコンだけで使い、Git の記録に入れないファイルを置くフォルダ）の場所の指定です。`None` を渡すと Flask が決まった場所を使います。このアプリでは `redmine-clone` の中の `instance` です。フォルダを作って使い始めるのは Day 8 です。`config_object` は今日は使いません。明日、設定を受け取るために使います。

`current_app` も今日は使いません。後の Day でアプリを動かしている最中にログ（Day 3 で見た、ターミナルに 1 行ずつ出る知らせ）を書く関数が使う名前です。後の Day で同じ `from flask import` の行を書き直さずに済むよう今日のうちに最後の形で書いておきます。VS Code はまだ使っていない名前を薄い色で表示します。これはエラーではありません。

アプリを関数の中で作るのは設定の違うアプリを作り分けるためです。ファイルの先頭に `app = Flask(__name__)` と直接書いた場合を考えます。アプリは `import app` の時点で 1 つだけ作られ、設定もそのとき 1 通りに決まります。`create_app` の形なら呼ぶ側が `config_object` に設定を渡し、違う設定のアプリを別に作れます。

このアプリの完成形では動作を試すためのプログラムがこの引数を使います。データベースの置き場所だけを変えたアプリを作ります。そうすれば普段使うデータを試しの途中で消さずに済みます。アプリを作って返す関数をアプリケーションファクトリ（アプリを作る工場の役の関数）と呼びます。

#### flask routes で受け持つ URL の一覧を見る

`redmine-clone` の中で次の命令を打ちます。

```text
poetry run flask routes
```

```text
Endpoint  Methods  Rule
--------  -------  -----------------------
static    GET      /static/<path:filename>
```

`flask routes` はアプリが持っているルート（URL と関数の対応）を一覧にする命令です。Flask の命令は `create_app` を見つけて呼びました。アプリの本体を受け取れたので表が出ました。

| 列 | 意味 | この行の値 |
|----|------|-----------|
| Endpoint | URL を受け持つ関数に付いた名前 | `static` |
| Methods | 受け付ける頼み方 | `GET` |
| Rule | 受け持つ URL の形 | `/static/` で始まる URL。`<path:filename>` の部分にはファイルの名前が入る |

`static` のルートは `Flask(...)` が自動で足すものです。`app/static` の中のファイルを返します。一覧にはこの 1 行しかありません。`/` を受け持つルートはまだ無いということです。

#### flask run でアプリを起動する

```text
poetry run flask run --debug
```

```text
 * Debug mode: on
WARNING: This is a development server. Do not use it in a production deployment. Use a production WSGI server instead.
 * Running on http://127.0.0.1:5000
Press CTRL+C to quit
 * Restarting with stat
 * Debugger is active!
 * Debugger PIN: 228-101-973
```

`flask run` はアプリを Web サーバーとして起動する命令です。止めるまで動き続けてプロンプトは戻りません。Day 3 の Web サーバーと同じです。

| 行 | 意味 |
|----|------|
| `Debug mode: on` | `--debug` を付けたので開発用の動き方になっている |
| `WARNING: This is a development server.` | 手元で試すための Web サーバーという知らせ。インターネットに公開する用ではない。手元で使う分には問題ない |
| `Running on http://127.0.0.1:5000` | ブラウザで開く URL。ポート番号は `5000` |
| `Restarting with stat` | ファイルを保存し直すとアプリが自動で起動し直す |
| `Debugger PIN:` | エラーの画面で使う番号。パソコンと起動のたびに違う数字になる |

`--debug` を付けるとコードを保存し直すたびにアプリが自動で起動し直します。エラーが起きたときはどの行で何が起きたかをブラウザに詳しく表示します。毎回 Ctrl+C で止めて起動し直す手間が無くなります。だからこの教材では毎回 `--debug` を付けて起動します。

#### 確認ポイント

- `poetry run flask routes` の表に `static` の 1 行だけが出る
- `poetry run flask run --debug` を打つと `Running on http://127.0.0.1:5000` が出てプロンプトが戻らない

#### よくあるエラー

エラーの文は出力の最後の行に出ます。その前に `Usage:` で始まる 2 行や `Traceback` からの長い行が出ることがあります。どちらの場合も最後の行を表の左の列と比べます。Day 1 で Python のエラーを最後の行から読んだのと同じ読み方です。

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `Error: Could not locate a Flask application.` で始まる文 | `redmine-clone` の中の `app` などのフォルダに入ったまま打った | `cd ~/projects/redmine-clone` で `redmine-clone` の直下に戻ってから打ち直す。エラーの文が案内する `wsgi.py` や `app.py` は作らなくてよい |
| `Poetry could not find a pyproject.toml file in` で始まる文 | `redmine-clone` の外で打った | `cd ~/projects/redmine-clone` で中に入ってから打ち直す |
| `Error: Failed to find Flask application or factory in module 'app'.` で始まる文 | 関数名のつづりが `create_app` と違う。`return app` の行が無い。ファイル名が `__init__.py` と違う、のどれか | 上のコードと 1 文字ずつ見比べる。VS Code の左の一覧でファイル名の `_` が前後 2 つずつあるかも見る |
| `ImportError: cannot import name 'flask' from 'flask'` で始まる文 | `Flask` の `F` を小文字で打った | 1 行目を `from flask import Flask, current_app` に直す。`Did you mean: 'Flask'?` が正しい名前を示している |
| `Address already in use` と `Port 5000 is in use by another program.`（macOS・Linux） | 別のターミナルで `flask run` が動いている | そのターミナルで Ctrl+C を押して止める |
| `Port 5000 is in use by another program.` の前に `[WinError 10048]` の日本語の文が出る。またはエラーが出ずに 2 つ目の `flask run` も起動する（Windows） | 別のターミナルで `flask run` が動いている | どちらかのターミナルで Ctrl+C を押して止める。`flask run` は 1 つだけにする |
| 上の行の後に `On macOS, try searching for and disabling 'AirPlay Receiver'` が続く（macOS） | macOS の AirPlay レシーバー（画面を受け取る機能）が 5000 番を使っている | システム設定の「一般」→「AirDrop と Handoff」で「AirPlay レシーバー」をオフにしてから起動し直す |

### Step 4: ブラウザで 404 を確かめ、2 回目の commit をする（10分）

起動したアプリにブラウザから頼んで `404` が返る理由をアプリの側から確かめます。確かめたら今日書いた `app/__init__.py` を記録に残します。

#### ブラウザで開く

Step 3 の `flask run` は動かしたままにします。Chrome（か Edge）のアドレス欄に次の URL を打って Enter を押します。

```text
http://127.0.0.1:5000/
```

`Not Found` の見出しと、`The requested URL was not found on the server.` で始まる文が出ます。冒頭の「今日のゴール」の画像と同じ画面です。この画面はあなたが書いたものではありません。ルートが見つからないときに Flask が自分で作って返す画面です。開発者ツールの Network タブ（日本語の画面では「ネットワーク」）を開いて読み込み直してみましょう。Day 3 と同じく Status が `404` になっています。

ブラウザの頼みを受けてから返事を返すまでにアプリの中で起きていることを図にします。

```mermaid
sequenceDiagram
    participant B as ブラウザ
    participant F as Flask のアプリ
    B->>F: GET /
    F->>F: ルートの一覧から / を探す（static しか無い）
    F-->>B: 404 Not Found
```

Day 3 の Web サーバーはフォルダの中にファイルを探しました。Flask のアプリはルートの一覧の中に URL を探します。`/` を受け持つルートが一覧に無いので `404` を返しました。Day 6 でトップページのルートを足せば同じ URL で画面が出るようになります。

#### ターミナルのログを見る

`flask run` を動かしているターミナルに戻ります。

![flask routes と flask run の結果と、ブラウザから頼まれたときのログ](./screenshots/day04/flask-run.png)

画像の下の 2 行が、ブラウザから頼まれたときのログです。`"GET / HTTP/1.1" 404` は「`/` を `GET` で頼まれ、`404` を返した」という意味です。Day 3 のログと同じ形です。`"GET /favicon.ico HTTP/1.1" 404` は、タブに出す小さな絵をブラウザが自動で頼んだときのログです。その URL のルートもこのアプリには無いので `404` になります。画像は Linux のパソコンで採りました。時刻と `Debugger PIN` の数字はあなたの画面と違います。

確かめ終わったらターミナルで Ctrl+C を押してアプリを止めます。プロンプトが戻ります。

#### 2 回目の commit をする

```text
git status
```

```text
On branch main
Untracked files:
  (use "git add <file>..." to include in what will be committed)
	app/__init__.py

nothing added to commit but untracked files present (use "git add" to track)
```

前の記録から増えたのは `app/__init__.py` だけです。Step 3 で Python が作った `app/__pycache__` は `.gitignore` に書いてあるので並びません。Step 2 と同じ 2 段階で記録します。

```text
git add .
git commit -m "create_app でアプリを起動できるようにする"
git log --oneline
```

`git log --oneline` には記録が 2 行並びます。新しい記録が上です。

```text
8f38123 create_app でアプリを起動できるようにする
9a736e1 配布物を展開した直後の状態
```

行の先頭の 7 文字は例です。あなたの画面では違う文字になります。番号は記録を作った時刻からも計算されるので、同じ内容を記録しても作るたびに変わります。この教材の例の番号も、作者が記録を作った回によって違います。上の `9a736e1` と Step 2 の画像の `b265638` は、どちらも「配布物を展開した直後の状態」の記録を別の回に作ったときの番号です。番号が教材と合わなくても、一言が同じなら正しく記録できています。

この教材では、1 日の終わりに毎日この 2 段階で記録します。明日のコードで動かなくなったら `git status` を打ちます。今日の記録から変えたファイルが分かります。

#### 確認ポイント

- `http://127.0.0.1:5000/` で `Not Found` の画面が出て、Network タブの Status が `404` になる
- `flask run` のターミナルに `"GET / HTTP/1.1" 404` のログがある
- `git log --oneline` に記録が 2 行並び、`git status` が `nothing to commit, working tree clean` を返す

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| ブラウザに「このサイトにアクセスできません」と出る | `flask run` が動いていない。Ctrl+C で止めた後に開いた | `poetry run flask run --debug` で起動し直す。`Running on` の行が出てから開く |
| `Directory listing for /` の画面が出る | Day 3 の Web サーバーの URL（`8000`）を開いた | URL の番号を `5000` にする |
| `git status` に `app/__pycache__/` が並ぶ | `.gitignore` の `__pycache__/` の行が消えたか、書き換わった | VS Code で `.gitignore` を開いて 2 行目を `__pycache__/` に直して保存する。`git status` を打ち直すと並ばなくなる |
| `git log --oneline` に 1 行しか出ない | `git commit` の前に `git add .` を打たなかった | `git add .` を打ってから `git commit` を打ち直す |

## 今日手に入れたもの

Git を入れて `redmine-clone` をリポジトリにしました。配布物を展開した直後の状態と、`create_app` を書いた後の状態の 2 回分が記録に残っています。

`app/__init__.py` に `create_app` を書いて `flask routes` でアプリのルートの一覧を見ました。`flask run --debug` で起動したアプリはルートの無い `/` に `404` を返しました。

## 今日学んだ用語

| 用語 | 意味 |
|------|------|
| Git | ファイルの変更を記録する道具 |
| リポジトリ | Git が記録するフォルダ。記録は中の `.git` に入る |
| commit | その時点のファイルを 1 回分の記録として残す操作。`git commit -m "一言"` で行う |
| `git add` | 次の記録に入れるファイルを選ぶ命令 |
| `.gitignore` | 記録に入れないファイルの一覧 |
| ルート | URL と、その URL を受け持つ関数の対応 |
| アプリケーションファクトリ | アプリの本体を作って返す関数。このアプリでは `create_app` |
| `flask run --debug` | アプリを開発用の動き方で起動する命令。保存し直すと自動で起動し直す |

## 理解チェック

今日打った命令と出た画面を思い出しながら答えてみてください。答えは各問のすぐ下にあります。

**Q1. `create_app` の名前を `make_application` に変えて `poetry run flask run --debug` を打つとどうなりますか。**

A. `Error: Failed to find Flask application or factory in module 'app'.` で始まる文が出ます。アプリは起動しません。Flask の命令が `app` の中で探す関数の名前は `create_app` と `make_app` だけです。`make_application` はどちらでもないので見つけられません。

**Q2. `git add .` を打っても `.venv` が記録に入らないのはなぜですか。**

A. 配布物の `.gitignore` に `.venv` が書いてあるためです。`.venv` の中身は `poetry install` でいつでも作り直せる部品です。だから記録に入れる必要がありません。

**Q3. 今日の `404` と Day 3 の `404` はどちらも「見つからない」の返事です。それぞれ何が見つからなかったのかを答えてください。**

A. Day 3 は Web サーバーが頼まれた名前のファイルをフォルダの中に見つけられませんでした。今日はアプリが `/` を受け持つ関数をルートの一覧の中に見つけられませんでした。

## 次回予告

明日の Day 5 ではアプリの設定を書くファイルを作ります。

秘密の設定は今日 `.gitignore` で見た `.env` というファイルへ分けて書きます。そのファイルは記録から外します。

---

## 次に読むもの

- 前の日: [Day 3](./day03_Poetryで部品を入れHTTPとHTMLを見る.md)
- 次の日: [Day 5](./day05_設定をconfig.pyとenvファイルに分ける.md)
- 最初の日: [Day 1](./day01_ターミナルを開きPythonを入れて値と変数を試す.md)

<!-- textlint-disable ja-technical-writing/ja-no-mixed-period, ja-technical-writing/no-doubled-conjunction, ja-technical-writing/no-exclamation-question-mark -->

---

## 奥付

| | |
|---|---|
| タイトル | Day 4: Git で記録を始め、create_app でアプリを起動する |
| 著者 | 磯貝光佑 |
| 版 | 第1版（2026年10月31日） |

© 2026 磯貝光佑

本書は購入者個人の利用に限ります。本書に掲載されたコードの写経、および自分のプロジェクトへの転用・改変は自由です。本書（PDF・Markdown）および付属コードの再配布・転売・第三者との共有は、形態を問わず禁止します。

<!-- textlint-enable ja-technical-writing/ja-no-mixed-period, ja-technical-writing/no-doubled-conjunction, ja-technical-writing/no-exclamation-question-mark -->
