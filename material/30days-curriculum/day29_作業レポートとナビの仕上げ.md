# Day 29: 作業レポートとナビの仕上げ

Day 26 でタスクに作業時間を記録できるようになりました。その後の Day で、キーワードでタスクを探す検索画面（`/search/`）と、数をまとめて見せるダッシュボード（`/dashboard/`）も作りました。ただ、この 2 つの画面はナビにリンクが無く、URL を打たないと開けません。

今日は機能を作る最後の Day です。自分の仕事の進み具合を数字で見る「作業レポート」の画面を作り、ナビからダッシュボード・レポート・検索へ 1 回で移れるようにします。

## 今日のゴール

Day 29 を終えると、ナビの「レポート」から作業レポートが開きます。自分が担当しているタスクの数・完了した数・完了率・作業時間の合計が並び、完了率は横に伸びる棒でも見えます。「今週のレポート」では、今週作ったタスクと今週完了したタスクの数を比べられます。

![作業レポートの画面。ナビにレポートのリンクと検索の欄があり、本文に総タスク数 3 件・完了率 33.3%・作業時間 1:30 の白いカードと、完了率の緑の棒が並ぶ](./screenshots/day29/report.png)

- [ ] レポートの 2 つのビュー関数を書く
- [ ] 作業レポートの画面と、今週のレポートの画面を書く
- [ ] `report_bp` をアプリに登録する
- [ ] ナビにダッシュボード・レポートのリンクと検索の入力欄を足す
- [ ] ブラウザで通して試し、commit・push して本番にも届ける

## なぜこれをやるのか

タスクの一覧は 1 件ずつの中身を見る画面です。「今週は作ったタスクに対してどれだけ終えられたか」は一覧を上から眺めるだけでは分かりません。確かめるにはタスクを条件ごとに数えて比べる画面が要ります。

作業レポートは、その数えた結果を 2 つの画面に分けて出します。

| 画面 | URL | 数える範囲 |
|------|-----|-----------|
| 作業レポート | `/report/` | 担当者が自分のタスク全部 |
| 今週のレポート | `/report/weekly` | 今週の月曜日から今までに作ったタスクと、完了したタスク |

もう 1 つの仕事はナビの仕上げです。今日でアプリの画面はすべてそろいます。ナビに入口が無い画面は、URL を覚えている人にしか使えません。ナビにリンクを足して、どの画面からでも 1 回の操作で移れるようにします。

### 新しく学ぶ概念

今日は新しい概念を足しません。前の Day までに使った道具を組み合わせます。

| 使う道具 | 今日の使いどころ |
|---------|-----------------|
| Blueprint（ルートのまとまり）と `url_prefix` | `/report/` で始まる 2 つの URL をまとめる |
| `db.select` と `filter` | 担当者・作成者・日時で、数える範囲を絞る |
| `func.count`（データベースの中で件数を数える関数） | 今週作ったタスクと、今週完了したタスクを数える |
| テンプレートフィルター `format_time` | 分の数を `1:30` の形に直す |
| `method="GET"` のフォーム | ナビの検索欄から、検索画面へキーワードを渡す |

## 実装ステップ一覧

| ステップ | 作業内容 | 所要時間 |
|---------|---------|---------|
| Step 1 | レポートのビューを書く | 34分 |
| Step 2 | 統計画面を書く | 15分 |
| Step 3 | 週次レポート画面を書く | 16分 |
| Step 4 | report_bp を登録する | 9分 |
| Step 5 | ナビにダッシュボード・レポート・検索を足す | 11分 |
| Step 6 | flask run で画面を開いて確かめる | 10分 |
| Step 7 | commit・push して Render の自動デプロイを待ち、本番でレポートを開く | 5分 |

**合計時間**: 約 100 分です。

表の分は手を動かす時間です。エラーを直す時間として 10 分ほどを足してください。全部で約 110 分です。2 回に分けるなら、Step 3 の確認が終わったところで区切ると、続きを始めやすくなります。

### Step 1: レポートのビューを書く（34分）

レポートの 2 つの URL に応える、ビュー関数を書きます。数を数える仕事はビュー関数に集め、テンプレートは届いた数を並べるだけにします。テンプレートの中で数えると、同じ数を別の画面で使うとき、数え方を 2 か所で書くからです。

`app/routes` の中に `report.py` を新しく作ります。

```text
app/
└── routes/
    ├── comment.py
    ├── dashboard.py
    ├── main.py
    ├── project.py
    ├── report.py   ← 今日作る
    ├── search.py
    ├── task.py
    └── user.py
```

83 行あるので、6 つのコードに分けて書きます。前の 4 つは作業レポートの `index`、後の 2 つは今週のレポートの `weekly_report` の分です。

#### Blueprint を作る

```python
# filepath: app/routes/report.py
from datetime import datetime, timedelta

from flask import Blueprint, render_template
from flask_login import current_user, login_required
from sqlalchemy import func

from app import db
from app.models.task import Task, TaskStatus

# Blueprint（機能のまとまり）を作成
report_bp = Blueprint("report", __name__, url_prefix="/report")
```

`url_prefix="/report"` を付けたので、この Blueprint のルートの URL は全部 `/report` で始まります。`@report_bp.route("/")` は `/report/`、`@report_bp.route("/weekly")` は `/report/weekly` になります。

`func` は、SQL の関数（データベースの中で動く計算）を Python から呼ぶための入口です。下の今週のレポートで、件数を数える `func.count` に使います。

#### 自分のタスクを取り出す

`report_bp = …` の行の下に、空行を 2 つ空けて足します。

```python
# filepath: app/routes/report.py
# ◆ report_bp を置き換え
# Blueprint（機能のまとまり）を作成
report_bp = Blueprint("report", __name__, url_prefix="/report")


@report_bp.route("/")
@login_required
def index():

    # === 基本統計の計算 ===

    # 自分が担当しているタスクを取得
    my_tasks = (
        db.session.execute(db.select(Task).filter_by(assignee_id=current_user.id))
        .scalars()
        .all()
    )
```

