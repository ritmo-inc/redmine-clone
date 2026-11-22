# Day 28: ダッシュボードと /health

Day 27 でタスクとプロジェクトを言葉で探せるようになりました。探す画面が役立つのは知りたいものが決まっているときです。ログインした直後に知りたいのは「自分の仕事はいくつ残っているか」のほうです。今はタスク一覧を開いて行を目で数えるしかありません。

今日は自分に関係する数をまとめて見る画面を作ります。数はデータベースに数えさせます。もう 1 つ、アプリとデータベースが動いているかを、開くだけで確かめられる URL `/health` も作ります。

## 今日のゴール

Day 28 を終えると `http://127.0.0.1:5000/dashboard/` でダッシュボード（自分に関係する数と一覧をひと目で見る画面）が開きます。いちばん上に自分が担当のタスクの完了率が大きな数字で出て、その下のカードに担当のタスクの数・完了の数・未完了の数が並びます。プロジェクトごとの進み具合は緑の帯で出ます。`/health` を開くとデータベースにつながっているかが `{"status": "ok"}` の形で返ります。最後に今日の変更を本番へ届けて本番の `/health` を開きます。

![ダッシュボード。上から、完了率 40% の大きな数字と緑の帯、4枚のカード（プロジェクト 2・総タスク数 5・完了 2・未完了 3）、新人歓迎会と社内報の緑の帯、あなたのタスクの一覧](./screenshots/day28/dashboard-hanako.png)

画像は作者の手元のデータで撮ったものです。画像の「社内報」は、あなたの手元の`社内ポータルの改修（第2期）`にあたります。「新人歓迎会」は作者が試しに作ったプロジェクトで、この教材ではあなたは作っていません。あなたの画面には、あなたが担当のタスクがあるプロジェクト（`社内ポータルの改修（第2期）`）だけが並び、数もこれまでに作ったタスクで変わります。

- [ ] `create_app` に `dashboard_bp` の登録と `flask seed` のコマンドを足す
- [ ] 数を数える関数を `app/core/dashboard_service.py` にまとめて書く
- [ ] ダッシュボードのビュー関数を書く
- [ ] ダッシュボードのテンプレートを書く
- [ ] `/health` のビュー関数を書く
- [ ] hanako と taro でダッシュボードを開いて数の違いを確かめる
- [ ] 今日の変更を commit・push して本番の `/health` を開く

## なぜこれをやるのか

Day 25 のユーザー一覧のように `|length` で件数を数える方法もあります。ただ `|length` は数える前に全部の行をデータベースから読み出します。タスクが 1,000 件ある人の「完了の数」を知るためだけに 1,000 件分の中身を Python へ運ぶことになります。

今日は数えるところまでデータベースにやらせます。データベースは数えた結果の数を 1 つ返すだけなので運ぶ量が減ります。

`/health` は、アプリが返事をできて、データベースにもつながっているかを確かめるためのページです。本番で何かがおかしいとき、ログインせずにこの URL を開けば、アプリが動いているかとデータベースにつながっているかを一度に見分けられます。

### 新しく学ぶ概念

| 概念 | 読み方 | 役割 | 例え |
|------|--------|------|------|
| 集計（`func.count`・`func.sum` と `case`・`group_by`・`join`） | しゅうけい | 行を 1 件ずつ取り出さずにデータベースの中で数えたり足したりして結果の数だけを受け取る | 学校の出欠。担任は名簿を全部職員室へ運ばずに「3 組は 30 人中 28 人出席」と数だけを届ける |
| ヘルスチェック（`/health`） | ヘルスチェック | サーバーが動いていて頼みごとに返事ができるかを決まった URL を開いて外から確かめる | 保健室の検温。熱を測れば授業に出られるかが 1 つの数で分かる |

例えの「組ごとに」が `group_by`、「出席の人だけ数える」が `case` と `func.sum` に当たります。

このほかに名前付きタプル（`namedtuple`）・`flask seed` のコマンド・JSON の返事・503 の番号も出てきます。どれも使い方を 1 つ覚えれば足りる道具です。使う Step でそのつど説明します。

```mermaid
flowchart LR
    A["ビュー関数<br>dashboard.index"] -->|user_id| B["dashboard_service.py<br>get_user_dashboard_data"]
    B -->|"SELECT count(...)"| C[("データベース")]
    C -->|"数が 1 つ"| B
    B -->|"stats と my_tasks"| D["dashboard/index.html"]
```

## 実装ステップ一覧

| ステップ | 作業内容 | 所要時間 |
|---------|---------|---------|
| Step 1 | dashboard_bp と seed コマンドを登録する | 11分 |
| Step 2 | 集計の関数を書く | 38分 |
| Step 3 | ダッシュボードのビューを書く | 12分 |
| Step 4 | ダッシュボード画面を書く | 26分 |
| Step 5 | /health を書く | 12分 |
| Step 6 | flask run で画面を開いて確かめる | 10分 |
| Step 7 | commit・push して Render の自動デプロイを待ち、/health を開く | 5分 |

**合計時間**: 約 114 分です。

表の分は手を動かす時間です。今日は新しい書き方が多いです。説明を読む時間とエラーを直す時間に 30 分ほどを足して全部で約 144 分を見込んでください。Step 2 は 38 分で今日の中で最も長い Step です。Step 2 の確認が終わったところで一度休むと続きを始めやすくなります。

Step 1 で足す行は Step 3 で作るファイルを読み込みます。Step 1 から Step 3 までの間は `flask run` が起動しません。Step 3 の確認方法で初めて画面を開きます。

### Step 1: dashboard_bp と seed コマンドを登録する（11分）

`app/__init__.py` の `create_app` に 2 つのことを足します。1 つ目はダッシュボードの Blueprint（Day 6 で作ったルートを機能ごとにまとめる入れ物）の登録です。2 つ目は `flask seed` というコマンドの登録です。

```text
app/__init__.py の create_app の終わり
├── from app.routes.… import …_bp   ← dashboard_bp の行を足す
├── app.register_blueprint(…)       ← dashboard_bp の行を足す
├── @app.cli.command() と def seed  ← 今日足す
└── return app
```

```python
# filepath: app/__init__.py
# ◆ create_app を置き換え
# ...
    from app.routes.comment import comment_bp
    from app.routes.dashboard import dashboard_bp
    from app.routes.main import main_bp
# ...
    app.register_blueprint(main_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(user_bp)
# ...
    app.register_blueprint(search_bp)

    # CLIコマンドの登録
    @app.cli.command()
    def seed() -> None:
        from app.seed import seed_test_data

        seed_test_data()
        app.logger.info("シードデータを作成しました")

    return app
```

`# ...` は「ここは今の行のまま」の印です。この行は打ちません。足す場所は 3 か所です。

| 足す行 | 場所 |
|------|------|
| `from app.routes.dashboard import dashboard_bp` | `comment_bp` の import の行と `main_bp` の import の行の間 |
| `app.register_blueprint(dashboard_bp)` | `main_bp` の登録の行と `user_bp` の登録の行の間 |
| 空行と `# CLIコマンドの登録` から `app.logger.info(…)` まで | `search_bp` の登録の行と `return app` の行の間 |

import の行はほかの Blueprint と同じく名前の順（アルファベット順）に並べます。`dashboard` の `d` は `comment` の `c` と `main` の `m` の間に入ります。

後半の 7 行が `flask seed` のコマンドです。`@app.cli.command()` を付けた関数はコマンドになります。`flask` の後ろに関数の名前を打つと動きます。CLI（コマンドラインインターフェース。ターミナルに文字を打って動かす操作）のコマンドを `flask db` や `flask routes` と同じ形で 1 つ増やしたことになります。

中で呼ぶ `seed_test_data` は配布の `app/seed.py` にある関数です。中身は読むだけで打ちません。ユーザーが 1 人もいないデータベースに試すための人・プロジェクト・タスクを入れます。このように最初に入れておくデータをシードデータ（種まきのデータ）と呼びます。

