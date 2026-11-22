# Day 30: 祝賀と総まとめ

Day 29 でナビにレポートと検索が並びました。これで作る機能はすべてそろいました。Day 1 の時点のパソコンには Python も入っていませんでした。今はそこでログインしてプロジェクトとタスクを管理するアプリが動いています。本番の URL を知っている人なら誰でも同じアプリを開けます。

30 日目の今日は新しい機能を足しません。作ったものを画面とコードの両方から見直します。本番では最初から最後まで通して使ってみます。アプリの色を自分の好きな色に着せ替えます。最後はこの先で何を学ぶかを 1 つ選びます。

## 今日のゴール

今日の終わりには、どの画面がどのファイルから出ているかを URL の一覧とフォルダの並びから説明できるようになります。本番の URL では登録からログアウトまでの操作を通して確かめます。次に学ぶことも 1 つ決まります。

- [ ] `flask routes` でアプリの URL を全部出して Blueprint ごとに数える
- [ ] フォルダの並びを見て、1 つの URL を開いてから画面が返るまでに通るファイルを順にたどる
- [ ] `git log --oneline` で Day 4 からの記録を見る
- [ ] 本番の URL でプロジェクトとタスクを作って完了にしてからダッシュボードとレポートで数を見る
- [ ] `tokens.css` の CSS の変数を書き換えて、全部の画面の色をまとめて変える
- [ ] 次に学ぶことを 1 つ選んでこのアプリで最初に試すことを決める

## なぜこれをやるのか

29 日間は毎日 1 つの機能を作ってきました。1 日ずつ見れば毎日新しいファイルや書き方が出てきたはずです。並べて見直すと分かることがあります。どの機能も同じ 5 種類のコードの組み合わせでできています。モデル・フォーム・ビュー関数・テンプレート・Blueprint の登録の 5 つです。

この組み合わせが見えると教材に無い機能も自分で足せるようになります。5 種類のコードを置く場所と足す順番が決まっているからです。今日は Step 1 で置く場所を確かめ、Step 4 で足す順番を並べ直します。

Step 2 では本番を通して使います。手元と本番ではアプリを動かすサーバー・データベース・Poetry で入れた部品が違うからです。手元で動いた機能が本番でも動くかは本番で開くまで分かりません。

### 新しく学ぶ概念

新しく学ぶ概念は 1 つです。機能は足しません。

| 概念 | 一言で言うと |
|------|------|
| CSS の変数 | `:root` に `--名前: 値;` で色などの値を置き、`var(--名前)` で読み出す書き方。値を 1 か所変えると、読み出している全部の場所が変わる |

ほかに今日使う命令と画面は、どれも Day 29 までに使ったものです。

| 今日使うもの | 初めて使った日 |
|------|------|
| `poetry run flask routes` | Day 4（ルートの一覧を見る） |
| `git log --oneline` | Day 4（記録の一覧を見る） |
| `poetry run flask shell` | Day 9（アプリを読み込んだ対話モード） |
| 本番の URL（`https://` から始まり `.onrender.com` で終わるもの） | Day 24（Render への公開） |

## 実装ステップ一覧

| ステップ | 作業内容 | 所要時間 |
|---------|---------|---------|
| Step 1 | 30日で作ったものを画面とコードで振り返る | 40分 |
| Step 2 | 本番の URL で通しの操作を確かめる | 30分 |
| Step 3 | CSS の変数で自分の色に着せ替える | 24分 |
| Step 4 | 次に学ぶことを選ぶ | 20分 |

**合計時間**: 約 114 分です。

今日はコードを写しません。Step 3 で書き換えるのは、配布の `tokens.css` の 4 行の色の値だけです。表の時間は命令を打って出力を読む時間と、ブラウザで画面を開く時間です。Render の自動デプロイを待つ時間は入れていません。Step 3 の色を本番にも出したいときだけ push します。

### Step 1: 30日で作ったものを画面とコードで振り返る（40分）

アプリの URL・ファイル・記録の 3 つを順に出して、29 日分を 2 つの表にまとめます。1 つは Blueprint ごとに URL の数とファイルを並べた表、もう 1 つは画面の部分ごとに出しているファイルを並べた表です。この 2 つの表があると、次に機能を足すときにどのファイルを開けばよいかを自分で決められます。

#### URL を全部出す

`redmine-clone` の中で次の命令を打ちます。`flask routes` はアプリが受け付ける URL と、その URL を受け持つビュー関数の一覧を出す命令です。Day 4 ではこの命令で `/` のルートがまだ無いことを確かめました。

```text
poetry run flask routes
```

出力は 44 行あります。前半は次のとおりです。

```text
Endpoint                   Methods    Rule
-------------------------  ---------  --------------------------------------------------------
comment.add_comment        POST       /comments/add
comment.delete_comment     POST       /comments/<int:comment_id>/delete
comment.edit_comment       GET, POST  /comments/<int:comment_id>/edit
dashboard.index            GET        /dashboard/
main.health                GET        /health
main.index                 GET        /
project.add_member         POST       /projects/<int:project_id>/members/add/
project.create             GET, POST  /projects/create/
project.delete             POST       /projects/<int:project_id>/delete/
project.detail             GET        /projects/<int:project_id>/
project.detail             GET        /projects/<int:project_id>
project.edit               GET, POST  /projects/<int:project_id>/edit/
project.list_projects      GET        /projects/
project.members            GET        /projects/<int:project_id>/members/
project.remove_member      POST       /projects/<int:project_id>/members/<int:user_id>/remove/
report.index               GET        /report/
report.weekly_report       GET        /report/weekly
search.index               GET        /search/
static                     GET        /static/<path:filename>
```