`# ◆ report_bp を置き換え` は「`report_bp = …` の行と、そのすぐ上のコメントの行を、このコードで置き換える」という印です。この行は打ちません。コードの最初の 2 行は今ある行と同じなのでそのまま残し、その下に空行を 2 行あけて `@report_bp.route("/")` から書きます。字下げの無い所に書く関数の前後は空行を 2 つ空けるのが、Python の書き方の決まりです。

`@login_required` があるので、ログインしていない人がこの URL を開くと、ログイン画面に移されます。レポートは「自分の」数を出す画面なので、誰なのかが分からない人には出せません。

`my_tasks` には、担当者が自分のタスクが `.all()` でリストになって入ります。この後の 2 つのコードで、このリストから数を作ります。

#### 件数と完了率を計算する

`index` を置き換えて、`my_tasks` を作る行の下に計算を足します。

```python
# filepath: app/routes/report.py
# ◆ index を置き換え
# ...
        .all()
    )

    # 基本統計を計算
    total_tasks = len(my_tasks)
    done_tasks = len([t for t in my_tasks if t.status == TaskStatus.DONE])

    # 完了率を計算（0で割らないように注意）
    completion_rate = 0
    if total_tasks > 0:
        completion_rate = round((done_tasks / total_tasks) * 100, 1)
```

`# ...` は「ここまでの行はそのまま」という印です。`.all()` と `)` の 2 行は今ある行で、足す場所の目印です。

#### 日付と作業時間を足して画面に渡す

もう一度 `index` を置き換えて、完了率の計算の下に残りの 2 つの数と `return` を足します。

```python
# filepath: app/routes/report.py
# ◆ index を置き換え
# ...
        completion_rate = round((done_tasks / total_tasks) * 100, 1)

    # 今日の日付
    today = datetime.now().strftime("%Y年%m月%d日")

    # 作業時間の合計（time_spent は分で記録している）
    total_work_minutes = sum(task.time_spent or 0 for task in my_tasks)

    return render_template(
        "report/dashboard.html",
        total_tasks=total_tasks,
        done_tasks=done_tasks,
        completion_rate=completion_rate,
        today=today,
        total_work_minutes=total_work_minutes,
    )
```

`completion_rate = round(…)` の行が目印です。`return render_template(…)` で、作った 5 つの数に名前を付けて Step 2 のテンプレートへ渡します。`=` の左がテンプレートの中で使う名前、右がこの関数の中の変数です。

| 変数 | 作り方 | 例 |
|------|-------|----|
| `total_tasks` | `len(my_tasks)`。`len()` はリストの長さ（入っている数）を返す | `3` |
| `done_tasks` | ステータスが完了のタスクだけを集めたリストの長さ | `1` |
| `completion_rate` | 完了の数 ÷ 全部の数 × 100 を、`round(…, 1)` で小数第 1 位に丸める | `33.3` |
| `today` | 今の日時を `strftime` で `2026年10月31日` の形の文字に直す | `"2026年10月31日"` |
| `total_work_minutes` | 全タスクの `time_spent`（分）を `sum()` で足す | `90` |

`[t for t in my_tasks if t.status == TaskStatus.DONE]` は内包表記（`for` で取り出しながら新しいリストを作る書き方）です。`if` に合うタスクだけが残ります。

`if total_tasks > 0:` の行が無いと、担当のタスクが 0 件の人で `0 / 0` を計算してしまいます。Python は 0 で割ると `ZeroDivisionError` で止まるので、0 件のときは割り算をせず、完了率を `0` のままにします。

`sum()` は、並んだ数を全部足す関数です。`time_spent or 0` の `or 0` は、`time_spent` が空（`None`）の行を `0` として足すための書き方です。`None` を足し算に混ぜると `TypeError` で止まります。

```mermaid
flowchart TD
    A["my_tasks（担当が自分のタスクのリスト）"] --> B["len → total_tasks"]
    A --> C["完了だけ集めて len → done_tasks"]
    A --> D["time_spent を sum → total_work_minutes"]
    B --> E{"total_tasks > 0 ?"}
    C --> E
    E -->|はい| F["round(done ÷ total × 100, 1)"]
    E -->|いいえ| G["0 のまま"]
```

1 回取り出したリストから、3 つの数を作っています。データベースに 1 回聞けば済むので、数ごとに聞き直すより手間が少なくなります。

#### 今週のレポートのビュー関数の骨組み

`index` の下に足します。

```python
# filepath: app/routes/report.py
# ◆ index の後に追加
@report_bp.route("/weekly")
@login_required
def weekly_report():

    # 今週の月曜 0 時を計算（created_at・updated_at と同じ UTC で比べる）
    today = datetime.utcnow()
    monday = today - timedelta(days=today.weekday())
    week_start = monday.replace(hour=0, minute=0, second=0, microsecond=0)

    # 今週作成されたタスク
    tasks_created_this_week = db.session.scalar(
        db.select(func.count(Task.id)).filter(
            Task.created_by == current_user.id, Task.created_at >= week_start
        )
    )

    return render_template(
        "report/weekly.html",
        tasks_created=tasks_created_this_week,
        tasks_completed=tasks_completed_this_week,
        week_start=week_start.strftime("%Y年%m月%d日"),
        today=today.strftime("%Y年%m月%d日"),
    )
```

`tasks_completed_this_week` はこの後のコードブロックで書きます。エディタが名前に波線を引きます。このまま進んでかまいません。

今週の始まりの `week_start` は、3 行で「今週の月曜日の 0 時 0 分」にします。

`today.weekday()` は、その日が月曜日から数えて何日目かを返します。月曜日が `0`、土曜日が `5`、日曜日が `6` です。今日から `weekday()` の日数を引くと、今週の月曜日に戻ります。`timedelta(days=…)` は日数の長さを表す値です。

引くのは日数だけなので、`monday` の時刻は今と同じままです。そこで `monday.replace(hour=0, minute=0, second=0, microsecond=0)` で、時・分・秒・マイクロ秒（100 万分の 1 秒）を 0 に入れ替えます。`replace` は、指定した部分だけを入れ替えた新しい日時を返すメソッドです。

土曜日の 10 月 31 日 7 時 13 分に開いたときの計算です。