このコマンドを今日足すのはダッシュボードが数を見せる画面だからです。データベースを作り直して空にすると札の数はすべて 0 になります。それでは何も確かめられません。`flask seed` を 1 回打てば担当者の決まったタスクが入ったデータがそろいます。今のあなたのデータベースには Day 27 までに作ったデータがあります。今日は打たずに済みます。

`flask seed` を今日足すのは、今日のダッシュボードが、人によって数が変わる初めての画面だからです。シードデータには、4 人のユーザー・2 つのプロジェクト・3 件のタスクが入り、3 件のタスクの担当は別々の 3 人です。いつか手元のデータベースを作り直したときも、`flask seed` を 1 回打てば、人ごとに数が違うダッシュボードをすぐ見られます。今のあなたのデータベースには hanako と taro がいるので、今日は入れずに済みます（Step 3 の確認で見ます）。

```text
app/seed.py の seed_test_data の先頭（読むだけで打ちません）
def seed_test_data() -> None:
    """テスト用のシードデータを作成する"""
    # 既存データがある場合は作成しない（ユニーク制約違反を防ぐ）
    if db.session.scalar(db.select(db.func.count(User.id))):
        logger.info("シードデータは既に存在します。")
        return
```

ユーザーの数を数えて 1 人でもいれば何もせずに戻ります。同じメールアドレスの人を 2 回入れようとしてエラーで止まるのを防ぐためです。ここの `db.func.count` は Step 2 で詳しく扱う数え方と同じものです。

`from app.seed import …` を関数の中に書いたのには理由があります。`app/seed.py` は先頭で `from app import db` を読みます。この import を `app/__init__.py` の先頭に書いたとします。すると `db` を作る行より前に `app/seed.py` が `db` を探しに来ます。そのときは `ImportError: cannot import name 'db' from 'app'` が出て `flask` のコマンドが 1 つも動かなくなります。関数の中に書けばコマンドを打ったときに初めて読みます。そのときには `db` ができています。

#### 確認方法

`redmine-clone` の中で次を打ちます。

```text
poetry run flask routes
```

```text
  File "…/redmine-clone/app/__init__.py", line 147, in create_app
    from app.routes.dashboard import dashboard_bp
ModuleNotFoundError: No module named 'app.routes.dashboard'
```

長いエラーが出ます。上に載せたのは最後の 3 行です。`…` の部分はあなたのパソコンのフォルダの名前になります。`line 147` の数は、`app/__init__.py` の何行目かを表します。あなたのファイルの空行の数によっては、少し違う数になります。

`app.routes.dashboard` というモジュール（Python のファイル 1 つ分）がまだ無いという意味です。今はこれが正しい状態です。Step 1 の import の行は Step 3 で作る `app/routes/dashboard.py` を読みに行きます。最後の行に `app.routes.dashboard` と出ていれば import の行の綴りは合っています。

#### 確認ポイント

- `ModuleNotFoundError: No module named 'app.routes.dashboard'` が出る
- エラーの中の `File "…/app/__init__.py", line …` の次の行に、今日足した import の行が出ている（行の数はあなたのファイルで違ってよい）

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `ModuleNotFoundError: No module named 'app.routes.dashbord'` | import の行の `dashboard` の綴りが違う | `from app.routes.dashboard import dashboard_bp` に直す |
| `NameError: name 'dashboard_bp' is not defined` | import の行を書かずに `register_blueprint` の行だけを足した | `comment_bp` の import の下に import の行を足す |
| `IndentationError: unindent does not match any outer indentation level` | `@app.cli.command()` の行の先頭の空白が 4 つでない | `return app` の行と同じ 4 つの空白にそろえる |

### Step 2: 集計の関数を書く（38分）

ダッシュボードに出す数を数える関数を新しいファイル `app/core/dashboard_service.py` にまとめます。ビュー関数（`app/routes/`）の中で数えずにファイルを分けたのは数え方が長いからです。ビュー関数は「受け取って、数をもらって、画面に渡す」の 3 行にしておきます。そうすればビュー関数を読むだけで画面に何を渡しているかが分かります。

```text
app/core/
├── dashboard_service.py   ← 今作る
├── error_handler.py
└── exceptions.py
```

関数は 3 つに分けます。1 つ目が残りの 2 つを呼んで結果を 1 つにまとめます。

```mermaid
flowchart TD
    A["get_user_dashboard_data(user_id)"] --> B["_get_general_stats<br>4枚のカードの数"]
    A --> C["_get_project_progress<br>プロジェクトごとの進み具合"]
    A --> D["自分のタスク<br>期限の近い順に10件"]
```

名前が `_` で始まる関数はこのファイルの中だけで使う印です。Python が止めるわけではありません。読む人に「外から呼ばない」と伝えるための名前です。

#### まとめ役の関数の骨組みを書く

`app/core` を右クリックして `New File...` で `dashboard_service.py` を作ります。

```python
# filepath: app/core/dashboard_service.py
from collections import namedtuple
from typing import Any, Dict, List

from sqlalchemy import case, func

from app import db
from app.models.project import Project
from app.models.task import Task, TaskStatus

# プロジェクト進捗用の名前付きタプル
ProjectProgress = namedtuple(
    "ProjectProgress", ["project_name", "total_tasks", "done_tasks"]
)


def get_user_dashboard_data(user_id: int) -> Dict[str, Any]:

    # 統計情報
    stats = _get_general_stats(user_id)

    # プロジェクト進捗
    stats["project_progress"] = _get_project_progress(user_id)
```

`get_user_dashboard_data` の中で呼ぶ 2 つの関数はまだ書いていません。エディタが名前に波線を引きます。このまま進んでかまいません。この後のコードで 1 つずつ書きます。

import の行は 3 つのまとまりに分かれます。

| import | 使い道 |
|------|------|
| `namedtuple`・`Any`・`Dict`・`List` | Python に最初から入っている道具。結果の入れ物と型の注釈に使う |
| `case`・`func` | SQLAlchemy の集計の道具。`func` は SQL の `count` や `sum` を呼ぶ。`case` は行ごとに 1 か 0 の値を作る |
| `db`・`Project`・`Task`・`TaskStatus` | このアプリの DB とモデル |

`-> Dict[str, Any]` は型の注釈（戻り値がどんな形かを書いておくメモ）です。「キーが文字で、値は何でもよい辞書を返す」と読みます。Python は注釈を見て動きを変えません。読む人とエディタへの説明です。

`ProjectProgress` は名前付きタプル（名前で中身を取り出せる、書き換えられない値の組）です。`namedtuple` に型の名前と中身の名前の並びを渡して作ります。

| 作り方 | 取り出し方 |
|------|------|
| `ProjectProgress(project_name="社内報", total_tasks=3, done_tasks=2)` | `p.project_name` で `"社内報"`、`p.done_tasks` で `2` |

Day 5 の `class` でも同じことはできます。属性を 3 つ持つだけでメソッドが要らない入れ物には `namedtuple` の 1 文で足ります。

#### 4 枚のカードの数を数える

```python
# filepath: app/core/dashboard_service.py
# ◆ get_user_dashboard_data の後に追加
def _get_general_stats(user_id: int) -> Dict[str, Any]:

    # ユーザーが関与するプロジェクトIDを取得
    project_ids = (
        db.select(Task.project_id).filter(Task.assignee_id == user_id).distinct()
    )

    total_projects = db.session.scalar(
        db.select(func.count(Project.id)).filter(Project.id.in_(project_ids))
    )
    total_tasks = db.session.scalar(
        db.select(func.count(Task.id)).filter(Task.assignee_id == user_id)
    )
```

`get_user_dashboard_data` の関数の下に 2 行空けて書きます。

`func.count(Task.id)` は今日の 4 枚の札のうち 3 枚の数を出す道具です。SQL（データベースへ命令を送る言葉）の `count` を呼んで条件に合う行の数を数えます。`db.select(func.count(Task.id))` は「タスクの行を取ってくる」ではなく「タスクの行の数を 1 つ返す」問い合わせになります。

`db.session.scalar(…)` は問い合わせの結果の最初の 1 つの値だけを返します。Day 9 の `scalars().all()` は行をリストで返しました。`scalar` は数を 1 つ返す問い合わせに使います。