後半は次のとおりです。

```text
task.bulk_complete         POST       /tasks/bulk-complete
task.create                GET, POST  /tasks/create/
task.delete                POST       /tasks/<int:task_id>/delete/
task.detail                GET        /tasks/<int:task_id>/
task.edit                  GET, POST  /tasks/<int:task_id>/edit/
task.list_tasks            GET        /tasks/
task.my_tasks              GET        /tasks/my_tasks/
task.quick_time_add        POST       /tasks/<int:task_id>/quick-time
task.start_task            POST       /tasks/<int:task_id>/start
task.stop_task             POST       /tasks/<int:task_id>/stop
task.time_tracking         GET, POST  /tasks/<int:task_id>/time-tracking
task.toggle_task_complete  POST       /tasks/<int:task_id>/toggle-complete
user.change_password       GET, POST  /user/change_password
user.change_password       GET, POST  /change_password
user.edit_profile          GET, POST  /profile/edit
user.edit_user             GET, POST  /users/<int:user_id>/edit
user.edit_user             GET, POST  /user/<int:user_id>/edit
user.list_users            GET        /users
user.login                 GET, POST  /login
user.logout                GET, POST  /logout
user.profile               GET        /profile
user.register              GET, POST  /register
user.view_user             GET        /user/<int:user_id>
```

1 列目の `Endpoint` は `url_for` に渡す名前です。`.` の左が Blueprint の名前で、右がビュー関数の名前です。2 列目は受け付ける HTTP の種類で、3 列目がブラウザのアドレスバーに出る URL です。`<int:task_id>` の部分には `4` のような番号が入ります。

1 列目の `.` の左で数えると行は次のように分かれます。`static` は Flask が最初から持っている行です。`app/static` に置いた `favicon.ico` のようなファイルを返します。下の表では `static` の 1 行を除いています。

| Blueprint | 行の数 | ファイル | 作った日 |
|------|------|------|------|
| `main` | 2 | `app/routes/main.py` | Day 6（トップ）・Day 28（`/health`） |
| `user` | 11 | `app/routes/user.py` | Day 12・13・25 |
| `project` | 9 | `app/routes/project.py` | Day 17・18・22 |
| `task` | 12 | `app/routes/task.py` | Day 19・20・21・26 |
| `comment` | 3 | `app/routes/comment.py` | Day 24 |
| `search` | 1 | `app/routes/search.py` | Day 27 |
| `dashboard` | 1 | `app/routes/dashboard.py` | Day 28 |
| `report` | 2 | `app/routes/report.py` | Day 29 |

`static` を除いて合わせて 41 行です。同じ名前が 2 行あるのは `project.detail`・`user.change_password`・`user.edit_user` の 3 つです。どれも 1 つのビュー関数に `route` を 2 つ重ねて URL を 2 つ付けています。`project.detail` の 2 行は最後の `/` の有無だけが違います。どちらの URL で開いても同じ画面が出ます。残りの 2 つは `/change_password` と `/user/change_password` のようにパスそのものが違います。

#### フォルダの並びを見る

VS Code の左の一覧で `app` を開きます。29 日分の主なファイルは次の並びで入っています。読むだけで新しく作るファイルはありません。

```text
redmine-clone/
├── app/
│   ├── __init__.py       ← create_app。Day 4 から毎日少しずつ育った
│   ├── logging_config.py ← ログの出し方の設定
│   ├── seed.py           ← 試しのデータを入れる関数
│   ├── models/           ← 表の形（User・Project・Task・Comment）
│   ├── forms/            ← 入力欄と入力のチェック
│   ├── routes/           ← Blueprint ごとのビュー関数
│   ├── templates/        ← 画面の HTML（base.html を継承する）
│   ├── static/           ← favicon.ico（ブラウザのタブに出る小さな絵）
│   └── core/             ← エラーページ・入力の例外・ダッシュボードの集計
├── migrations/           ← flask db migrate が作った、表の変更の記録
├── config.py             ← Day 5 の Config
├── gunicorn.conf.py      ← 本番でアプリを動かすサーバーの設定
├── render.yaml           ← Render に渡す、本番の作り方と起動のしかた
└── pyproject.toml など
```

`models`・`forms`・`routes`・`templates` の 4 つは、どの機能でも中身の役目が同じです。タスクの機能なら `models/task.py`・`forms/task.py`・`routes/task.py`・`templates/task/` の 4 か所にあります。コメントの機能も `comment` の名前で同じ 4 か所にそろっています。ファイルの名前を機能の名前（ドメイン名）にそろえてきたので、探す場所が名前から決まります。ここでのドメイン名は、アプリが扱う物（タスク・コメント・プロジェクトなど）の名前のことです。本番の URL の `.onrender.com` のようなインターネットの住所の名前も「ドメイン名」と呼びますが、それとは別の意味です。