| 行 | 変数 | 値 |
|----|------|----|
| `datetime.utcnow()` | `today` | 10月31日（土） 7:13:06 |
| `today.weekday()` | なし | `5` |
| `today - timedelta(days=5)` | `monday` | 10月26日（月） 7:13:06 |
| `monday.replace(hour=0, …)` | `week_start` | 10月26日（月） 0:00:00 |

月曜日に開いたときは `weekday()` が `0` なので、`monday` はその日のままです。`replace` でその日の 0 時になります。

`replace` の行が無いと、`week_start` は月曜日の 7 時 13 分です。月曜日の朝 7 時に作ったタスクは「今週」に入りません。開く時刻によって数が変わってしまうので、時刻を 0 時にそろえます。

`db.select(func.count(Task.id))` は「条件に合う行が何件あるか」をデータベースに数えさせる書き方です。`index` のようにタスクを全部取り出してから `len()` で数えるのと違い、届くのは件数の数 1 つだけです。今週のレポートで要るのは件数だけなので、こちらを使います。

`db.session.scalar(…)` は、結果の 1 つ目の値を 1 つだけ返します。件数は 1 つの数なので、`.scalars().all()` でリストにする必要がありません。

#### なぜ utcnow で数えるのか

`today` は `datetime.now()` ではなく `datetime.utcnow()`（世界標準時、UTC の今の時刻）で取ります。比べる相手の `created_at` と `updated_at` が、UTC で入っているからです。Task のモデルの既定値も、Day 20 の `edit` と完了の切り替えも、`datetime.utcnow()` で時刻を入れました。

比べる 2 つの時刻は、同じ基準でそろえる必要があります。日本時間は UTC より 9 時間進んでいるので、混ぜると 9 時間ずれます。日本時間の 10 月 26 日（月）8 時に作ったタスクで考えます。

| 値 | 中身 |
|----|------|
| タスクの `created_at`（UTC で入る） | 10月25日（日） 23:00 |
| `week_start`（UTC で計算） | 10月26日（月） 0:00 |

`created_at` は `week_start` より前なので、このタスクは今週に入りません。UTC ではまだ日曜日だからです。日本時間で見ると、今週は月曜日の朝 9 時（UTC の月曜 0 時）から始まります。基準を UTC にそろえたので、日本で開いても本番のサーバーで開いても同じ数になります。

#### 今週完了したタスクを数える

`weekly_report` を置き換えて、今週作ったタスクを数えた後に、完了したタスクを数える行を足します。

```python
# filepath: app/routes/report.py
# ◆ weekly_report を置き換え
# ...
            Task.created_by == current_user.id, Task.created_at >= week_start
        )
    )

    # 今週完了したタスク
    tasks_completed_this_week = db.session.scalar(
        db.select(func.count(Task.id)).filter(
            Task.assignee_id == current_user.id,
            Task.status == TaskStatus.DONE,
            Task.updated_at >= week_start,
        )
    )

    return render_template(
# ...
```

2 つの数は、条件の列が違います。

| 数 | 誰の | いつ |
|----|------|------|
| 今週作成したタスク | `created_by`（作った人）が自分 | `created_at`（作った日時）が今週 |
| 今週完了したタスク | `assignee_id`（担当者）が自分で、ステータスが完了 | `updated_at`（最後に変えた日時）が今週 |

タスクの表には「完了した日時」の列がありません。そこで、最後に変えた日時の `updated_at` で代わりに見ています。完了にしたときにも `updated_at` は書き換わるので、今週完了にしたタスクは数に入ります。今週は完了のまま説明だけを直したタスクも、数に入ります。

#### 確認方法

テンプレートと登録がまだなので、ブラウザではまだ開けません。`poetry run flask shell` を打ち、ファイルが読み込めることと、`week_start` の計算を確かめます。`>>>` の後ろを 1 行ずつ打ちます。

```text
>>> from app.routes.report import report_bp
>>> report_bp.name, report_bp.url_prefix
('report', '/report')
>>> from datetime import datetime, timedelta
>>> today = datetime.utcnow()
>>> today.weekday()
5
>>> monday = today - timedelta(days=today.weekday())
>>> monday
datetime.datetime(2026, 10, 26, 7, 13, 6, 129041)
>>> week_start = monday.replace(hour=0, minute=0, second=0, microsecond=0)
>>> week_start
datetime.datetime(2026, 10, 26, 0, 0)
```

1 行目がエラーなく通れば、`report.py` に Python の書き間違いはありません。`weekday()` の数と日時は、試した日によって変わります。上は UTC の土曜日（10 月 31 日 7 時 13 分）に試した結果です。`monday` は月曜日の 7 時 13 分で、`replace` の後の `week_start` は月曜日の 0 時になりました。`datetime.datetime(2026, 10, 26, 0, 0)` の最後の 2 つの `0` が時と分です。秒とマイクロ秒も 0 なので、表示が省かれています。

続けて、ビュー関数の中と同じ条件で数えます。下の 2 か所の `1` は、自分のユーザーの番号です。下の出力は、自分のユーザーが 1 番だった作者の手元で採ったものです。この教材の手順どおりなら、Day 12 の taro が 1 番、Day 13 に登録したはなこが 2 番（Day 23 で見た `user_id` の `2`）なので、2 か所とも `2` にして打ちます。

```text
>>> from sqlalchemy import func
>>> from app.models.task import Task, TaskStatus
>>> db.session.scalar(db.select(func.count(Task.id)).filter(Task.created_by == 1, Task.created_at >= week_start))
4
>>> db.session.execute(db.select(Task).filter_by(assignee_id=1)).scalars().all()
[<Task 1 11月号の原稿を書く>, <Task 2 印刷所に入稿する>, <Task 3 先月号の感想を集める>]
>>> exit()
```

`func.count` の行は数を 1 つだけ返し、`.scalars().all()` の行はタスクのリストを返しました。数とタスクの名前は、前の Day までに作ったタスクによって変わります。

この教材の手順どおりに `2` で打つと、リストは 4 件です。

```text
[<Task 1 11月号の原稿を書く>, <Task 2 印刷所に入稿する>, <Task 3 先月号の感想を集める>, <Task 5 Web版の目次を作る>]
```