| 書き方 | 返ってくるもの |
|------|------|
| `db.session.execute(db.select(Task)…).scalars().all()` | タスクのリスト。`[<Task 1>, <Task 2>, …]` |
| `db.session.scalar(db.select(func.count(Task.id))…)` | 数が 1 つ。`5` |

`project_ids` の問い合わせはここではまだ実行しません。`Project.id.in_(project_ids)` の中に入れれば Day 21 の `in_` と同じく「この中のどれか」の条件になります。データベースは先に `project_ids` を調べてから外側を数えます。`in_` の中身が問い合わせだからです。

`.distinct()` は、同じ値が何度出ても 1 回だけ残す指定です。担当のタスクが 3 つあるプロジェクトも、プロジェクトの番号としては 1 回だけになります。ここで数えるのは「担当のタスクがあるプロジェクト」です。メンバーでも、担当のタスクが無いプロジェクトは数えません。

#### 完了と未完了を数えて辞書で返す

```python
# filepath: app/core/dashboard_service.py
# ◆ _get_general_stats を置き換え
# ...
        db.select(func.count(Task.id)).filter(Task.assignee_id == user_id)
    )
    done_tasks = db.session.scalar(
        db.select(func.count(Task.id)).filter(
            Task.assignee_id == user_id, Task.status == TaskStatus.DONE
        )
    )

    pending_tasks = (total_tasks or 0) - (done_tasks or 0)

    return {
        "total_projects": total_projects,
        "total_tasks": total_tasks,
        "done_tasks": done_tasks,
        "pending_tasks": pending_tasks,
    }
```

先頭の `# ...` は打ちません。`total_tasks` を数える問い合わせは `db.select(…)` の行と `)` の行で終わります。その `)` の行の後ろに `done_tasks = …` から最後の `}` までを足します。

完了の数は総数の問い合わせに `Task.status == TaskStatus.DONE` の条件を 1 つ足したものです。`filter` にカンマで並べた条件では両方を満たす行だけが残ります。

未完了の数はデータベースへ聞かずに引き算で出します。もう手元にある 2 つの数から出せます。もう 1 回問い合わせる必要はありません。

`(total_tasks or 0)` の `or 0` は値が `None` のときに `0` を使う書き方です。`count` は行が無くても `0` を返します。それでも `db.session.scalar` は「値か `None`」を返す決まりです。だから引き算の前に `None` を `0` に置き換えておきます。`None - 0` と書くと `TypeError` で止まります。

#### プロジェクトごとに数える

```python
# filepath: app/core/dashboard_service.py
# ◆ _get_general_stats の後に追加
def _get_project_progress(user_id: int) -> List[ProjectProgress]:

    # ユーザーが関与するプロジェクトのタスク統計を取得
    project_data = db.session.execute(
        db.select(
            Project.name,
            func.count(Task.id).label("total_tasks"),
            func.sum(case((Task.status == TaskStatus.DONE, 1), else_=0)).label(
                "done_tasks"
            ),
        )
        .join(Task, Task.project_id == Project.id)
        .filter(Task.assignee_id == user_id)
        .group_by(Project.id, Project.name)
        .order_by(Project.name)
    ).all()
```

`_get_general_stats` の関数の下に 2 行空けて書きます。

この問い合わせは上から 4 つの部品でできています。

| 部品 | 意味 |
|------|------|
| `.join(Task, Task.project_id == Project.id)` | 番号が合う行どうしでプロジェクトの表とタスクの表をつなげて 1 つの表にする |
| `.filter(Task.assignee_id == user_id)` | つなげた表から自分が担当の行だけを残す |
| `.group_by(Project.id, Project.name)` | 残った行を同じプロジェクトどうしの組にまとめる |
| `func.count(…)`・`func.sum(…)` | 組ごとに数えたり足したりする |

`join`（結合。2 つの表を、決めた列の値が合う行どうしで横につなげること）と `group_by`（同じ値の行を 1 つの組にまとめること）の動きを、作者の手元の hanako の場合の表で見ます。作者の手元には、あなたが作っていない「新人歓迎会」のプロジェクトもあります。あなたの手元では、行の数と並ぶプロジェクトが違います。

| join と filter の後の行 | Project.name | Task.title | Task.status |
|------|------|------|------|
| 1 | 社内報 | 11月号の原稿を書く | 未対応 |
| 2 | 社内報 | 印刷所に入稿する | 進行中 |
| 3 | 社内報 | 先月号の感想を集める | 完了 |

`group_by` の後は社内報の組の 1 行になります。担当のタスクが別のプロジェクトにもあれば組の行がもう 1 つ増えます。`func.count(Task.id)` は組の中の行を数えます。社内報は `3` です。

完了の数は `case` と `func.sum` の組み合わせで数えます。`case((条件, 1), else_=0)` は行ごとに「条件に合えば 1、合わなければ 0」の値を作ります。それを `func.sum` で組ごとに足した数は完了の行の数と同じです。`印刷所に入稿する` は Day 26 でタイマーを動かして「進行中」に戻ったので、社内報は `0 + 0 + 1` で `1` です。

`.label("total_tasks")` は数えた結果の列に名前を付けます。名前があると後で `row.total_tasks` の形で取り出せます。

#### 行を ProjectProgress に詰め替える

```python
# filepath: app/core/dashboard_service.py
# ◆ _get_project_progress を置き換え
# ...
    ).all()

    return [
        ProjectProgress(
            project_name=row.name,
            total_tasks=int(row.total_tasks),
            done_tasks=int(row.done_tasks or 0),
        )
        for row in project_data
    ]
```

先頭の `# ...` は打ちません。`).all()` の行の下に空行と `return [` から最後の `]` までを足します。

`project_data` の 1 行は `row.name`・`row.total_tasks`・`row.done_tasks` で値を取り出せます。`row.name` だけ `label` が無いのは `Project.name` の列の名前がそのまま使われるからです。

`[… for row in project_data]` は Day 7 で読んだ内包表記（リストを 1 文で作る書き方）です。行ごとに `ProjectProgress` を 1 つ作ってそのリストを返します。

`int(…)` はデータベースから届いた値を Python の整数にそろえます。`row.done_tasks or 0` は足す行が 1 つも無いときに `sum` が `None` を返す場合への備えです。

#### 自分のタスクを足して辞書で返す

```python
# filepath: app/core/dashboard_service.py
# ◆ get_user_dashboard_data を置き換え
# ...
    stats["project_progress"] = _get_project_progress(user_id)

    # 自分のタスク
    my_tasks = (
        db.session.execute(
            db.select(Task)
            .filter_by(assignee_id=user_id)
            .order_by(Task.due_date.asc())
            .limit(10)
        )
        .scalars()
        .all()
    )

    return {
        "stats": stats,
        "my_tasks": my_tasks,
    }
```

先頭の `# ...` は打ちません。`get_user_dashboard_data` の最後の `stats["project_progress"] = …` の行の下に空行と `# 自分のタスク` から最後の `}` までを足します。

自分のタスクは集計せずにタスクそのものを取り出します。新しいのは 2 つです。

| 書き方 | 意味 |
|------|------|
| `.order_by(Task.due_date.asc())` | 期限の早い順（asc は小さい方から）に並べる |
| `.limit(10)` | 先頭から 10 件までにする |

完了したタスクも一覧に入ります。期限の無いタスクが並ぶ場所はデータベースの種類で変わります。手元の SQLite では先頭に、本番の PostgreSQL では最後に並びます。「値が無い」をどこに並べるかの決まりが違うためです。

最後の `return` で `stats`（4 つの数とプロジェクトごとの進み具合）と `my_tasks` を 1 つの辞書にまとめます。この辞書を Step 3 のビュー関数がテンプレートへ渡します。

#### 確認方法

Step 3 まで `flask` のコマンドは動きません。Python の対話モード（Day 1 で使った `>>>` の画面）で確かめます。

```text
poetry run python
```