#### 1 つの URL を最後までたどる

URL の一覧とフォルダの並びをつなげます。例としてタスクの詳細画面 `/tasks/4/` を開いたときに通るファイルを順にたどります。

```mermaid
flowchart LR
    A["ブラウザ<br>GET /tasks/4/"] --> B["create_app が登録した<br>task_bp（url_prefix /tasks）"]
    B --> C["routes/task.py の<br>detail(task_id=4)"]
    C -->|"db.get_or_404"| D[("データベース<br>task の表")]
    D -->|"Task のオブジェクト"| C
    C -->|"render_template"| E["templates/task/detail.html<br>（base.html を継承）"]
    E -->|"HTML"| A
```

図の C にあたるビュー関数を `app/routes/task.py` で開いて読みます。VS Code で `Ctrl+F`（macOS は `Cmd+F`）を押して `def detail` を探すと見つかります。自分で写してきたファイルの中に次のブロックと同じ関数があります。今日は読むだけで打ちません。

```text
@task_bp.route("/<int:task_id>/")
@login_required
def detail(task_id):
    # タスクを取得
    task = db.get_or_404(Task, task_id)

    # ユーザーがこのタスクにアクセス可能かチェック
    if not _can_access_task(task):
        abort(403)

    # タスクのコメントを取得（古い順） - 簡単なリスト処理
    comments = []
    if hasattr(task, "comments"):
        comments = sorted(task.comments, key=lambda x: x.created_at)

    return render_template(
        "task/detail.html",
        task=task,
        comments=comments,
        can_edit=_can_edit_task(task),
        can_delete=_can_delete_task(task),
    )
```

22 行の中に、別々の日に覚えた書き方が並んでいます。

| 行 | していること | 覚えた日 |
|------|------|------|
| `@task_bp.route("/<int:task_id>/")` | URL の番号を `task_id` として受け取る | Day 6（Blueprint） |
| `@login_required` | ログインしていなければログイン画面へ送る | Day 13 |
| `db.get_or_404(Task, task_id)` | 番号の行を取り出す。無ければ 404 の画面にする | Day 7・Day 9 |
| `abort(403)` | 見てよい人でなければ 403 の画面にする | Day 7・Day 17 |
| `render_template("task/detail.html", …)` | テンプレートに値を渡して HTML を作る | Day 6 |

ほかのビュー関数も骨組みはこの形です。上で URL と権限を決め、真ん中でデータベースから取り出すか保存し、最後に `render_template` か `redirect` で返します。Day 28 のダッシュボードはこの「真ん中」を `dashboard_service.py` に分けました。それでも上と最後の形は変わっていません。

#### 画面で確かめる

手元のアプリを起動して、上の Blueprint の表とフォルダの並びが画面と合っているかを見ます。画面を開いたら、下の 2 つ目の表（画面の部分ごとのファイル）と見比べます。

```text
poetry run flask run --debug
```

`http://127.0.0.1:5000/` を開き、ナビの右端が `はなこ` になっていることを確かめます。Day 29 の最後のままなら、もうはなこでログインしています。「ログイン」が出ていたら、はなこ（`hanako@example.com`）でログインします。ナビの「プロジェクト」から、タスクのあるプロジェクトを 1 つ開きます。

![プロジェクト「社内報」の詳細画面。上にメンバー・編集・削除のボタン、中ほどに総タスク 4 件と 25.0% の緑の帯、下にタスク 4 件の表](./screenshots/day30/project-detail.png)

この 1 枚にも作った日の違う部分が集まっています。

| 画面の部分 | 出しているファイル | 作った日 |
|------|------|------|
| 上の白いナビのリンク | `templates/base.html` | Day 10 から Day 29 まで少しずつ足した |
| プロジェクトの名前の見出し（画像では「社内報」）と「進行中」の札 | `templates/project/detail.html` | Day 17 |
| メンバー・編集・削除のボタン | `templates/project/detail.html` | Day 22 |
| タスクの表 | `templates/task/_table.html` | Day 21（`_table.html` に分けた）・Day 22（ここに置いた） |
| 総作業時間 `1:30` の書き方 | `format_time` のフィルター（`app/__init__.py`） | Day 17 |

表の中のタスクの名前を押すと詳細画面が開きます。アドレスバーの URL が `/tasks/` と番号の形になっていることを確かめます。さっきたどった `detail` の関数が返した画面です。

![タスク「表紙の写真を選ぶ」の詳細画面。見出しの横は進行中の札、右上は編集・完了にする・削除のボタン、左の中ほどは開始・+30分などのボタン、右の欄に作業時間 1:30、下は hanako と taro のコメント](./screenshots/day30/task-detail.png)

`detail` の関数が `render_template` に渡したのは `task`・`comments`・`can_edit`・`can_delete` の 4 つでした。作業時間のボタンが出ているのは `can_edit` が `True` だからです。コメントが古い順に並ぶのは `sorted` で並べ替えたからです。画面のどの部分も関数の最後の `return render_template(…)` で渡した値から作られています。確かめたら Ctrl+C で止めます。

#### 記録を見る

最後に Git の記録を出します。

```text
git log --oneline
```