作者の出力より 1 件多いのは、Day 27 の「大文字と小文字を区別しない」で作った `Web版の目次を作る` も、担当者が自分だからです。`Task 4` は担当者が taro の `表紙の写真を選ぶ` なので入りません。`1` のまま打つと、taro が担当の `表紙の写真を選ぶ` の 1 件だけが出ます。`func.count` の数は、今週の月曜日より後に作ったタスクの数なので、試した日によって変わります。

#### 確認ポイント

- `from app.routes.report import report_bp` がエラーなく通る
- `report_bp.url_prefix` が `'/report'` になる
- `week_start` が、試した週の月曜日の 0 時（`datetime.datetime(年, 月, 日, 0, 0)` の形）になる

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `ModuleNotFoundError: No module named 'app.routes.report'` | ファイルを `app/routes` の外に作った。または名前が `reports.py` などになっている | `app/routes/report.py` の場所と名前に直す |
| `IndentationError: unexpected indent` | 足した行の頭の空白の数が、関数の中の行とそろっていない | 足した行の頭を、上の `my_tasks = (` と同じ 4 つの空白にそろえる |
| `ImportError: cannot import name 'report_bp' from 'app.routes.report'` | `report_bp = …` の行の名前が違う（`reports_bp` など） | 1 つ目のコードの最後の行と見比べて、`report_bp` に直す |

### Step 2: 統計画面を書く（15分）

`index` が渡す 5 つの数を並べる、作業レポートの画面を書きます。数は表に並べ、完了率だけは横に伸びる棒でも見せます。数字だけより、残りがどれくらいかを一目で比べられるからです。

`app/templates` の中に `report` のフォルダを作り、その中に `dashboard.html` を新しく作ります。

```text
app/
└── templates/
    ├── dashboard/
    │   └── index.html
    └── report/            ← 今日作る
        └── dashboard.html ← 今日作る
```

```html
{# filepath: app/templates/report/dashboard.html #}
{% extends "base.html" %} {% block title %}作業レポート{% endblock %}
{% block content %}
<div class="page">
  <h1 class="page-title">作業レポート</h1>
  <p class="page-subtitle mb-4">{{ today }} の作業状況</p>
  <table class="table stat-table mb-4">
    <tr><th>総タスク数</th><td>{{ total_tasks }} 件</td></tr>
    <tr><th>完了タスク</th><td>{{ done_tasks }} 件</td></tr>
    <tr><th>完了率</th><td>{{ completion_rate }}%</td></tr>
    <tr><th>作業時間</th><td>{{ total_work_minutes|format_time }}</td></tr>
  </table>
  <div class="progress mb-4">
    <div class="progress-bar" style="width: {{ completion_rate }}%">{{ completion_rate }}%</div>
  </div>
  <a href="{{ url_for('report.weekly_report') }}" class="btn btn-primary">今週のレポート</a>
  <a href="{{ url_for('dashboard.index') }}" class="btn btn-outline-secondary">ダッシュボードに戻る</a>
</div>
{% endblock %}
```

見出しの下の `page-subtitle` は、見出しに添える小さな灰色の文の `tokens.css` の class です。表の `stat-table` は配布の `tokens.css` の class で、表の 1 行 1 行を「小さな見出しと大きな数」のタイルにして横に並べます。HTML は項目名（`<th>`）と値（`<td>`）の表のままです。

表の `{{ … }}` の名前は、Step 1 の `render_template(…)` で `=` の左に書いた名前です。

| 画面の行 | テンプレートの書き方 | 出る文字の例 |
|---------|-------------------|-------------|
| 総タスク数 | `{{ total_tasks }} 件` | `3 件` |
| 完了率 | `{{ completion_rate }}%` | `33.3%` |
| 作業時間 | `{{ total_work_minutes\|format_time }}` | `1:30` |

作業時間の `|format_time` は、分の数を `時間:分` の形に直すテンプレートフィルターです。タスクの詳細画面の作業時間と同じフィルターなので、2 つの画面で同じ形に並びます。

`<div class="progress">` と、その中の `<div class="progress-bar">` は、Bootstrap（見た目を整える部品集）の進み具合の棒です。外側の薄い灰色の溝の中で、内側の緑の帯が `width`（幅）の割合まで伸びます。Day 28 のダッシュボードの帯と同じ部品です。色の class は付けていませんが、配布の `tokens.css` が進み具合の帯を緑にそろえています。プロジェクトの詳細（Day 17）の帯は `bg-success`（緑にする class）付きで、色は同じ緑です。

`style="width: {{ completion_rate }}%"` の所に完了率の数が入り、`width: 33.3%` になります。完了率が `0` なら棒は見えず、`100` なら枠いっぱいまで伸びます。数を変えるのはビュー関数で、テンプレートは届いた数を幅に当てるだけです。

下の 2 つのリンクは `url_for('report.weekly_report')` と `url_for('dashboard.index')` で URL を作ります。`report.weekly_report` のドットの前が Blueprint 名の `report`、後ろが関数名の `weekly_report` です。

#### 確認方法

`report_bp` をまだ登録していないので、この画面もまだブラウザでは開けません。テンプレートの書き間違いだけを先に確かめます。`poetry run flask shell` を打ち、次の 1 行を打ちます。

```text
>>> app.jinja_env.get_template("report/dashboard.html")
<Template 'report/dashboard.html'>
>>> exit()
```

`get_template` は、テンプレートを読んで Python が使える形に組み立てます。`{% %}` の閉じ忘れのような書き間違いがあれば、ここでエラーになります。`url_for` の行はまだ動かさないので、登録前の `report.weekly_report` を書いていてもエラーにはなりません。

#### 確認ポイント

- `<Template 'report/dashboard.html'>` が出る

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `jinja2.exceptions.TemplateNotFound: report/dashboard.html` | フォルダの名前が `reports` になっている。またはファイルを `templates` の外に作った | `app/templates/report/dashboard.html` の場所と名前に直す |
| `jinja2.exceptions.TemplateSyntaxError: Unexpected end of template` で始まる文 | 最後の `{% endblock %}` が無い | ファイルの最後の行に `{% endblock %}` があるかを見比べる |