```text
>>> import app.core.dashboard_service as s
>>> s.ProjectProgress("社内報", 3, 2)
ProjectProgress(project_name='社内報', total_tasks=3, done_tasks=2)
>>> print(s.db.select(s.func.count(s.Task.id)).filter(s.Task.assignee_id == 1))
SELECT count(task.id) AS count_1
FROM task
WHERE task.assignee_id = :assignee_id_1
>>> exit()
```

1 行目の `import` がエラー無しで終われば Python の文法の打ち間違いはありません。`print` の結果は `func.count` の問い合わせを SQLAlchemy が SQL の文に直したものです。`count(task.id)` の部分を見ると `func.count` が SQL の `count` になったと分かります。`:assignee_id_1` には実行するときに `1` が入ります。

#### 確認ポイント

- `import app.core.dashboard_service as s` がエラー無しで終わる
- `print` の結果に `SELECT count(task.id)` が出る

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `ModuleNotFoundError: No module named 'app.core.dashboard_service'` | ファイルを `app/core` の外に作った。またはファイル名が違う | `app/core/dashboard_service.py` の場所と綴りを確かめる |
| `AttributeError: module 'app.core.dashboard_service' has no attribute 'func'`（上の `print` の行で出る） | `from sqlalchemy import case, func` の `func` が抜けている | import の行を見比べて足す |
| `AttributeError: done_tasks`（Step 3 で `/dashboard/` を開いたときに `TemplateNotFound` の代わりに出る） | `func.sum(…)` の後ろの `.label("done_tasks")` が抜けている | 「プロジェクトごとに数える」のコードと見比べて足す |
| `IndentationError: expected an indented block after function definition` | `def` の次の行が字下げされていない | 関数の中の行の先頭に 4 つの空白を入れる |

`.label` が抜けてもこの確認方法ではエラーになりません。`_get_project_progress` を実際に動かすのは Step 3 で画面を開いたときだからです。

### Step 3: ダッシュボードのビューを書く（12分）

ダッシュボードの URL とそこで動くビュー関数を書きます。数えるのは Step 2 の関数に任せます。だからビュー関数は短くなります。

```text
app/routes/
├── comment.py
├── dashboard.py   ← 今作る
├── main.py
├── project.py
├── search.py
├── task.py
└── user.py
```

`app/routes` を右クリックして `New File...` で `dashboard.py` を作ります。

```python
# filepath: app/routes/dashboard.py
# -*- coding: utf-8 -*-
from flask import Blueprint, render_template
from flask_login import current_user, login_required

from app.core.dashboard_service import get_user_dashboard_data

dashboard_bp = Blueprint("dashboard", __name__, url_prefix="/dashboard")


@dashboard_bp.route("/")
@login_required
def index():
    user_id = current_user.id
    dashboard_data = get_user_dashboard_data(user_id)
    return render_template("dashboard/index.html", **dashboard_data)
```

`url_prefix="/dashboard"` と `@dashboard_bp.route("/")` を合わせると URL は `/dashboard/` になります。最後の `/` を付けずに `/dashboard` と打っても Flask が `/dashboard/` へ送り直します。

`@login_required`（Day 13）はログインしていない人をログイン画面へ送ります。ダッシュボードの数は「ログインしている人」の数です。誰なのか分からない人には出せません。

ビュー関数は `current_user.id`（ログイン中の人の番号）を Step 2 の関数に渡すだけです。`current_user` そのものではなく番号を渡すのには理由があります。Flask-Login の `current_user` が無くても Step 2 の関数が動くからです。番号さえあれば `flask shell` からでも `get_user_dashboard_data(1)` と呼んで試せます。

`**dashboard_data` は Day 25 の `**filters` と同じ書き方です。辞書の中身を名前つきの引数に広げます。

| 書いたもの | 実際に渡る形 |
|------|------|
| `render_template("…", **dashboard_data)` | `render_template("…", stats=…, my_tasks=…)` |

テンプレートでは `stats` と `my_tasks` の 2 つの名前で値を使えます。

#### 確認方法

Step 1 で足した import の行が読めるようになりました。これで `flask` のコマンドが動きます。

```text
poetry run flask routes
```

```text
Endpoint                   Methods    Rule
-------------------------  ---------  --------------------------------------------------------
dashboard.index            GET        /dashboard/
main.index                 GET        /
```

`dashboard.index` と `main.index` の行だけを抜き出しました。実際には `comment.` や `project.` の行も上下に並びます。

続けて `flask seed` を打ちます。

```text
poetry run flask seed
```

```text
[2026-10-31 07:11:11,704] INFO in seed: シードデータは既に存在します。
[2026-10-31 07:11:11,704] INFO in __init__: シードデータを作成しました
```

日付と時刻はあなたの画面では違います。あなたのデータベースには hanako と taro がいます。だから 1 行目のとおり何も入れずに戻ります。2 行目の「作成しました」は `seed_test_data` から戻った後に必ず出る行です。何も作らなかったときにも出ます。作ったかどうかは 1 行目で判断します。

ユーザーが 1 人もいないデータベースで打つと次のように出てシードデータが入ります。

```text
[2026-10-31 07:11:21,070] INFO in seed: シードデータを作成しています...
[2026-10-31 07:11:21,420] INFO in seed: ユーザーを作成しました。
[2026-10-31 07:11:21,454] INFO in seed: シードデータの作成が完了しました。
[2026-10-31 07:11:21,454] INFO in __init__: シードデータを作成しました
```

このコマンドは本番では打ちません。`app/seed.py` には、管理者 `admin@example.com` のパスワードがそのまま書いてあります。redmine-clone のリポジトリは Private ですが、`app/seed.py` は配布のファイルです。この教材を持っている人はみな同じ `app/seed.py` を持ち、同じパスワードを読めます。本番は誰でも開ける URL で動いているので、本番に入れると、そのパスワードを知る人なら誰でも管理者としてログインできてしまいます。

最後に画面を開きます。

```text
poetry run flask run --debug
```

hanako でログインしてアドレスバーに `http://127.0.0.1:5000/dashboard/` と打って開きます。

![黒い大きな見出しで jinja2.exceptions.TemplateNotFound と出て、その下の小さな字に dashboard/index.html と書かれた画面](./screenshots/day28/template-not-found.png)

`jinja2.exceptions.TemplateNotFound: dashboard/index.html` が出れば今は正しい状態です。ビュー関数が動いて Step 2 の関数が数え終わりました。そのあとでまだ無いテンプレートを探して止まりました。テンプレートは Step 4 で作ります。確かめたら Ctrl+C で止めます。

#### 確認ポイント

- `flask routes` に `dashboard.index` と `/dashboard/` の行が出る
- `flask seed` で `シードデータは既に存在します` の行が出る
- `/dashboard/` を開くと `TemplateNotFound: dashboard/index.html` が出る

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `ImportError: cannot import name 'dashboard_bp' from 'app.routes.dashboard'` | `dashboard_bp = Blueprint(…)` の変数の名前が違う | `dashboard_bp` に直す |
| `Error: No such command 'seed'.` | Step 1 の `def seed()` の名前が違う。または `@app.cli.command()` が無い | Step 1 のコードと見比べる |
| `jinja2.exceptions.UndefinedError: 'stats' is undefined`（Step 4 の後に出る） | `**dashboard_data` の `**` が抜けて `dashboard_data=dashboard_data` のように渡している | `render_template("dashboard/index.html", **dashboard_data)` に直す |

### Step 4: ダッシュボード画面を書く（26分）

ダッシュボードのテンプレートを作ります。58 行あるので 4 回に分けて書きます。

```text
app/templates/
├── base.html
├── comment/
├── dashboard/
│   └── index.html   ← 今作る
├── errors/
├── main/
…
```

`app/templates` を右クリックして `New Folder...` で `dashboard` のフォルダを作ります。その中に `New File...` で `index.html` を作ります。

画面は上から 3 つの段に分かれます。いちばん上は完了率の大きな数字、次は 4 枚のカード、下の段は左右に分かれます。

```mermaid
flowchart TD
    H["いちばん上: 完了率のカード<br>大きな数字・緑の帯・完了と未完了の件数"] --> A["2 段目: 4枚のカード<br>プロジェクト・総タスク数・完了タスク・未完了タスク"]
    A --> B["下の段の左: プロジェクト進捗<br>緑の帯"]
    A --> C["下の段の右: あなたのタスク<br>一覧"]
```