1 行が 1 回の commit で、上ほど新しい commit です。一覧の最後の行は Day 4 で最初に記録した「配布物を展開した直後の状態」です。行の先頭の 7 文字は人によって違います。

行が画面に収まらないと最後の行に `:` が出て止まります。これはページャー（長い出力を 1 画面ずつ見せる仕組み）が動いている印です。スペースキーで次の画面へ進みます。`q` を押すと終わってターミナルに戻ります。

#### 確認ポイント

- `poetry run flask routes` の出力の最後の行が `user.view_user` で始まる
- `static` を除いた行を 1 列目の `.` の左で数えると表のとおり 41 行に分かれる
- プロジェクトの詳細画面からタスクを開くと URL が `/tasks/` と番号の形になる
- `git log --oneline` の一覧の最後の行に「配布物を展開した直後の状態」がある

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `Error: Could not locate a Flask application.` | `redmine-clone` の外で打った | `cd ~/projects/redmine-clone` で中に入ってから打ち直す |
| `flask routes` に `user.` で始まる行が 1 行も無い | Day 12 の Step 3 の `app.register_blueprint(user_bp)` が抜けている | Day 12 の Step 3 の `create_app` のブロックを見直す |
| `flask routes` のほかの Blueprint の行が上の一覧より少ない | どこかの Day の Blueprint の登録が抜けている | 少ない Blueprint の名前を上の表で探す。その Day の「`… を登録する`」の Step を見直す |
| `git log` の後にターミナルへ戻れない | ページャーが動いたまま | `q` を押す |
| `fatal: not a git repository` | `redmine-clone` の外で打った | `cd ~/projects/redmine-clone` で中に入ってから打ち直す |

### Step 2: 本番の URL で通しの操作を確かめる（30分）

Day 24 で本番に載せられず、「本番に載せられないときの進め方」で手元に切り替えた人は、この Step 2 を丸ごと飛ばして Step 3 へ進みます。

本番で、登録からログアウトまでを 1 回通して使います。Day 24 からは機能を足すたびに、その機能の画面だけを本番で開いてきました。機能どうしをつなげて使うのは今日が初めてです。

#### 手元と本番で違うもの

手元と本番で違うのは次の 8 つです。

| 項目 | 手元 | 本番（Render） | 決めている場所 |
|------|------|------|------|
| アプリを動かすサーバー | `flask run --debug` | gunicorn（`gunicorn -c gunicorn.conf.py`） | `render.yaml` の `startCommand` |
| データベース | SQLite（`instance/site.db`） | PostgreSQL | 環境変数 `DATABASE_URL` |
| `DATABASE_URL` の頭の部分 | `sqlite:///` | `postgres://` か `postgresql://` | `app/__init__.py` の `_postgres_url` が `postgresql+psycopg://` に書き換える |
| 部品を入れる先 | `redmine-clone/.venv` | Render が起動に使う Python の環境 | `poetry.toml` と、本番の `POETRY_VIRTUALENVS_CREATE=false` |
| 入れる部品 | pytest などの開発用も入る | `--only main` で動かすのに要る部品だけ | `render.yaml` の `buildCommand` |
| Poetry の版 | 自分で入れた版 | `POETRY_VERSION` の 2.5.1 | `render.yaml` の `envVars` |
| `SECRET_KEY` | `.env` に書いた値 | Render が作った乱数（`generateValue`） | `render.yaml` の `envVars` |
| ログインの Cookie | `http://` でも送る | `https://` のときだけ送る | `app/__init__.py` の `SESSION_COOKIE_SECURE = not app.debug` |

1 行目・3 行目・4 行目・8 行目の処理は手元では一度も動きません。中でも 3 行目と 4 行目は画面を見ても分からないので説明します。

手元の `sqlite:///` の URL は `_postgres_url` を通りません。本番の URL は書き換えないと動きません。`postgres://` のままだと SQLAlchemy がその名前のデータベースの種類を知らないためエラーになります。`postgresql://` のままだと入れていない psycopg2 というドライバ（Python とデータベースの間で通訳をする部品）を探してエラーになります。

手元の `poetry.toml` は部品を `.venv` に入れる設定です。本番でも `.venv` に入れると Render が起動に使う Python と部品の置き場が食い違うおそれがあります。本番の環境変数 `POETRY_VIRTUALENVS_CREATE=false` は `poetry.toml` より優先されます。それで本番では `.venv` を作りません。起動に使う Python の環境へ部品を直接入れます。

この 4 つの処理は本番で開かないと試されません。手元で全部の画面が開けても本番の確かめは省けません。

#### 本番を開く

公開のときに開いた本番の URL を開きます。URL を忘れたときは Render のダッシュボードでサービス名の `redmine-clone` を開きます。上に `https://` から始まる URL が出ます。

最初に URL の最後に `/health` を足して開きます。

```text
{"status":"ok"}
```

この 1 行が出れば本番のアプリが起動していて PostgreSQL にもつながっています。Day 28 で作った `/health` の URL です。読み込みが 1 分ほど続くときや別の 1 行が出たときは、この Step の「よくあるエラー」の表を見ます。

```mermaid
flowchart LR
    A["Render の起動"] --> B["flask db upgrade<br>（表を最新にする）"]
    B --> C["gunicorn が<br>create_app() を呼ぶ"]
    C --> D["DATABASE_URL を<br>postgresql+psycopg:// に書き換え"]
    D --> E["GET /health<br>SELECT 1"]
    E -->|"200 {status: ok}"| F["通しの操作を始める"]
```