### Step 3: 週次レポート画面を書く（16分）

`weekly_report` が渡す 2 つの数を並べ、比べた結果をひとこと添える画面を書きます。数を並べるだけだと、多いのか少ないのかを読む人が自分で考えることになります。比べた結果を色つきの枠で出せば、開いた瞬間に今週の調子が分かります。

`app/templates/report` の中に `weekly.html` を新しく作ります。

```text
app/
└── templates/
    └── report/
        ├── dashboard.html
        └── weekly.html   ← 今日作る
```

```html
{# filepath: app/templates/report/weekly.html #}
{% extends "base.html" %} {% block title %}今週のレポート{% endblock %}
{% block content %}
<div class="page">
  <h1 class="page-title">今週のレポート</h1>
  <p class="page-subtitle mb-4">{{ week_start }} ～ {{ today }}</p>
  <table class="table stat-table mb-4">
    <tr><th>今週作成したタスク</th><td>{{ tasks_created }} 件</td></tr>
    <tr><th>今週完了したタスク</th><td>{{ tasks_completed }} 件</td></tr>
  </table>
  {% if tasks_completed > tasks_created %}
  <div class="alert alert-success">作成したタスクより多く完了できています。このペースを維持しましょう。</div>
  {% elif tasks_completed == tasks_created %}
  <div class="alert alert-info">作成したタスクと完了したタスクが同じです。</div>
  {% else %}
  <div class="alert alert-warning">作成したタスクが完了したタスクより多くなっています。来週は完了に集中しましょう。</div>
  {% endif %}
  <a href="{{ url_for('report.index') }}" class="btn btn-outline-secondary">基本レポートに戻る</a>
</div>
{% endblock %}
```

`{{ week_start }}` と `{{ today }}` には、Step 1 で `strftime` を通した `2026年10月26日` の形の文字が入ります。テンプレートでは日時の計算をせず、届いた文字を並べるだけです。

真ん中の `{% if %}`・`{% elif %}`・`{% else %}` は、Python の `if`・`elif`・`else` と同じ順に上から調べ、最初に当てはまった 1 つの枠だけを出します。

```mermaid
flowchart TD
    A{"完了 > 作成 ?"} -->|はい| B["緑の枠（alert-success）"]
    A -->|いいえ| C{"完了 = 作成 ?"}
    C -->|はい| D["水色の枠（alert-info）"]
    C -->|いいえ| E["黄色の枠（alert-warning）"]
```

枠の色は `alert-` の後ろの語で決まります。`success` は緑、`info` は水色、`warning` は黄色です。作ったタスクより終えたタスクが少ない週は、黄色の枠で知らせます。

#### 確認方法

`poetry run flask shell` を打ち、Step 2 と同じ確かめ方で `weekly.html` を読みます。

```text
>>> app.jinja_env.get_template("report/weekly.html")
<Template 'report/weekly.html'>
>>> exit()
```

#### 確認ポイント

- `<Template 'report/weekly.html'>` が出る

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `jinja2.exceptions.TemplateSyntaxError: Encountered unknown tag 'elseif'.` で始まる文 | `{% elif %}` を `{% elseif %}` と書いた | `{% elif tasks_completed == tasks_created %}` に直す |
| `jinja2.exceptions.TemplateSyntaxError: Unexpected end of template. Jinja was looking for the following tags: 'endif'.` で始まる文 | `{% endif %}` が無い | 黄色の枠の行の下に `{% endif %}` があるかを見比べる |

### Step 4: report_bp を登録する（9分）

Step 1 で作った `report_bp` を、アプリに登録します。Blueprint は作っただけでは URL になりません。`create_app` の中で `app.register_blueprint(…)` へ渡したとき、Flask が `/report/` と `/report/weekly` を受け付けるようになります。

`app/__init__.py` の `create_app` に 2 行を足します。

```python
# filepath: app/__init__.py
# ◆ create_app を置き換え
# ...
    from app.routes.project import project_bp
    from app.routes.report import report_bp
    from app.routes.search import search_bp
# ...
    app.register_blueprint(task_bp)
    app.register_blueprint(report_bp)
    app.register_blueprint(search_bp)
# ...
```

足すのは `from app.routes.report import report_bp` と `app.register_blueprint(report_bp)` の 2 行です。ほかの 4 行は今ある行で、足す場所の目印です。import の行は、ほかの行と並べて名前の abc 順（`project`・`report`・`search`）にそろえています。

```mermaid
sequenceDiagram
    participant B as ブラウザ
    participant F as Flask
    participant V as report.py の index
    participant DB as データベース
    B->>F: GET /report/
    F->>V: url_prefix の /report と route の / が合う
    V->>DB: 担当が自分のタスクを取り出す
    DB-->>V: タスクのリスト
    V-->>B: report/dashboard.html に数を入れた HTML
```

#### 確認方法

まず、登録した URL の一覧を出します。

```text
poetry run flask routes
```

長い表が出ます。左の列が `report.` で始まる 2 行を探します。

```text
report.index               GET        /report/
report.weekly_report       GET        /report/weekly
```

左がビュー関数の名前（`url_for` に書く名前）、右が URL です。この 2 行があれば、登録できています。

続けて画面を開きます。

```text
poetry run flask run --debug
```

Day 28 の最後にログアウトしたので、はなこ（`hanako@example.com`）でログインして、アドレスバーに `http://127.0.0.1:5000/report/` と打ちます。ナビにはまだ「レポート」がありません。リンクは Step 5 で足します。

「作業レポート」の見出しと、総タスク数・完了タスク・完了率・作業時間の 4 枚の白いカードが横に並べば正しく動いています。この Day の最初の「今日のゴール」の画像と同じ形です（ナビのリンクはまだ少ないままです）。

「今週のレポート」のボタンを押すと `http://127.0.0.1:5000/report/weekly` に移ります。

![今週のレポートの画面。2026年11月02日 ～ 2026年11月08日 の下に今週作成したタスク 4 件・今週完了したタスク 1 件の白いカード。その下に黄色の枠の知らせと、基本レポートに戻るのボタン](./screenshots/day29/weekly.png)