#### 完了率のカードを書く

いちばん上に、自分が担当のタスクのうち何割が終わったかを、大きな数字で出します。ダッシュボードを開いたとき、最初に目へ入る数です。

```html
{# filepath: app/templates/dashboard/index.html #}
{% extends "base.html" %} {% block title %}ダッシュボード{% endblock %}
{% block content %}
<div class="page">
  <h1 class="page-title mb-4">ダッシュボード</h1>
  {% set rate = (stats.done_tasks * 100 / stats.total_tasks) | int if stats.total_tasks > 0 else 0 %}
  <div class="panel stat-hero">
    <div class="stat-label">あなたのタスクの完了率</div>
    <div class="stat-value">{{ rate }}<small>%</small></div>
    <div class="progress"><div class="progress-bar" style="width: {{ rate }}%"></div></div>
    <div class="stat-legend"><span>完了 {{ stats.done_tasks }} 件</span><span>未完了 {{ stats.pending_tasks }} 件</span></div>
  </div>
</div>
{% endblock %}
```

`{% set rate = … %}` はテンプレートの中で変数を作る書き方です。完了の数 × 100 ÷ 全部の数で、完了の割合を百分率で求めます。そのうえで `| int` で小数点より下を切り捨てます。全部の数が 0 のときは割り算をせず、結果を `0` とします。Python も Jinja も、0 で割ると `ZeroDivisionError` で止まるからです。

| 行 | 出るもの |
|------|------|
| `<div class="stat-label">` | 「あなたのタスクの完了率」の小さな見出し |
| `<div class="stat-value">{{ rate }}<small>%</small></div>` | `50%` のような大きな数字。`<small>` で `%` だけを小さくする |
| `<div class="progress">` の行 | 緑の帯。中の `progress-bar` の幅を `{{ rate }}%` にする |
| `<div class="stat-legend">` | 帯の下の「完了 3 件」「未完了 3 件」 |

`panel` は文章や数を白い面で囲む `tokens.css` のクラスで、`stat-hero` はその中の数字を大きくし、帯を太くします。`stat-legend` は、中の 2 つの `<span>` の前に、完了は緑の点、未完了は白抜きの点を付けます。点は CSS が描くので、テンプレートには書きません。

#### 4 枚のカードを書く

完了率のカードの下に、数を 4 つ並べます。この四角をカードと呼びます。見た目は配布の `tokens.css` の `stat-card` のクラスが付けます。Day 17 から使っている「札」（`status-badge` の、文字の横の小さな色付きの印）とは別の部品です。

```html
{# filepath: app/templates/dashboard/index.html #}
{# ◆ block content を置き換え #}
{# ... #}
    <div class="stat-legend"><span>完了 {{ stats.done_tasks }} 件</span><span>未完了 {{ stats.pending_tasks }} 件</span></div>
  </div>
  <div class="row g-3 mb-4">
    {% for label, value, icon, tone in [("プロジェクト", stats.total_projects, "folder", ""),
    ("総タスク数", stats.total_tasks, "check2-square", "icon-info"), ("完了タスク", stats.done_tasks, "check2-circle", "icon-success"),
    ("未完了タスク", stats.pending_tasks, "hourglass-split", "icon-warning")] %}
    <div class="col-6 col-lg-3">
      <div class="stat-card">
        <div class="stat-icon {{ tone }}"><i class="bi bi-{{ icon }}"></i></div>
        <div>
          <div class="stat-label">{{ label }}</div>
          <div class="stat-value">{{ value }}</div>
        </div>
      </div>
    </div>
    {% endfor %}
  </div>
</div>
{% endblock %}
```

`{# ◆ block content を置き換え #}` は「`{% block content %}` から `{% endblock %}` までを、このコードで置き換える」という印です。`{# ... #}` は「ここは今の行のまま」の印で、打ちません。完了率のカードの最後の 2 行（`stat-legend` の行と `  </div>`）の下に、`<div class="row g-3 mb-4">` から `  </div>` までの 15 行を足します。

`{% for %}` の行は長いので 3 行に折り返しています。2 行目と 3 行目も同じ `{% for … %}` の続きです。渡しているのは `(見出し, 数, アイコンの名前, 色)` の組を 4 つ並べたリストです。`{% for label, value, icon, tone in … %}` と書けば、組の中の 4 つの値が前から順に 4 つの名前へ入ります。

| 回目 | `label` | `value` | `icon` | `tone` |
|------|------|------|------|------|
| 1 | `プロジェクト` | `stats.total_projects` | `folder` | `""`（空。灰色のまま） |
| 2 | `総タスク数` | `stats.total_tasks` | `check2-square` | `icon-info`（青） |
| 3 | `完了タスク` | `stats.done_tasks` | `check2-circle` | `icon-success`（緑） |
| 4 | `未完了タスク` | `stats.pending_tasks` | `hourglass-split` | `icon-warning`（茶） |

同じ形のカードを 4 回書く代わりに、違うところ（見出し・数・アイコン・色）だけをリストに集めました。カードの見た目を直したくなっても、直すのは 1 か所で済みます。

`stats.total_projects` は辞書のキーの取り出しです。Jinja では `stats["total_projects"]` を `stats.total_projects` とも書けます。

`col-6 col-lg-3` は Bootstrap の横幅のクラスです。横幅を 12 に分けて数え、`col-6` は 6 つ分で半分の幅、`col-lg-3` は大きな画面（`lg`）のときだけ 3 つ分です。大きな画面では 4 枚が横に 1 列で並び、スマートフォンのような幅の狭い画面では 2 枚ずつ 2 段に並びます。`g-3` はカードとカードの間のすき間です。

`<i class="bi bi-{{ icon }}"></i>` はアイコンを 1 つ出すタグです。`base.html` の頭で読み込んでいる Bootstrap Icons（Bootstrap の仲間のアイコン集）は、`bi bi-folder` のように `bi-` に続けてアイコンの名前を書くと、その絵を出します。1 回目なら `bi bi-folder` になり、フォルダの絵が出ます。

| class | 見た目 |
|------|------|
| `stat-card` | 白い面・枠・角の丸みでカードにし、アイコンと文字を並べる |
| `stat-icon` | アイコンを薄い色の四角の中に置く |
| `icon-info` などの `tone` | アイコンの四角の色を変える。空なら灰色 |
| `stat-label`・`stat-value` | 小さな見出しと、大きな数 |

どれも配布の `app/static/tokens.css` に書いてあるクラスで、あなたが CSS を書く必要はありません。

#### プロジェクトの進み具合を書く

```html
{# filepath: app/templates/dashboard/index.html #}
{# ◆ block content を置き換え #}
{# ... #}
    {% endfor %}
  </div>

  <div class="row">
    <div class="col-lg-6 mb-4">
      <div class="d-flex justify-content-between align-items-baseline"><h2 class="section-title">プロジェクト進捗</h2><a href="{{ url_for('project.list_projects') }}">すべて見る</a></div>
      <div class="panel">
        {% for p in stats.project_progress %}
        {% set percentage = (p.done_tasks * 100 / p.total_tasks) | int if p.total_tasks > 0 else 0 %}
        <div>{{ p.project_name }} <span class="float-end">{{ p.done_tasks }}/{{ p.total_tasks }}<span class="text-muted ms-2">{{ percentage }}%</span></span></div>
        <div class="progress mb-3">
          <div class="progress-bar" style="width: {{ percentage }}%"></div>
        </div>
        {% else %}
        <p class="text-muted">プロジェクトがありません。</p>
        {% endfor %}
      </div>
    </div>
  </div>
</div>
{% endblock %}
```

カードの `{% endfor %}` と、その下の `  </div>` の行の後ろに、空行と `<div class="row">` から始まる下の段を足します。最後の `</div>` と `{% endblock %}` は、もとからある 2 行です。