#### 通しで操作する

ナビの「ログイン」から本番に登録したユーザーでログインします。本番にまだユーザーがいなければナビの「登録」から作ります。作ったユーザーでログインします。本番のデータベースは手元の `instance/site.db` とは別のものです。だから手元のユーザーでは本番にログインできません。

ログインしたら次の表を上から順に操作します。その行の機能が本番で動いている印は右の列のお知らせや表示です。プロジェクトとタスクの名前は自由です。例として「引っ越しの準備」と「段ボールを 20 箱もらう」を使います。

| 順 | 操作 | 出るもの | 作った日 |
|------|------|------|------|
| 1 | ナビの「プロジェクト」→「新規プロジェクト」→ 名前を入れて「保存」 | 「プロジェクトが作成されました。」 | Day 18 |
| 2 | 作ったプロジェクトの詳細で「新規タスク」→ タイトルを入れる → プロジェクトと担当者（自分）を選ぶ →「保存」 | 「タスクが作成されました。」 | Day 19 |
| 3 | タスクの詳細の下でコメントを入れて「コメント投稿」 | `💬 コメントを投稿しました！` | Day 24 |
| 4 | 作業時間の欄の「+30分」 | 「30分の作業時間を記録しました」と、作業時間の `0:30` | Day 26 |
| 5 | 上の「完了にする」 | 「タスクを完了にしました」と、見出しの横の「完了」の札 | Day 20 |
| 6 | ナビの「ダッシュボード」 | 「完了タスク」のカードの数が 1 増えている | Day 28 |
| 7 | ナビの「レポート」 | 「作業レポート」の見出しと完了率 | Day 29 |
| 8 | ナビの検索欄にタスクの名前の一部を入れて Enter | 「件見つかりました」の行と、作ったタスクの行 | Day 27 |
| 9 | ナビの「ログアウト」 | 「ログアウトしました。」 | Day 13 |
| 10 | アドレスバーの URL の最後を `/dashboard/` にして開く | ログイン画面と「このページにアクセスするにはログインが必要です。」 | Day 13 |

5 番まで進むとタスクの詳細は次の形になります。

![本番と同じ gunicorn と PostgreSQL で動かしたタスクの詳細。上に緑の「タスクを完了にしました」、見出しの横に完了の札、作業時間 0:30、sakura のコメント「近所のスーパーに聞いてみる」](./screenshots/day30/prod-task.png)

本番の URL で表と違うものが出たら、次の「よくあるエラー」の表で探します。

6 番と 7 番の数は人によって違います。前の Day までに本番で作ったタスクも一緒に数えるからです。6 番は 5 番の前と後で「完了タスク」が 1 つ増えていれば正しく動いています。

10 番はログアウトで Cookie の中のログインの記録が消えたことを確かめています。10 番で画面が開いてしまうならログインの記録が本番で消えていません。

#### 確認ポイント

- 本番の `/health` が `{"status":"ok"}` を返す
- 表の 1 番から 10 番まで右の列のお知らせや表示が出る
- ログアウトした後に `/dashboard/` を開くとログイン画面へ送られる

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| 本番の URL を開くと読み込みが 1 分ほど続く | Render の無料の Web サービスは、しばらく誰も開かないと止まる。止まっていたサービスが動き出すのを待っている | そのまま待つ。動き出すと画面が出る |
| `/health` で `{"status":"error","database":"unavailable"}` が出る | アプリは起動したが PostgreSQL につながらない。Render の無料のデータベースには使える期限がある | Render のダッシュボードでデータベースの `redmine-db` を開いて状態を見る。期限切れの表示が無ければ数分おいて `/health` を開き直す。期限が切れていたら本番では続けられない。表の操作は手元の `poetry run flask run --debug` で通す |
| 正しいパスワードでログインしても、ログイン画面に戻される | アドレスバーの URL が `http://` で始まっている。本番の Cookie は `https://` のときしか送られない | URL の頭を `https://` に打ち直して開く |
| 「メールアドレスまたはパスワードが正しくありません。」 | 手元にだけ登録したユーザーで本番にログインした | ナビの「登録」から本番にユーザーを作る |
| 2 番で「保存」を押すと同じ画面に戻り、プロジェクトの欄の下に `This field is required.` | プロジェクトを選んでいない | プロジェクトの欄で 1 番で作ったプロジェクトを選んでから「保存」 |
| 「タスクを作成するプロジェクトがありません。」 | 1 番の前に、ナビの「タスク」の一覧の右上にある「新しいタスク」を開いた | 1 番でプロジェクトを作ってから開き直す |
| ナビに「ユーザー」が出ない | 本番のユーザーは管理者ではない。手元で管理者にしたのは手元のデータベースの中だけ | このままで正しい。今日の表の操作に管理者は要らない |
| `500 問題が発生しました` の画面 | 本番のアプリの中でエラーが起きた | Render のダッシュボードでサービスのログを開いて `Traceback` の最後の行を読む。同じ操作を手元の `poetry run flask run --debug` でもして同じエラーが出るかを見る |