画像は日曜日（`2026年11月08日`）に試したものです。日付の範囲は、試した週の月曜日から今日までになります。件数と枠の色は、あなたが作ったタスクによって変わります。確かめたら Ctrl+C で止めます。

#### 確認ポイント

- `flask routes` に `report.index` と `report.weekly_report` の 2 行が出る
- `/report/` で「作業レポート」、`/report/weekly` で「今週のレポート」の見出しが出る

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `/report/` を開くと「404 ページが見つかりません」の画面 | `app.register_blueprint(report_bp)` の行が無い | `app.register_blueprint(task_bp)` の下に足す。足したら `flask run` を止めて起動し直す |
| `NameError: name 'report_bp' is not defined` | `register_blueprint` の行はあるが、`from app.routes.report import report_bp` の行が無い | `from app.routes.project import project_bp` の下に import の行を足す |
| `werkzeug.routing.exceptions.BuildError: Could not build url for endpoint 'dashboard.index'` で始まる文 | ダッシュボードの `dashboard_bp` を登録していない | `create_app` に `app.register_blueprint(dashboard_bp)` の行があるかを見る。無ければ前の Day のダッシュボードの登録に戻る |

### Step 5: ナビにダッシュボード・レポート・検索を足す（11分）

ナビに 2 つのリンクと、検索の入力欄を足します。今のナビには「プロジェクト」と「タスク」しか無く、ダッシュボード・レポート・検索の画面は URL を打たないと開けません。

`base.html` のナビは `{% block %}` の外にあるので、`ファイルを書き換え（... の行は残す）` の印で書きます。

```html
{# filepath: app/templates/base.html #}
{# ◆ ファイルを書き換え（... の行は残す） #}
{# ... #}
          <ul class="navbar-nav me-auto">
            {% if current_user.is_authenticated %}
            <li class="nav-item"><a class="nav-link" href="{{ url_for('dashboard.index') }}">ダッシュボード</a></li>
            <li class="nav-item"><a class="nav-link" href="{{ url_for('project.list_projects') }}">プロジェクト</a></li>
            <li class="nav-item"><a class="nav-link" href="{{ url_for('task.list_tasks') }}">タスク</a></li>
            <li class="nav-item"><a class="nav-link" href="{{ url_for('report.index') }}">レポート</a></li>
            {% if current_user.is_admin %}
            <li class="nav-item"><a class="nav-link" href="{{ url_for('user.list_users') }}">ユーザー</a></li>
            {% endif %}
            {% endif %}
          </ul>
          {% if current_user.is_authenticated %}
          <form class="d-flex" method="GET" action="{{ url_for('search.index') }}">
            <input class="form-control me-2" type="search" name="keyword" placeholder="タスクを検索" />
          </form>
          {% endif %}
          <ul class="navbar-nav">
{# ... #}
```

足すのは 7 行です。

| 足す行 | 置く場所 |
|-------|---------|
| ダッシュボードの `<li>` | `{% if current_user.is_authenticated %}` の下、「プロジェクト」の上 |
| レポートの `<li>` | 「タスク」の下、`{% if current_user.is_admin %}` の上 |
| `{% if current_user.is_authenticated %}` から `{% endif %}` までの 5 行 | 1 つ目の `</ul>` の下、`<ul class="navbar-nav">` の上 |

ほかの行は今ある行です。上の `<ul class="navbar-nav me-auto">` と下の `<ul class="navbar-nav">` の間を、このコードのとおりに並べます。

検索の欄は `<form method="GET" action="{{ url_for('search.index') }}">` の中にあります。`method="GET"` のフォームは、入力した値を URL の後ろに `?keyword=原稿` の形で付けて、`action` の URL を開きます。検索画面のビュー関数は、もともと URL の `?keyword=` を読んで探す作りです。だからナビの欄は、検索画面へキーワードを渡す入口として、そのまま働きます。

`name="keyword"` の `keyword` が、URL の `?keyword=` の名前になります。ここを `q` などに変えると、検索画面は値を受け取れません。

POST のフォームと違い、`csrf_token` の欄はありません。検索はデータベースを書き換えないので、URL を開くだけで動いてかまわないからです。

```text
ログインしているとき
 Redmine Clone  ダッシュボード  プロジェクト  タスク  レポート  ユーザー   [タスクを検索      ]  はなこ  ログアウト
                └─ 今日足す ─┘                       └ 今日足す ┘  └ 管理者だけ ┘   └── 今日足す ──┘

ログインしていないとき
 Redmine Clone                                                                         ログイン  登録
```

リンクと検索欄は、どれも `{% if current_user.is_authenticated %}` の内側に置きます。ログインしていない人には、開いてもログイン画面に戻される画面へのリンクを見せません。

#### 確認方法

```text
poetry run flask run --debug
```

ログインして `http://127.0.0.1:5000/` を開きます。

![ナビにダッシュボード・プロジェクト・タスク・レポート・ユーザーのリンクと、タスクを検索の入力欄が並ぶ](./screenshots/day29/nav.png)

ナビの左に「ダッシュボード」、「タスク」の右に「レポート」、右側に「タスクを検索」の欄が出れば正しく動いています。「ユーザー」は管理者でログインしたときだけ出ます。

続けて、検索の欄に `原稿` と打って Enter キーを押します。アドレスバーが `http://127.0.0.1:5000/search/?keyword=%E5%8E%9F%E7%A8%BF` の形になります。検索画面では、タイトルか説明に「原稿」を含む自分のタスクが並びます。Day 27 で `原稿` を探したときと同じく、`11月号の原稿を書く`（タイトル）と `表紙の写真を選ぶ`（説明）の 2 件です。`%E5%8E%9F%E7%A8%BF` は、`原稿` の 2 文字を URL で使える文字に置き換えたものです。

![ナビの検索欄から原稿で探した検索画面。作者の手元のデータで撮ったので、1 件見つかりました の下に 11月号の原稿を書く のタスクだけが並ぶ](./screenshots/day29/search.png)