見出しの行は、`<div class="d-flex justify-content-between align-items-baseline">` の中に見出しと「すべて見る」のリンクを並べています。`d-flex` は中の物を横に並べ、`justify-content-between` は左右の端に分け、`align-items-baseline` は文字の下の線をそろえる Bootstrap のクラスです。Day 22 のプロジェクトの詳細の「タスク一覧」の見出しと同じ形です。「すべて見る」の後ろの「›」の印は `tokens.css` が付けます。

`stats.project_progress` は Step 2 の `ProjectProgress` のリストです。1 つずつ `p` に入れて `p.project_name` のように名前で取り出します。名前の右には `{{ p.done_tasks }}/{{ p.total_tasks }}`（完了の数 / 全部の数）と、百分率を並べます。百分率の求め方は完了率のカードと同じです。画像の社内報なら `1 * 100 / 3` で `33.3…` になり、`int` で小数を切り捨てて `33` です。

緑の帯は Bootstrap の `progress`（帯の外枠）と `progress-bar`（中の色の付いた部分）でできています。中の部分の `style="width: 50%"` が外枠の 50% の幅まで色を塗ります。グラフを描く道具を使わずに、HTML と CSS の幅だけで進み具合を見せられます。

`{% for %}` の中の `{% else %}` は Day 22 と同じです。リストが空のときだけ「プロジェクトがありません。」を出します。

#### 自分のタスクの一覧を書く

```html
{# filepath: app/templates/dashboard/index.html #}
{# ◆ block content を置き換え #}
{# ... #}
        <p class="text-muted">プロジェクトがありません。</p>
        {% endfor %}
      </div>
    </div>
    <div class="col-lg-6 mb-4">
      <div class="d-flex justify-content-between align-items-baseline"><h2 class="section-title">あなたのタスク</h2><a href="{{ url_for('task.list_tasks') }}">すべて見る</a></div>
      <ul class="list-group">
        {% for task in my_tasks %}
        <li class="list-group-item d-flex justify-content-between">
          <a href="{{ url_for('task.detail', task_id=task.id) }}">{{ task.title }}</a>
          <span class="text-muted small">{{ task.project.name }} <span class="status-badge status-{{ task.status_badge_color }} ms-2">{{ task.status_label }}</span></span>
        </li>
        {% else %}
        <li class="list-group-item text-muted">担当タスクはありません。</li>
        {% endfor %}
      </ul>
    </div>
  </div>
{# ... #}
```

プロジェクト進捗の `{% endfor %}` の下に `      </div>` と `    </div>` の 2 行があります。その `    </div>` の行と、下の段を閉じる `  </div>` の行の間に、`<div class="col-lg-6 mb-4">` から `      </ul>` と `    </div>` の 2 行で終わる 13 行を足します。

`col-lg-6` は 12 のうち 6 で半分の幅です。左の進み具合と右の一覧が横に半分ずつ並びます。`lg` は「大きな画面のとき」の意味です。幅の狭い画面では上下に並びます。

`<ul class="list-group">` と `<li class="list-group-item">` は、並びを点の付かない白い枠の一覧にする Bootstrap のクラスです。

`task.project.name` は Task のモデルに書いた `project` の関係（タスクからそのタスクが属するプロジェクトをたどる道）を使ってプロジェクトの名前を取り出しています。`text-muted small` は文字を小さく薄い色にする Bootstrap のクラスです。その横には Day 21 のタスク一覧と同じ状態の札（`status-badge`）を並べます。`ms-2` は札の左に少し間を空けるクラスです。

#### 確認方法

```text
poetry run flask run --debug
```

hanako でログインして `http://127.0.0.1:5000/dashboard/` を開きます。この Day の最初の「今日のゴール」の画像と同じ画面が出れば正しく動いています。

画像の数は、この教材を作るときの作者の手元のデータです。hanako が担当のタスクが、社内報に 3 件（うち完了 1 件）、新人歓迎会に 2 件（うち完了 1 件）あります。新人歓迎会は作者が試しに作ったプロジェクトなので、あなたの画面には出ません。あなたの画面の数は、これまでに作ったタスクで変わります。タスク一覧（ナビの「タスク」）で自分が担当のタスクを数え、カードの「総タスク数」と同じになるかを比べてみてください。

確かめたら Ctrl+C で止めます。

#### 確認ポイント

- 見出しに「ダッシュボード」が出る
- いちばん上のカードに完了率の数字と緑の帯が出て、帯の下の完了と未完了の件数が 4 枚のカードの数と合っている
- 4 枚のカードに数が出て、「総タスク数」が「完了タスク」と「未完了タスク」の和になっている
- 「プロジェクト進捗」に、担当のタスクがあるプロジェクトの名前と「完了の数/全部の数」と割合と緑の帯が出る
- 「あなたのタスク」に、自分が担当のタスクの名前が並び、右端にそのタスクのプロジェクトの名前が出る

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `jinja2.exceptions.TemplateSyntaxError: Encountered unknown tag 'endblock'.` の後に `currently looking for 'endfor' or 'else'.` | `{% endfor %}` が 1 つ足りない | `{% for %}` と `{% endfor %}` が同じ数あるかを数えて足りない所に足す |
| `werkzeug.routing.exceptions.BuildError: Could not build url for endpoint 'project.list'.` | `url_for` の名前が違う | `project.list_projects` と `task.list_tasks` に直す |
| カードの数が出ず、空欄になる | `stats.total_projects` などの綴りが Step 2 の辞書のキーと違う | Step 2 の `return {…}` のキーと見比べる |
| 帯が出ない、または幅いっぱいになる | `style="width: {{ percentage }}%"` の `%` が抜けている | `%"` で閉じる形に直す |

### Step 5: /health を書く（12分）

アプリとデータベースが動いているかを確かめる URL `/health` を書きます。

本番で画面が開かないとき、原因はいくつか考えられます。アプリが起動していない、アプリは動いているがデータベースにつながらない、開いた画面のコードに誤りがある、などです。`/health` は、ログインせずに開くだけで、はじめの 2 つを見分けられるようにします。このように、サーバーが動いていて返事ができるかを外から決まった URL で確かめることを、ヘルスチェックと呼びます。

| `/health` を開いた結果 | 分かること |
|------|------|
| `{"status": "ok"}`（200） | アプリが動いていて、データベースにもつながっている |
| `{"database": "unavailable", "status": "error"}`（503） | アプリは動いているが、データベースにつながらない |
| 画面が出ない | アプリが起動していないか、`/health` の無い前の版が動いている |

```mermaid
sequenceDiagram
    participant B as ブラウザ
    participant F as Flask の /health
    participant D as データベース
    B->>F: GET /health
    F->>D: SELECT 1
    D-->>F: 1
    F-->>B: 200 {"status": "ok"}
```

`app/routes/main.py` に足します。

```python
# filepath: app/routes/main.py
# ◆ import の後に追加
from app import db
# ◆ index の後に追加
@main_bp.route("/health")
def health():
    # Render のヘルスチェック（render.yaml の healthCheckPath）。ログインせずに叩かれ、
    # 2xx 以外が続くと新しいデプロイに切り替わらない
    try:
        db.session.execute(db.text("SELECT 1"))
    except Exception as e:
        current_app.logger.error(f"ヘルスチェックで DB に接続できませんでした: {e}")
        return {"status": "error", "database": "unavailable"}, 503
    return {"status": "ok"}, 200
```

`# ◆` の行は打ちません。足す場所は 2 か所です。

| 足す行 | 場所 |
|------|------|
| 空行と `from app import db` | ファイルの上の `from flask import …` の行の下 |
| `@main_bp.route("/health")` から最後の `return` まで | `index` の関数の下に 2 行空けて |

コードのコメントにある「`render.yaml` の healthCheckPath」は、Render に「この URL で新しい版の調子を確かめて」と伝える設定の名前です。Day 24 のコメントの説明で見たとおり、あなたの `render.yaml` にこの行はありません。このコメントは、その行がある形に合わせて書かれたものです。あなたのアプリでは、`/health` は自分で開いて確かめるための URL として使います。コメントの「ログインせずに叩かれ」の「叩く」は、プログラムの世界のくだけた言い方で、URL を開かれる（リクエストを送られる）ことです。ここでは「Render からログインせずにこの URL を開かれ」の意味です。