### Step 3: CSS の変数で自分の色に着せ替える（24分）

アプリの赤い色を、自分の好きな色に変えます。29 日間で作った画面の主なボタン・ロゴの印・ナビの今いる項目・リンクは、同じ色の名前を使っています。その名前の値を 1 か所変えると、全部の画面のこれらの色がまとめて変わります。状態の札（未対応・進行中・完了）と進み具合の緑の帯は意味を表す色なので、別の名前を使っていて変わりません。最後の日に、この「1 か所を変えると全体が変わる」作りを自分の手で確かめます。

#### CSS の変数を読む

VS Code で `app/static/tokens.css` を開きます。Day 3 で読んだ `base.html` の 9 行目が読み込んでいる、配布の CSS です。20 行目から 23 行目に次の 4 行があります。

```css
  --rc-accent: #dc2626;
  --rc-accent-hover: #b91c1c;
  --rc-accent-soft: #fef2f2;
  --rc-accent-border: #fecaca;
```

`--` で始まる名前が CSS の変数です。Python の変数と同じで、名前に値を入れておき、別の場所で名前を書いて値を取り出します。値の `#dc2626` は色の書き方で、`#` の後ろの 6 文字が赤・緑・青の強さを 2 文字ずつ表します。

| 変数 | 使われる場所 |
|------|------|
| `--rc-accent` | 「保存」「新しいタスク」などの塗りのボタン、ロゴの四角い印と ` Clone` の文字、キーボードで選んでいる場所を示す輪 |
| `--rc-accent-hover` | リンクの文字、ナビの今いる項目の文字、マウスを乗せたときのボタン（少し濃い色） |
| `--rc-accent-soft` | ナビの今いる項目の下地、ログイン画面の背景のぼかし（薄い色） |
| `--rc-accent-border` | 「削除」のような枠だけの赤いボタンの枠 |

値を読み出す側は `var(--rc-accent)` と書きます。同じファイルの 317 行目の `.btn-primary` の中には `--bs-btn-bg: var(--rc-accent);` があります。`--bs-btn-bg` は Bootstrap がボタンの背景に使う変数の名前で、ここで `--rc-accent` の値を渡しています。「保存」のボタンの背景は、この行が `--rc-accent` の値を読んで塗っています。`var(--rc-accent)` はファイルの中に 25 か所あります。

```mermaid
flowchart LR
    V[":root の<br>--rc-accent: #dc2626"] --> B["ボタン<br>var(--rc-accent)"]
    V --> L["ロゴの Clone<br>var(--rc-accent)"]
    V --> P["キーボードで選んでいる<br>場所の輪 var(--rc-accent)"]
```

4 行の上の `:root {` は「ページ全体で使う変数をここに置く」という印です。`:root` に置いた変数は、どの画面のどのタグからも読めます。

#### 色を書き換える

4 行の値を、次の青緑の 4 つに書き換えて保存します。`--rc-accent` から順に、濃い色・もっと濃い色・ごく薄い色・薄い色の 4 段にしてあります。

```css
  --rc-accent: #0f766e;
  --rc-accent-hover: #115e59;
  --rc-accent-soft: #f0fdfa;
  --rc-accent-border: #99f6e4;
```

値だけを書き換え、`--rc-accent:` の名前と行の最後の `;` は残します。ほかの色にしたいときも、4 段の濃さをそろえて選びます。ボタンの白い文字が読めるように、`--rc-accent` は濃い色にします。

#### 確認方法

`poetry run flask run --debug` で起動し、ログインしてダッシュボードを開きます。ブラウザに前の CSS が残っていることがあるので、Ctrl+Shift+R（macOS は Command+Shift+R）で読み込み直します。

![CSS の変数を青緑に書き換えたダッシュボード。ロゴの印と Clone の文字、ナビの今いる項目が青緑になっている](./screenshots/day30/restyled.png)

ロゴの印と ` Clone` の文字、ナビの「ダッシュボード」の下地と文字が青緑に変わります。プロジェクトの一覧・タスクの詳細・ログインの画面を開くと、「新しいタスク」や「保存」のボタンも青緑です。テンプレートは 1 つも開いていません。29 日間に書いたテンプレートの class が、色そのものではなく `tokens.css` の名前を指していたので、名前の値を変えただけで全部の画面に届きました。

元の赤に戻したいときは、4 行を上の最初のコードの値に書き戻します。気に入った色のまま残すなら、Day 24 と同じく `git add app/static/tokens.css`・`git commit`・`git push` で本番にも同じ色が出ます。

確かめたら Ctrl+C で止めます。

#### 確認ポイント