画像は作者の手元のデータで撮ったので、件数があなたの画面と違います。並ぶタスクは、あなたが作ったタスクによって変わります。確かめたら Ctrl+C で止めます。

#### 確認ポイント

- ログインすると、ナビに「ダッシュボード」と「レポート」のリンクと、検索の欄が出る
- 検索の欄に打って Enter キーを押すと、`/search/?keyword=…` の検索画面が開く

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `werkzeug.routing.exceptions.BuildError: Could not build url for endpoint 'report.report'` のように出る | `url_for` に URL や Blueprint の名前だけを書いた | `url_for('report.index')`・`url_for('dashboard.index')`・`url_for('search.index')` に直す |
| 検索の欄で Enter キーを押すと、検索画面に何も入っていない状態で開く | `<input>` の `name` が `keyword` でない | `name="keyword"` に直す |
| ログアウトしているのに、ナビに検索の欄が出る | 検索の `<form>` を `{% if current_user.is_authenticated %}` の外に書いた | `<form>` の上の `{% if %}` と下の `{% endif %}` があるかを見比べる |

### Step 6: flask run で画面を開いて確かめる（10分）

タスクを 1 件完了にして、レポートの数が変わることを確かめます。数がデータベースから毎回数え直されていることが、ここで分かります。

```text
poetry run flask run --debug
```

#### タスクを完了にして数の変化を見る

1. はなこ（`hanako@example.com`）でログインして、ナビの「レポート」を押す。総タスク数・完了タスク・完了率をメモする
2. ナビの「タスク」から、担当者が自分で、まだ完了していないタスクを開く（画像では `印刷所に入稿する`）
3. 「完了にする」を押す。上に緑の枠で `タスクを完了にしました` が出る
4. もう一度ナビの「レポート」を押す

4 では、完了タスクが 1 件増え、完了率と緑の帯が伸びます。総タスク数は変わりません。

![タスクを1件完了にした後の作業レポート。総タスク数 3 件・完了タスク 2 件・完了率 66.7% で、緑の帯が 3 分の 2 まで伸びている](./screenshots/day29/report-after.png)

画像では 3 件のうち完了が 1 件から 2 件に増え、完了率が `33.3%` から `66.7%` に変わりました。Day 28 のダッシュボードの画像（総タスク数 5）とは、撮ったときの作者の手元のデータが違うので、数がそろっていません。あなたの画面では、同じデータベースを数えるので、レポートとダッシュボードの数がそろいます。`index` が、開くたびにタスクを取り出して数え直しているからです。数をどこかに書き残しておく作りではないので、タスクを変えればすぐレポートに出ます。

続けて「今週のレポート」を押します。今週完了したタスクも 1 件増えています。完了にした操作で、そのタスクの `updated_at` が今の日時へ書き換わったからです。

ナビの「ダッシュボード」も押してみます。総タスク数と完了タスクは、レポートと同じ数です。どちらの画面も「担当者が自分」のタスクを数えているからです。

#### ログインしていない人は見られない

右上の「ログアウト」を押し、アドレスバーに `http://127.0.0.1:5000/report/` と打ちます。

ログイン画面に移され、上に `このページにアクセスするにはログインが必要です。` が出ます。アドレスバーは `http://127.0.0.1:5000/login?next=%2Freport%2F` になります。`next=` の後ろは、ログインした後に戻る先の `/report/` です。`@login_required` が、ログインしていない人をここで止めています。

ターミナルには次の 2 行が出ます。

```text
127.0.0.1 - - [31/Oct/2026 07:12:35] "GET /report/ HTTP/1.1" 302 -
127.0.0.1 - - [31/Oct/2026 07:12:35] "GET /login?next=/report/ HTTP/1.1" 200 -
```

`/report/` への返事は `302`（別の URL へ移ってもらう返事）で、ブラウザはすぐ `/login` を開き直しています。確かめたらログインし直し、Ctrl+C で止めます。

#### 確認ポイント

- タスクを 1 件完了にすると、レポートの完了タスクが 1 件増え、完了率と緑の帯が伸びる
- 今週のレポートの「今週完了したタスク」も 1 件増える
- ログアウトして `/report/` を開くと、ログイン画面に移される

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| 完了にしても、レポートの完了タスクが増えない | 完了にしたタスクの担当者が自分ではない | レポートが数えるのは担当者が自分のタスクだけ。担当者が自分のタスクで試す |
| 完了にしても、今週のレポートの「今週作成したタスク」は増えない | 正しい動き。作成の数は、今週作ったタスクの数 | 新しいタスクを 1 件作ると、作成の数が 1 件増える |
| `jinja2.exceptions.UndefinedError: 'total_work_minutes' is undefined` | Step 1 の `render_template(…)` に `total_work_minutes=total_work_minutes` が無い | Step 1 の 4 つ目のコードと見比べる |

### Step 7: commit・push して Render の自動デプロイを待ち、本番でレポートを開く（5分）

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
	modified:   app/templates/base.html

Untracked files:
  (use "git add <file>..." to include in what will be committed)
	app/routes/report.py
	app/templates/report/

no changes added to commit (use "git add" and/or "git commit -a")
```

書き足した 2 つのファイルが `modified`、新しく作ったファイルとフォルダが `Untracked files` に並びます。`app/templates/report/` はフォルダごと 1 行で出ます。中の 2 つのファイルは、次の `git add .` でまとめて記録の対象になります。

```text
git add .
git commit -m "作業レポートとナビの仕上げ"
git push
```

```text
[main 94c2907] 作業レポートとナビの仕上げ
 5 files changed, 129 insertions(+)
 create mode 100644 app/routes/report.py
 create mode 100644 app/templates/report/dashboard.html
 create mode 100644 app/templates/report/weekly.html