`@login_required` を付けていないのには理由があります。ログインを求めると、ログインしていない人にはログイン画面へ送る `302` が返ります。それではデータベースが止まっていても止まっていなくても同じ返事になり、調子を見分けられません。ログインできない状態（データベースが止まっていてログインの照らし合わせができないとき）でも開けるように、ログインを求めません。

| 返事の番号 | Render の受け取り方 |
|------|------|
| 200 番台・300 番台 | 正常。新しい版に切り替える |
| 400 番台・500 番台 | 異常。15 分たっても正常にならなければ新しい版を取りやめて前の版を動かし続ける |

Day 24 で書いた `render.yaml` にはこの設定がありません。だから今のあなたの本番では Render が `/health` を自分から開くことはありません。開くのはあなたです。

`@login_required` を付けていないのには理由があります。ヘルスチェックをする人や道具はログインせずにこの URL を開きます。ログインを求めるとログイン画面へ送る `302` が返ります。上の表のとおり Render は 300 番台を正常と受け取ります。データベースが止まっていても「正常」と判断されてしまいます。

`SELECT 1` は「1 を返して」とだけ頼む短い SQL の文です。表を読まないので速く終わります。返事が来ればデータベースにつながっていると分かります。`db.text(…)` は文字で書いた SQL を SQLAlchemy に渡すときの包み方です。包まずに `"SELECT 1"` を渡すと SQLAlchemy が受け付けません。

つながらなかったときは `except` の中に来ます。ログに理由を残して `503` を返します。503 は「今は応じられない」の番号です。Day 7 の 500 はプログラムの誤りの番号です。データベースが止まっているときの返事には 503 を使います。

`except Exception` はどんな種類の例外でも受け止める書き方です。多くの場面では受け止める例外の種類を絞ります。ここでの目的は理由を問わず「データベースが使えない」と答えることです。だから全部を受け止めてログに理由を残します。

ビュー関数が返した辞書を Flask は JSON（プログラムどうしでやり取りするための `{"キー": 値}` の形の文字の書き方）に直して返します。`, 200` と `, 503` は返事の番号です。

#### 確認方法

```text
poetry run flask run --debug
```

ログアウトした状態で `http://127.0.0.1:5000/health` を開きます。

```text
{
  "status": "ok"
}
```

この形の文字が出れば、正しく動いています。Chrome や Edge では、上に `Pretty-print` のチェック欄が付くことがあります。Pretty-print は「見やすく整えて出す」という意味の英語です。チェックが付いていれば上のように改行と字下げを付けて出し、外すと `{"status":"ok"}` のように 1 行で出します。どちらでも中身は同じなので、チェックはそのままで構いません。ログインしていなくても開けることが、この URL の大事な点です。

ターミナルには次の 1 行が増えます。

```text
127.0.0.1 - - [31/Oct/2026 07:11:54] "GET /health HTTP/1.1" 200 -
```

確かめたら Ctrl+C で止めます。

データベースにつながらないときの `503` は手元では試しません。`instance/site.db` を消すとこれまでのデータも消えるからです。作者が確かめたときは開けない場所の SQLite を `DATABASE_URL` に指定しました。そのときは `503` と `{"database": "unavailable", "status": "error"}` が返りました。

#### 確認ポイント

- ログアウトした状態で `/health` を開くと `"status": "ok"` が出る
- ターミナルの行の最後の番号が `200` になっている

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `/health` が `{"database": "unavailable", "status": "error"}` を返す。ターミナルには `ヘルスチェックで DB に接続できませんでした: name 'db' is not defined` が出る | `from app import db` の行が無い。`db` が無いことも `except` に受け止められて 503 になる | ファイルの上に `from app import db` を足す |
| `/health` が `{"database": "unavailable", "status": "error"}` を返す。ターミナルには `ヘルスチェックで DB に接続できませんでした: Textual SQL expression 'SELECT 1' should be explicitly declared as text('SELECT 1')` が出る | `db.text(…)` で包まずに `"SELECT 1"` を渡している。データベースは動いている。SQLAlchemy が断ったことも `except` に受け止められて 503 になる | `db.session.execute(db.text("SELECT 1"))` に直す |
| `/health` を開くとログイン画面へ送られる | `@login_required` を付けた | `health` の上の `@login_required` の行を消す |
| `404 ページが見つかりません` | `@main_bp.route("/health")` の綴りが違う | `"/health"` に直す |

### Step 6: flask run で画面を開いて確かめる（10分）

2 人のユーザーでダッシュボードを開きます。人によって数が変わることを確かめます。

```text
poetry run flask run --debug
```

#### ログインしないで開く

ログアウトした状態で `http://127.0.0.1:5000/dashboard` を開きます。最後の `/` を付けずに打ちます。

ログイン画面へ送られて黄色の枠で「このページにアクセスするにはログインが必要です。」が出ます。ターミナルには次の 3 行が増えます。

```text
127.0.0.1 - - [31/Oct/2026 07:11:52] "GET /dashboard HTTP/1.1" 308 -
127.0.0.1 - - [31/Oct/2026 07:11:52] "GET /dashboard/ HTTP/1.1" 302 -
127.0.0.1 - - [31/Oct/2026 07:11:52] "GET /login?next=/dashboard/ HTTP/1.1" 200 -
```

1 行目の `308` は Flask が `/dashboard` を `/dashboard/` へ送り直した返事です。2 行目の `302` は `@login_required` がログイン画面へ送った返事です。`next=/dashboard/` にはログインの後に戻る先が入っています。

#### hanako で開く

そのまま hanako でログインすると `next` の URL に従ってダッシュボードが開きます。「今日のゴール」の画像と同じ画面です。

「あなたのタスク」の一覧でタスクの名前を押すとそのタスクの詳細画面が開きます。「プロジェクト進捗」の右の「すべて見る」はプロジェクト一覧へ、「あなたのタスク」の右の「すべて見る」はタスク一覧へ進みます。

#### taro で開く

ログアウトして taro でログインします。もう一度 `/dashboard/` を開きます。

![taro のダッシュボード。いちばん上の完了率は 0% で帯は灰色のまま、その下に「プロジェクト 1」「総タスク数 1」「完了タスク 0」「未完了タスク 1」のカード](./screenshots/day28/dashboard-taro.png)

同じ URL なのに数が hanako と違います。ビュー関数は `current_user.id` を渡します。Step 2 の問い合わせはすべて `assignee_id == user_id` で絞っています。だから人によって数が変わります。

`社内ポータルの改修（第2期）`には hanako のタスクもありますが、taro の画面では完了率も、下のプロジェクト進捗の帯も `0%` です。taro が担当のタスク 1 件のうち、完了が 0 件だからです。進み具合は、プロジェクト全体ではなく自分の担当の分だけで数えています。

#### /health を開く

ログアウトして `http://127.0.0.1:5000/health` を開きます。`"status": "ok"` が出ることをもう一度確かめます。確かめたら Ctrl+C で止めます。

#### 確認ポイント

- ログインしていないと `/dashboard/` はログイン画面へ送られる
- 2 人目のユーザーで `/dashboard/` を開くと数が 1 人目と変わる
- ログアウトした状態で `/health` を開くと `"status": "ok"` が出る

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| 2 人の数が同じになる | Step 2 の問い合わせの `user_id` を、決まった数（`1` など）に書き換えている | `Task.assignee_id == user_id` の形に戻す |
| taro のカードの数がすべて `0` | taro が担当のタスクが無い | ナビの「タスク」の「新しいタスク」で、担当者を taro にしたタスクを 1 つ作ってから開き直す |

### Step 7: commit・push して Render の自動デプロイを待ち、/health を開く（5分）

今日の変更を記録して GitHub に送ります。送ると Render が新しいコードで本番を作り直します。

Day 24 で本番に載せられず、「本番に載せられないときの進め方」で手元に切り替えた人は、`git push` までを打ち、下の「確認方法」の本番の URL を開くところから後は飛ばします。

```text
git status
```