- `app/static/tokens.css` の 20 行目から 23 行目の値だけが変わっている
- ダッシュボード・プロジェクトの一覧・タスクの詳細で、ボタンとロゴとナビの今いる項目の色がそろって変わっている

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| 色が変わらない | ブラウザが前に受け取った `tokens.css` を使っている | Ctrl+Shift+R（macOS は Command+Shift+R）で読み込み直す |
| ボタンの色だけ元の色のまま・色が抜けて白くなる | 行の最後の `;` を消した、または `#` を消した | 4 行がどれも `--名前: #6文字;` の形になっているかを見る |
| 「保存」「新しいタスク」のような塗りのボタンが透明になって見えない | `:root` の変数名の綴りを間違えた（`--rc-acccent` など）。`var(--rc-accent)` を読む 25 か所が名前を見つけられず、背景の色が無い | 4 行の名前が `--rc-accent`・`--rc-accent-hover`・`--rc-accent-soft`・`--rc-accent-border` の綴りどおりかを見る |
| 一部の部品だけ色が変わらない | 4 行のうち一部しか書き換えていない | 4 行すべての値を、同じ色の濃さ違いにする |
| ボタンの白い文字が読みにくい | `--rc-accent` に薄い色を入れた | `--rc-accent` には濃い色を入れ、薄い色は `--rc-accent-soft` に入れる |

### Step 4: 次に学ぶことを選ぶ（20分）

この先に学ぶことを 1 つだけ選びます。2 つを同時に始めるとどちらも「作って動かす」ところまで届かないまま止まりやすいためです。

#### 機能を足す順番

選ぶ前に 29 日間で繰り返した順番を並べ直しておきます。Day 14 からの機能は何日かに分けて次の順で足しました。コメントなら Day 23 でモデルとフォームを書いて表を足し、Day 24 でビュー関数・テンプレート・Blueprint の登録を足しています。

```mermaid
flowchart LR
    A["モデル<br>models/"] --> B["フォーム<br>forms/"]
    B --> C["flask db migrate<br>・upgrade"]
    C --> D["ビュー関数<br>routes/"]
    D --> E["テンプレート<br>templates/"]
    E --> F["Blueprint の登録<br>・ナビのリンク"]
    F --> G["flask run で確かめて<br>commit・push"]
```

表を変えない機能では A と C を飛ばします。Day 29 のレポートがその形です。ビュー関数から始めました。入力の無い画面では B も飛ばします。

この順番で進めるとどの段階でも `flask run` か `flask shell` で動きを確かめられます。モデルを書いた時点ではまだ画面がありません。それでも Day 9 のように `flask shell` で行を入れて取り出せます。

#### 何を学ぶかを選ぶ

次の表からやってみたいことに近い行を 1 つ選びます。右の列がこのアプリで最初に試すことです。

| やってみたいこと | 次に学ぶこと | このアプリで最初に試すこと |
|------|------|------|
| 直した後に前の機能が壊れていないかを機械に確かめさせたい | テスト（pytest） | `/health` を開いて `200` が返ることを確かめるテストを 1 本書く |
| データベースの中身を直接見たい・自分で数えたい | SQL | 下の「SQL を 1 行だけ試す」 |
| ボタンを押したときに画面全体を読み込み直さずに一部だけ変えたい | JavaScript | タスクの詳細の「+30分」を押したときに作業時間の欄だけを書き換える |
| 見た目を自分好みに変えたい | CSS と Bootstrap の class | Step 3 の 4 行のほかに、`tokens.css` の `--rc-bg`（背景の色）や `--rc-radius`（角の丸み）を変えて、どこが変わるかを見る |
| 何人かで同じアプリを作りたい | Git のブランチとプルリクエスト | 新しい機能を `main` とは別のブランチで作る。GitHub の画面で差分を見てから取り込む |

最後の行の 2 つの言葉のうち、ブランチは Day 4 の `git init -b main` で出てきた、記録の列の名前です。今までは `main` の 1 本だけを使ってきました。ここでのブランチは、`main` の記録を残したまま、別の名前の列で変更を重ねる使い方です。プルリクエストはここで初めて出てくる言葉で、ブランチで作った変更を `main` に取り込んでよいかを GitHub の画面で頼み、見てもらう仕組みです。差分は、2 つの版のあいだで変わった行の一覧で、足した行と消した行が色分けで並びます。

pytest は配布の `pyproject.toml` の開発用の部品に入っていて、Day 3 の `poetry install` で入っています。手元で `poetry run pytest` を打つと、テストのファイルがまだ 1 本も無いので `no tests ran` で終わります。最初の 1 本を書くところから始められます。

JavaScript の行はこの教材があえて使わなかった技術です。30 日の中ではボタンを押すたびにフォームを送って画面ごと作り直す形にそろえました。この形のほうがブラウザ・Flask・データベースのやり取りを 1 往復ずつ追えるからです。

#### SQL を 1 行だけ試す

表の 2 行目は今のアプリのまま試せます。`flask shell` から SQL（データベースに直接頼む命令の言葉）を送ります。

```text
poetry run flask shell
```

`>>>` の後ろに 1 行ずつ打ちます。`db` は Day 9 と同じく `flask shell` に最初から入っています。

```text
>>> db.session.execute(db.text("SELECT count(*) FROM task")).scalar()
6
>>> db.session.execute(db.text("SELECT status, count(*) FROM task GROUP BY status")).all()
[('DONE', 2), ('IN_PROGRESS', 1), ('TODO', 3)]
```

数は手元のタスクの数で人によって違います。上はタスクを 6 件入れた手元の結果です。

1 行目は表 `task` の行の数を返します。2 行目は `status` の値ごとに組を作って数えます。Day 28 の `func.count` と `group_by` で書いた集計を SQL で直接書いた形です。SQLAlchemy は Python の書き方をこの SQL に直してデータベースへ送っています。