```

`[main` の後ろの 7 文字は、あなたの画面では違う文字になります。`git push` の最後には `main -> main` で終わる行が出ます。

```mermaid
flowchart LR
    A["git push"] --> B["GitHub の main"]
    B -->|autoDeploy: true| C["Render が build し直す"]
    C --> D["startCommand の flask db upgrade<br>（今日は足す表も列も無い）"]
    D --> E["gunicorn が新しい版で起動"]
```

公開のときに書いた `render.yaml` の `autoDeploy: true` が、push のたびに Render を作り直しに向かわせます。今日はモデルを変えていないので、`flask db upgrade` はデータベースを変えずに次へ進みます。

#### 確認方法

この教材を作るときには、Render の画面の表示そのものは確かめられていません。`git status`・`git commit`・`git push` の出力は、手元に作った送り先で同じ命令を打って確かめたものです。そのため、本番に届いたかは本番の画面で判断します。

公開のときに開いた本番の URL（`https://` から始まり、`.onrender.com` で終わるもの）を開き、本番に登録したユーザーでログインします。

| ナビ | 動いている版 |
|------|-------------|
| 「プロジェクト」「タスク」から始まり、検索の欄が無い | 前の版。数分待って開き直す |
| 「ダッシュボード」から始まり、「レポート」と検索の欄がある | 今日の版 |

今日の版になったら、ナビの「レポート」を押します。本番のデータベースは手元とは別なので、数は本番で作ったタスクの数になります。本番に担当のタスクが無ければ、総タスク数は `0 件`、完了率は `0%` で、緑の帯は伸びません。Step 1 の `if total_tasks > 0:` があるので、0 件のときは割り算をせず、画面はエラーなく開きます。

#### 確認ポイント

- `git commit` の出力に `5 files changed, 129 insertions(+)` が出る
- 本番のナビに「ダッシュボード」「レポート」と検索の欄が出る
- 本番のナビの「レポート」で作業レポートが開く

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| 10 分以上待っても本番のナビに「レポート」が出ない | Render の作り直しが失敗し、前の版が動き続けている | ダッシュボードでサービスのログを開き、いちばん上のエラーの行を読む。赤い色で見つからなければ、`Traceback` か `Error` を含む行を探す。手元の `poetry run flask run --debug` で同じエラーが出ないかも確かめる |
| 本番のナビにリンクが 1 つも無い | ログインしていない | 右上の「ログイン」から、本番に登録したユーザーでログインする |
| `fatal: The current branch main has no upstream branch.` | 前の Day の `git push` で `-u` を付けなかった | `git push -u origin main` を打つ |

## 今日手に入れたもの

ナビの「レポート」から、自分の仕事の進み具合を数で見られるようになりました。作業レポートは担当のタスクの数・完了の数・完了率・作業時間の合計を出し、今週のレポートは今週作った数と終えた数を比べます。

ナビには「ダッシュボード」「レポート」と検索の欄がそろいました。ログインしていれば、どの画面からでも 1 回の操作で目当ての画面に移れます。

機能を作るのは今日で終わりです。

## 今日学んだ用語

| 用語 | 意味 |
|------|------|
| `len()` | リストの長さ（入っている数）を返す関数 |
| `sum()` | 並んだ数を全部足す関数 |
| `weekday()` | 日時が月曜日から数えて何日目かを返すメソッド。月曜日が `0`、日曜日が `6` |
| 日時の `replace()` | 名前を付けて渡した部分（`hour=0` など）だけを取り替えた日時を作るメソッド |
| `func.count` | データベースの中で、条件に合う行の数を数える SQL の関数 |
| `db.session.scalar()` | 結果の 1 つ目の値だけを返す。件数のような 1 つの数を受け取るときに使う |
| `get_template()` | テンプレートを読んで組み立てる。書き間違いがあればエラーになる |
| `progress` と `progress-bar` | Bootstrap の進み具合の帯。内側の帯が `width` の割合まで伸びる。色の class が無ければ青 |
| `method="GET"` のフォーム | 入力した値を URL の後ろに `?名前=値` の形で付けて開くフォーム |

## 理解チェック

今日書いたコードと、画面に出た結果を思い出しながら答えてみてください。答えは各問のすぐ下にあります。

**Q1. 担当のタスクが 1 件も無い人が作業レポートを開くと、完了率は何になりますか。`if total_tasks > 0:` が無いと何が起きますか。**

A. `0` になります。`if` が無いと `0 / 0` を計算して `ZeroDivisionError` で止まり、画面が開きません。

**Q2. 作業レポートの `index` はタスクを全部取り出してから `len()` で数え、今週のレポートの `weekly_report` は `func.count` でデータベースに数えさせます。なぜ書き方を分けていますか。**

A. `index` は件数のほかに、完了の数と作業時間の合計も作ります。1 回取り出したリストから 3 つの数を作れるので、取り出す形にしています。`weekly_report` が要るのは件数だけなので、数 1 つだけを受け取る `func.count` で足ります。

**Q3. ナビの検索の欄を `name="q"` に変えると、検索画面はどうなりますか。**

A. 送られる URL が `/search/?q=原稿` になります。検索画面のビュー関数は `?keyword=` を読むので、キーワードが届かず、何も探しません。

## 次回予告

明日の Day 30 で、30 日の最後です。新しい機能は作りません。

30 日で作った画面とコードを振り返り、本番の URL で登録からレポートまでを通して操作します。最後に、ここから先に学ぶことを選びます。

---

## 次に読むもの

- 前の日: [Day 28](./day28_ダッシュボードとhealth.md)
- 次の日: [Day 30](./day30_祝賀と総まとめ.md)
- 最初の日: [Day 1](./day01_ターミナルを開きPythonを入れて値と変数を試す.md)

<!-- textlint-disable ja-technical-writing/ja-no-mixed-period, ja-technical-writing/no-doubled-conjunction, ja-technical-writing/no-exclamation-question-mark -->

---

## 奥付

| | |
|---|---|
| タイトル | Day 29: 作業レポートとナビの仕上げ |
| 著者 | 磯貝光佑 |
| 版 | 第1版（2026年10月31日） |

© 2026 磯貝光佑

本書は購入者個人の利用に限ります。本書に掲載されたコードの写経、および自分のプロジェクトへの転用・改変は自由です。本書（PDF・Markdown）および付属コードの再配布・転売・第三者との共有は、形態を問わず禁止します。

<!-- textlint-enable ja-technical-writing/ja-no-mixed-period, ja-technical-writing/no-doubled-conjunction, ja-technical-writing/no-exclamation-question-mark -->