```text
On branch main
Your branch is up to date with 'origin/main'.

Changes not staged for commit:
  (use "git add <file>..." to update what will be committed)
  (use "git restore <file>..." to discard changes in working directory)
	modified:   app/__init__.py
	modified:   app/routes/main.py

Untracked files:
  (use "git add <file>..." to include in what will be committed)
	app/core/dashboard_service.py
	app/routes/dashboard.py
	app/templates/dashboard/

no changes added to commit (use "git add" and/or "git commit -a")
```

```text
git add .
git commit -m "ダッシュボードと /health を足す"
git push
```

```text
[main ec62c12] ダッシュボードと /health を足す
 5 files changed, 192 insertions(+)
 create mode 100644 app/core/dashboard_service.py
 create mode 100644 app/routes/dashboard.py
 create mode 100644 app/templates/dashboard/index.html
```

`[main` の後ろの 7 文字はあなたの画面では違う文字になります。

```mermaid
flowchart LR
    A["git push"] --> B["GitHub の main"]
    B -->|autoDeploy: true| C["Render が build し直す"]
    C --> D["startCommand の flask db upgrade<br>（今日は足す表も列も無い）"]
    D --> E["gunicorn が新しい版で起動"]
    E --> F["ブラウザで本番の /health を開いて確かめる"]
```

公開のときに書いた `render.yaml` の `autoDeploy: true` が、push のたびに Render を作り直しに向かわせます。今日はモデルを変えていないので、`flask db upgrade` はデータベースを変えずに次へ進みます。新しい版が動き始めたかは、今日作った `/health` を自分で開いて確かめます。

#### 確認方法

本番の URL（`https://` から始まり `.onrender.com` で終わるもの）の最後に `/health` を足して開きます。この教材を作るときには Render の画面と本番の URL での表示そのものは確かめられていません。手元で確かめた動きから次のように判断します。

| 画面 | 動いている版 |
|------|------|
| `{"status":"ok"}` | 今日の版。データベースにもつながっている |
| `404 ページが見つかりません` | 前の版。数分待って開き直す |

本番は `--debug` を付けずに動きます。JSON は改行の無い 1 行で返ります。手元と見た目が違っても中身が同じなら正しく動いています。

Render の無料のプランでは 15 分のあいだ誰も開かないと Web サービスが止まります（Day 24）。止まった後の最初の 1 回は動き出すまで 1 分ほど待たされます。その間は Render の読み込み中の画面が出ます。すぐに `/health` の返事が来なくても 1 分ほど待ってから判断します。

本番に登録したユーザーでログインして URL の最後を `/dashboard/` にします。本番のデータで数えたダッシュボードが出ます。本番のデータベースは手元の `instance/site.db` とは別のものです。数は手元と違います。

#### 確認ポイント

- `git commit` の出力に `5 files changed, 192 insertions(+)` が出る
- 本番の URL の `/health` を開くと `{"status":"ok"}` が出る

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| 10 分以上待っても本番の `/health` が 404 のまま | Render の作り直しが失敗し、前の版が動き続けている | Render のダッシュボードでサービスのログを開き、いちばん上のエラーの行を読む。赤い色で見つからなければ、`Traceback` か `Error` を含む行を探す。手元の `poetry run flask run --debug` で `/health` が開けるかも確かめる |
| 本番の `/health` が `{"database":"unavailable","status":"error"}` | 本番のアプリが PostgreSQL につながっていない | Render のダッシュボードで、データベースが動いているかと、サービスの環境変数に `DATABASE_URL` があるかを確かめる |
| `fatal: The current branch main has no upstream branch.` | `git push` の送り先が決まっていない | `git push -u origin main` を打つ |

## 今日手に入れたもの

`/dashboard/` を開くと自分が担当のタスクの数・完了の数・未完了の数とプロジェクトごとの進み具合が出るようになりました。数はどれもデータベースの中で数えています。受け取るのは結果の数だけです。

`/health` は、ログインせずに開けてデータベースにつながっているかを返します。本番で画面が開かないときに、アプリとデータベースのどちらで止まっているかを、この URL で見分けられます。

## 今日学んだ用語

| 用語 | 意味 |
|------|------|
| ダッシュボード | 自分に関係する数と一覧をひと目で見られるようにまとめた画面 |
| 集計 | 行を 1 件ずつ取り出さずにデータベースの中で数えたり足したりすること |
| `func.count` / `func.sum` | SQL の `count`（行の数）と `sum`（値の合計）を呼ぶ SQLAlchemy の書き方 |
| `case((条件, 1), else_=0)` | 行ごとに「条件に合えば 1、合わなければ 0」の値を作る |
| `group_by` | 同じ値の行を 1 つの組にまとめて組ごとに数えられるようにする |
| `join`（結合） | 決めた列の値が合う行どうしで 2 つの表を横につなげる |
| `db.session.scalar` | 問い合わせの結果の最初の値を 1 つだけ返す |
| 名前付きタプル（`namedtuple`） | 名前で中身を取り出せる、書き換えられない値の組 |
| シードデータ | 空のデータベースに最初に入れておく試すためのデータ |
| ヘルスチェック | サーバーが動いていて返事ができるかを外から決まった URL で確かめること |
| `healthCheckPath` | `render.yaml` に書ける Render の設定。書いた URL を Render が新しい版のヘルスチェックに使う |
| JSON | プログラムどうしでやり取りするための `{"キー": 値}` の形の文字の書き方 |
| 503 | 「今は応じられない」を表す返事の番号 |

## 理解チェック

今日書いたコードと画面に出た結果を思い出しながら答えてみてください。答えは各問のすぐ下にあります。

**Q1. 完了の数を `len(current_user.assigned_tasks)` のように Python で数えずに `func.count` でデータベースへ数えさせたのはなぜですか。**

A. Python で数えると数える前に全部の行の中身をデータベースから読み出すからです。`func.count` ならデータベースは数を 1 つ返すだけです。タスクが増えても受け取る量は変わりません。

**Q2. taro のダッシュボードで、`社内ポータルの改修（第2期）`の帯が `0%` だったのはなぜですか。このプロジェクトには完了したタスクがあります。**

A. `_get_project_progress` は `Task.assignee_id == user_id` で taro が担当の行だけを残してから `group_by` で数えているからです。「印刷所に入稿する」と「先月号の感想を集める」は hanako の担当です。taro の組には入りません。

**Q3. `/health` に `@login_required` を付けないのはなぜですか。**

A. 付けると、ログインしていない人にはログイン画面へ送る `302` が返り、データベースが止まっていても動いていても同じ返事になるからです。`/health` は、ログインせずに開いて、アプリとデータベースが動いているかを見分けるための URL です。データベースが止まってログインできないときにも開けなければ役に立ちません。

## 次回予告

明日の Day 29 では作業の統計と週ごとのレポートの画面を作ってナビを仕上げます。

今日のダッシュボードはアドレスバーに URL を打たないと開けませんでした。明日はナビに「ダッシュボード」のリンクを足します。ログインした人がいつでも開けるようになります。

---

## 次に読むもの

- 前の日: [Day 27](./day27_横断検索.md)
- 次の日: [Day 29](./day29_作業レポートとナビの仕上げ.md)
- 最初の日: [Day 1](./day01_ターミナルを開きPythonを入れて値と変数を試す.md)

<!-- textlint-disable ja-technical-writing/ja-no-mixed-period, ja-technical-writing/no-doubled-conjunction, ja-technical-writing/no-exclamation-question-mark -->

---

## 奥付

| | |
|---|---|
| タイトル | Day 28: ダッシュボードと /health |
| 著者 | 磯貝光佑 |
| 版 | 第1版（2026年10月31日） |

© 2026 磯貝光佑

本書は購入者個人の利用に限ります。本書に掲載されたコードの写経、および自分のプロジェクトへの転用・改変は自由です。本書（PDF・Markdown）および付属コードの再配布・転売・第三者との共有は、形態を問わず禁止します。

<!-- textlint-enable ja-technical-writing/ja-no-mixed-period, ja-technical-writing/no-doubled-conjunction, ja-technical-writing/no-exclamation-question-mark -->