2 行目の結果は `DONE` のように大文字の名前で入っています。画面では「完了」と出る状態もデータベースの中では Enum の名前で保存されています。画面の言葉とデータベースの値の間をモデルが訳しているのが分かります。確かめたら `exit()` で対話モードを終えます。

#### 確認ポイント

- 表から 1 行を選び、「次に学ぶこと」と「最初に試すこと」を 1 行で書ける
- `flask shell` で `SELECT count(*) FROM task` を送ると手元のタスクの数が返る

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `NameError: name 'db' is not defined` | `poetry run python` で対話モードを開いた | `exit()` で閉じて `poetry run flask shell` で開き直す |
| `no such table: tasks` | 表の名前を `tasks` と打った | `task` に直す。表の名前はモデルの `__tablename__` で決まる |
| `poetry run pytest` が `no tests ran` で終わる | テストのファイルがまだ無い | 正しい動き。最初のテストを書いてから打ち直す |

## 今日手に入れたもの

`flask routes` の 41 行とフォルダの並びを見比べました。どの URL がどのファイルのどの関数から出ているかをたどれるようになりました。どのビュー関数も「URL と権限を決める → データベースを使う → 画面を返すか別の URL へ送る」の形でできていることも確かめました。

本番では gunicorn と PostgreSQL の上で登録からログアウトまでを 1 回通して使いました。CSS の変数の 4 行を書き換えて、全部の画面の色をまとめて変えました。次に学ぶことも 1 つ選びました。

## 今日学んだ用語

| 用語 | 意味 |
|------|------|
| `flask routes` | アプリが受け付ける URL と、受け持つビュー関数（エンドポイント）の一覧を出す命令 |
| エンドポイント | `task.detail` のような、Blueprint の名前とビュー関数の名前を `.` でつないだ名前。`url_for` に渡す |
| ページャー | 長い出力を 1 画面ずつ見せる仕組み。スペースキーで進み、`q` で終わる |
| SQL | データベースに直接頼む命令の言葉。`SELECT count(*) FROM task` のように書く |
| ドライバ | Python とデータベースの間で通訳をする部品。このアプリの PostgreSQL では psycopg |
| CSS の変数 | `--rc-accent: #dc2626;` のように `--` で始まる名前に値を入れたもの。`var(--rc-accent)` で読み出す |

## 理解チェック

今日出した一覧と本番で操作した結果を思い出しながら答えてみてください。答えは各問のすぐ下にあります。

**Q1. タスクの詳細画面の見た目を変えたいとき、最初に開くファイルはどれですか。どうやって決めましたか。**

A. `app/templates/task/detail.html` です。`flask routes` でタスクの詳細の URL が `task.detail` だと分かります。`task` の Blueprint は `app/routes/task.py` にあります。その `detail` の関数が `render_template("task/detail.html", …)` で画面を作っています。

**Q2. 手元の `flask run --debug` では全部の画面が開けました。それでも本番で通して確かめたのはなぜですか。**

A. 本番は gunicorn と PostgreSQL で動きます。`DATABASE_URL` の書き換えや `https://` のときだけ送る Cookie のように手元では一度も動かない処理も通ります。手元で画面が開けてもその処理がエラーなく動く証拠にはなりません。

**Q3. Step 3 で `tokens.css` の 4 行だけを書き換えたのに、テンプレートを 1 つも開かずに全部の画面の色が変わりました。なぜですか。**

A. 色を使う場所はどれも、色の値ではなく `var(--rc-accent)` のように変数の名前を書いているからです。テンプレートの class も `btn-primary` や `status-badge` のように名前で見た目を指しています。名前の中身を `:root` の 1 か所で変えると、その名前を読んでいる全部の場所に新しい値が届きます。

## おわりに

30 日間おつかれさまでした。Day 1 で Python を入れて版を表示したところから始まりました。今は本番の URL で動くアプリと Day 4 からの記録がそろっています。

教材はここで終わりです。アプリはまだ終わりではありません。Step 4 で選んだ 1 つを機能を足す順番に沿って試してみてください。

---

## 次に読むもの

- 前の日: [Day 29](./day29_作業レポートとナビの仕上げ.md)
- 最初の日: [Day 1](./day01_ターミナルを開きPythonを入れて値と変数を試す.md)
- 30 日分の目次: [付録 1: 目次](./appendix_01_目次.md)
- 用語の意味を引く: [付録 2: 用語集](./appendix_02_用語集.md)

<!-- textlint-disable ja-technical-writing/ja-no-mixed-period, ja-technical-writing/no-doubled-conjunction, ja-technical-writing/no-exclamation-question-mark -->

---

## 奥付

| | |
|---|---|
| タイトル | Day 30: 祝賀と総まとめ |
| 著者 | 磯貝光佑 |
| 版 | 第1版（2026年10月31日） |

© 2026 磯貝光佑

本書は購入者個人の利用に限ります。本書に掲載されたコードの写経、および自分のプロジェクトへの転用・改変は自由です。本書（PDF・Markdown）および付属コードの再配布・転売・第三者との共有は、形態を問わず禁止します。

<!-- textlint-enable ja-technical-writing/ja-no-mixed-period, ja-technical-writing/no-doubled-conjunction, ja-technical-writing/no-exclamation-question-mark -->
