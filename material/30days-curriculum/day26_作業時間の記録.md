# Day 26: 作業時間の記録

Day 25 で管理者がユーザーを一覧で見て直せるようになりました。タスクの詳細画面の表には Day 19 から「作業時間」の行が並んでいます。ただしその欄はいつ開いても `0:00` のままです。作業時間を書き込む手段がまだどこにも無いからです。

今日はタスクにかけた時間を記録できるようにします。記録の手段は 3 つ用意します。作業を始めるときと終えるときにボタンを押すタイマー、`+30分` のような決まった時間を 1 回で足すボタン、時間を数字で打ち込む画面です。

## 今日のゴール

Day 26 を終えるとタスクの詳細画面に「作業時間」の欄が出ます。「開始」を押すとタイマーが動きます。「停止」を押すと経った分だけ作業時間が増えます。`+30分` のボタンや作業時間の記録画面からも時間を足せます。

![タスクの詳細画面。上に「タイマーを開始しました」のお知らせ、見出しの横に進行中の札、作業時間の欄に作業中の時刻と停止・+30分・+1時間・+2時間・作業時間を記録のボタンが並ぶ](./screenshots/day26/timer-running.png)

- [ ] タイマーを動かす `start_timer` と止める `stop_timer` を Task のモデルに足す
- [ ] 時間の数を打つフォームと選択肢から選ぶフォームを書く
- [ ] 作業時間の記録・決まった時間の追加・タイマーの開始と停止の 4 つのビュー関数を書く
- [ ] 作業時間の記録画面を作ってタスクの詳細画面に作業時間の欄を足す
- [ ] ブラウザでタイマーとボタンを試してから commit・push して本番にも届ける

## なぜこれをやるのか

タスクには `estimated_hours`（見積もりの時間）の列があります。見積もりと比べる相手は実際にかかった時間です。実際の時間が残っていないと「この種類の仕事は見積もりの倍かかる」といった振り返りができません。

実際の時間を入れる列は Task のモデルに最初から用意してあります。

| 列 | 型 | 今日の使い方 |
|----|----|-------------|
| `time_spent` | `Float`（小数） | 作業時間の合計を **分** で持つ。何も記録していなければ `0` |
| `start_at` | `DateTime`（日時） | タイマーを動かした時刻。止まっていれば `None` |

時間の単位を分にそろえておくのが今日の要です。3 つの手段はどれも最後に `time_spent` へ分の数を足します。

```mermaid
flowchart LR
    A["開始 → 停止<br>（タイマー）"] -->|経った分| D["task.time_spent<br>（分の合計）"]
    B["+30分 などのボタン"] -->|30・60・120| D
    C["作業時間の記録画面<br>（時間の数を打つ）"] -->|時間 × 60| D
    D -->|format_time| E["画面の 2:30"]
```

画面に出すときはテンプレートフィルター `format_time`（Day 17）が分の数を `2:30`（2 時間 30 分）の形に直します。表の作業時間の行は今日何もしなくても正しい合計を出すようになります。

### 新しく学ぶ概念

今日は新しい仕組みを足しません。前の Day までに使った下の表の道具を作業時間に当てはめます。新しく出てくるのは `timedelta` や `FloatField` のような小さな道具です。最後の「今日学んだ用語」の表に 7 つ並べました。

| 使う道具 | 前に使った Day | 今日の使いどころ |
|---------|---------------|-----------------|
| モデルのメソッドと `db.select` | Day 9 | タイマーを動かす人の、ほかのタスクのタイマーを探して止める |
| フォームクラス（`AppForm`・validators・`choices`） | Day 11 | 時間の数の入力と、選択肢から選ぶ入力を作る |
| 権限のヘルパー関数 `_can_edit_task` | Day 19 | 作業時間を記録してよい人を、タスクを直してよい人と同じにする |
| `csrf_token()` を入れた POST のフォーム | Day 18 | 「開始」「停止」と `+30分` のボタンを作る |

## 実装ステップ一覧

| ステップ | 作業内容 | 所要時間 |
|---------|---------|---------|
| Step 1 | タイマーのメソッドを足す | 18分 |
| Step 2 | 作業時間のフォームを書く | 20分 |
| Step 3 | 作業時間のビューを書く | 36分 |
| Step 4 | 作業時間の画面を書く | 19分 |
| Step 5 | タスク詳細に作業時間欄を足す | 18分 |
| Step 6 | flask run で画面を開いて確かめる | 10分 |
| Step 7 | commit・push して Render の自動デプロイを待つ | 5分 |

**合計時間**: 約 126 分です。

表の分は手を動かす時間です。エラーを直す時間として 10 分ほどを足してください。全部で約 136 分です。2 時間を少し超えます。2 回に分けるなら Step 3 の確認が終わったところで区切ると続きを始めやすくなります。

### Step 1: タイマーのメソッドを足す（18分）

タイマーを動かす `start_timer` と止める `stop_timer` を Task のモデルに足します。決まりをビュー関数ではなくモデルのメソッドに書く理由は 2 つです。1 つは画面を作る前でもこの Step の `flask shell` から試せることです。もう 1 つは `start_timer` が別のタスクの `stop_timer` を呼んで止めるときの計算を使い回せることです。

決まりは次の 3 つです。

1. もう動いているタイマーの「開始」は何もしない
2. 1 人が同時に動かせるタイマーは 1 つ。別のタスクで「開始」を押したら前のタスクのタイマーを止めてそれまでの分を記録する
3. 「停止」では動かした時刻から今までの分を `time_spent` に足す

#### タイマーを動かす

`app/models/task.py` の `class Task` の中に足します。場所は `return TaskPriority(self.priority).badge_color` の行の下です。次の `@property` の行より上に入れます。

```text
    @property
    def priority_badge_color(self) -> str:
        return TaskPriority(self.priority).badge_color
                                         ← 空行を 1 行あける
    def start_timer(self, user_id: int) -> None:   ← ここから足す
        （略）
                                         ← 空行を 1 行あける
    @property                            ← この行は is_doing に付く
    def is_doing(self) -> bool:
```

`@property`（Day 15 で使ったデコレーター。メソッドを属性のように読ませる）は真下の `def` に付きます。`def is_doing` のすぐ上に足すと `@property` が `start_timer` に付いてしまいます。すると Step 1 の確認で `TypeError` になります。

```python
# filepath: app/models/task.py
# ◆ Task.priority_badge_color の後に追加
    def start_timer(self, user_id: int) -> None:
        # 1人が同時に動かせるタイマーは1つ。同じ担当者の別タスクのタイマーは止めて記録する
        if self.start_at is not None:
            return
        running_tasks = db.session.execute(
            db.select(Task).filter(
                Task.assignee_id == user_id,
                Task.start_at.isnot(None),
                Task.id != self.id,
            )
        ).scalars()
        for running_task in running_tasks:
            running_task.stop_timer()
        self.start_at = datetime.utcnow()
        self.status = TaskStatus.IN_PROGRESS
```

`# ◆ Task.priority_badge_color の後に追加` は「`class Task` の中の `priority_badge_color` の下にこのコードを足す」という印です。印の行は打ちません。

最初の `if` が決まり 1 です。動いている最中に `start_at` を今の時刻で上書きすればそれまで動いていた分は消えてしまいます。だから何もせずに `return` で抜けます。

真ん中の `db.select(Task).filter(…)` が決まり 2 です。3 つの条件は AND でつながります（Day 21 の絞り込みと同じ書き方です）。

| 条件 | 意味 |
|------|------|
| `Task.assignee_id == user_id` | 担当者が、タイマーを動かそうとしている人 |
| `Task.start_at.isnot(None)` | `start_at` が空でない。タイマーが動いている |
| `Task.id != self.id` | いま開始しようとしているタスクは除く |

`isnot(None)` は SQL の `IS NOT NULL`（空でない）になる書き方です。Python の `is not None` はここでは使えません。`Task.start_at` は列を表すオブジェクトです。そのオブジェクト自体は `None` ではありません。だから `Task.start_at is not None` は SQL になりません。Python がその場でいつも `True` にしてしまいます。これでは何も絞り込めないので SQLAlchemy の `isnot(None)` で書きます。

見つかったタスクは下で書く `stop_timer()` で 1 件ずつ止めます。`for` で回すだけならリストにしなくても 1 件ずつ取り出せます。だから `.scalars()` の後ろに `.all()` を付けていません。

最後の 2 行で動かした時刻を `start_at` に入れてステータスを「進行中」にします。`datetime.utcnow()` は世界標準時（UTC）の今の時刻です（Day 19 の作成日時と同じです）。

```mermaid
flowchart TD
    A["start_timer(user_id)"] --> B{"start_at が空?"}
    B -->|空でない（動いている）| Z["何もしない"]
    B -->|空| C["同じ担当者の、動いている別のタスクを探す"]
    C --> D["見つかった分だけ stop_timer()"]
    D --> E["start_at に今の時刻、status を進行中に"]
```

#### タイマーを止める

`start_timer` の下に足します。

```python
# filepath: app/models/task.py
# ◆ Task.start_timer の後に追加
    def stop_timer(self) -> int:
        # time_spent は分で持つ（手入力の作業時間も分に直して足す）
        if self.start_at is not None:
            elapsed = datetime.utcnow() - self.start_at
            minutes = int(elapsed.total_seconds() / 60)
            self.time_spent += minutes
            self.start_at = None
            return minutes
        return 0
```

日時から日時を引くと `timedelta`（2 つの時刻の間の長さを表す値）が返ります。`total_seconds()` はその長さを秒の数に直すメソッドです。60 で割れば分の数になります。

`int(…)` は小数点より下を切り捨てて整数にします。59 秒しか経っていなければ `0` 分です。止めた後は `start_at` を `None` に戻して記録した分の数を `return` で返します。返した数は Step 3 のビュー関数がお知らせの「何分を記録したか」の部分で使います。

どちらのメソッドも `db.session.commit()` を呼びません。保存するのはメソッドを呼んだビュー関数です。`start_timer` が別のタスクのタイマーを止めたときも 2 つのタスクの変更をビュー関数が 1 回の `commit` でまとめて保存します。

#### 確認方法

`poetry run flask shell` を打ってから `>>>` の後ろを 1 行ずつ打ちます。`11月号の原稿を書く` は Day 21 の Step 3 で作り直したタスクです。担当者は自分にしてあります。

```text
>>> from datetime import timedelta
>>> from app.models.task import Task
>>> task = db.session.execute(db.select(Task).filter_by(title="11月号の原稿を書く")).scalar_one()
>>> me = task.assignee
>>> me
User('hanako', 'hanako@example.com')
>>> task.start_at, task.time_spent, task.status
(None, 0.0, <TaskStatus.TODO: 'todo'>)
>>> task.start_timer(me.id)
>>> task.start_at
datetime.datetime(2026, 10, 31, 7, 0, 33, 669569)
>>> task.status
<TaskStatus.IN_PROGRESS: 'in_progress'>
```

`hanako` の所には、あなたが登録した名前が出ます。この教材の手順どおりなら、Day 13 で名前を変えた `はなこ` です。上の出力は、名前が `hanako` の作者の手元で採ったものです。ステータスは前の Day までの操作によって `TODO` 以外のこともあります。

`start_timer` を呼ぶと `start_at` に今の時刻が入りました。ステータスも `IN_PROGRESS`（進行中）になりました。日本で試すと `start_at` の時刻はパソコンの時計より 9 時間前になります。世界標準時で入れているからです。

25 分待つ代わりに動かした時刻を 25 分前にずらしてから止めます。`timedelta(minutes=25)` は 25 分の長さを表す値です。

```text
>>> task.start_at = task.start_at - timedelta(minutes=25)
>>> task.stop_timer()
25
>>> task.start_at, task.time_spent
(None, 25.0)
>>> task.stop_timer()
0
>>> db.session.rollback()
>>> task.start_at, task.time_spent, task.status
(None, 0.0, <TaskStatus.TODO: 'todo'>)
```

`stop_timer()` が `25` を返して `time_spent` に 25 分が足されました。止まっているタイマーをもう一度止めると何も足さずに `0` を返します。

ここまでの変更は試しなので `db.session.rollback()`（Day 8）で取り消しました。`commit` していない変更は `rollback` でデータベースに入る前の状態に戻ります。

続けて別のタスクのタイマーを動かすと前のタイマーが止まることを確かめます。`印刷所に入稿する` は Day 21 の Step 6 で作ったタスクです。担当者は自分です。Day 21 の一括完了で状態は「完了」になっています。

```text
>>> other = db.session.execute(db.select(Task).filter_by(title="印刷所に入稿する")).scalar_one()
>>> other.assignee
User('hanako', 'hanako@example.com')
>>> task.start_timer(me.id)
>>> task.is_doing, other.is_doing
(True, False)
>>> other.start_timer(me.id)
>>> task.is_doing, other.is_doing
(False, True)
>>> db.session.rollback()
>>> exit()
```

![flask shell でタイマーを動かし、25 分ずらして止め、別のタスクのタイマーを動かした結果](./screenshots/day26/shell-timer.png)

`is_doing` は Day 21 で足した「`start_at` が空でなければ `True`」のプロパティです。`other` のタイマーを動かすと `task` の側が `False` に変わりました。`start_timer` の中の `for` が動いていた `task` を見つけて止めたからです。最後の `rollback` でこれも取り消しています。

#### 確認ポイント

- `task.start_timer(me.id)` の後は `task.start_at` に日時が入って `task.status` が `IN_PROGRESS` になる
- 25 分ずらして `task.stop_timer()` を呼ぶと `25` が返る。`time_spent` は `25.0` になる
- `other.start_timer(me.id)` の後は `task.is_doing` が `False` になる

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `AttributeError: 'Task' object has no attribute 'start_timer'` | メソッドを足す前に開いた `flask shell` のまま打った。または `def` の前の空白が 4 つでなく、クラスの外に出た | `exit()` で閉じて開き直す。`def start_timer` の前を、`def is_doing` と同じ 4 つの空白にそろえる |
| `TypeError: Task.start_timer() missing 1 required positional argument: 'user_id'` | `def is_doing` のすぐ上（`@property` の下）に足したので、`@property` が `start_timer` に付いた | `start_timer` と `stop_timer` を `@property` の行より上へ移す。`@property` が `def is_doing` の真上に来るようにして `flask shell` を開き直す |
| `NameError: name 'timedelta' is not defined` | 1 行目の `from datetime import timedelta` を打っていない | 1 行目を打ってから、ずらす行を打ち直す |
| `sqlalchemy.exc.NoResultFound: No row was found when one was required` | そのタイトルのタスクが無い。Day 21 の Step 3 で作り直していないか、タイトルを変えた | ナビの「タスク」で一覧を開き、担当者が自分のタスクのタイトルに置き換えて打つ。1 件も無ければ「新しいタスク」でタイトル `11月号の原稿を書く`・担当者を自分にして作る |

### Step 2: 作業時間のフォームを書く（20分）

作業時間を打ち込むフォームを 2 つ書きます。時間の数を打つフォームと `30分`・`1時間` のような選択肢から選ぶフォームです。入力の決まり（空は断る・0.1〜24 時間に収める）をクラスに書いておけば Step 3 のビュー関数は `validate_on_submit()` を呼ぶだけで確かめられます（Day 11）。

`app/forms` の中に `time_tracking.py` を新しく作ります。

```text
app/
└── forms/
    ├── comment.py
    ├── project.py
    ├── task.py
    ├── time_tracking.py   ← 今日作る
    └── user.py
```

36 行あるので 2 つのコードに分けて書きます。

#### 時間の数を打つフォーム

```python
# filepath: app/forms/time_tracking.py
from wtforms import FloatField, SelectField, SubmitField
from wtforms.validators import DataRequired, NumberRange

from app.forms.validators import AppForm


class TimeTrackingForm(AppForm):

    hours = FloatField(
        "作業時間（時間）",
        validators=[
            DataRequired(message="作業時間は必須です"),
            NumberRange(
                min=0.1, max=24, message="作業時間は0.1〜24時間の範囲で入力してください"
            ),
        ],
        render_kw={"placeholder": "例: 2.5", "step": "0.1", "min": "0.1", "max": "24"},
    )
    submit = SubmitField("作業時間を記録")
```

`FloatField` は小数を受け取る入力欄です。届いた文字の `1.5` を Python の小数 `1.5` に直して `form.hours.data` に入れます。

| 書き方 | 意味 |
|--------|------|
| `DataRequired(message=…)` | 空なら `message` の文をエラーにする |
| `NumberRange(min=0.1, max=24, …)` | 0.1 以上 24 以下でなければエラーにする |
| `render_kw={…}` | HTML の入力欄に付ける属性。`step`・`min`・`max` はブラウザが数の入力欄で使う |

人が作業を振り返るときは「1.5 時間」のように時間で数えることが多いです。だから入力の単位を「時間」にしました。データベースに入れるときは Step 3 のビュー関数が 60 を掛けて分に直します。

`render_kw` の `min` と `max` を付けると、ブラウザは範囲の外の数を送る前に止めます。それでも `NumberRange` を残すのは、ブラウザを通さずに送られたリクエストも断るためです。

#### 選択肢から選ぶフォーム

`TimeTrackingForm` の下にもう 1 つのクラスを足します。`TimeTrackingForm` の最後の行（`submit = SubmitField("作業時間を記録")`）と `class QuickTimeForm` の間には空行を 2 行あけます。import の並びと `class TimeTrackingForm` の間と同じ数です。

```python
# filepath: app/forms/time_tracking.py
# ◆ TimeTrackingForm の後に追加
class QuickTimeForm(AppForm):

    quick_time = SelectField(
        "時間を選択",
        choices=[
            ("0.5", "30分"),
            ("1.0", "1時間"),
            ("1.5", "1時間30分"),
            ("2.0", "2時間"),
            ("3.0", "3時間"),
            ("4.0", "4時間"),
            ("8.0", "8時間"),
        ],
        validators=[DataRequired(message="時間を選択してください")],
    )
    submit = SubmitField("記録")
```

`SelectField` は選択欄です。HTML では `<select>` になります。`choices` は `(送る値, 画面に出す文字)` の組のリストです（Day 11）。画面には `30分` と出ます。選ぶと `"0.5"` が送られます。

値を `"0.5"` と文字で書いたのはブラウザから届く値がいつも文字だからです。数に直すのは Step 3 のビュー関数の `float(…)` です。`choices` に無い値が届くと `SelectField` は自分で断ります。

| | `TimeTrackingForm` | `QuickTimeForm` |
|---|---|---|
| 入力の欄 | `hours`（小数を打つ） | `quick_time`（7 つから選ぶ） |
| 決まり | 空でない・0.1〜24 時間 | 空でない・選択肢の中の値 |
| ボタン | 作業時間を記録 | 記録 |

#### 確認方法

`poetry run flask shell` を開きます。Day 23 のコメントのフォームと同じく、`test_request_context()`（ブラウザからリクエストが届いている最中の状態）を作ってからフォームを作ります。

```text
>>> from app.forms.time_tracking import QuickTimeForm, TimeTrackingForm
>>> ctx = app.test_request_context()
>>> ctx.push()
>>> form = TimeTrackingForm()
>>> form.hours()
Markup('<input id="hours" max="24" min="0.1" name="hours" placeholder="例: 2.5" required step="0.1" type="number" value="">')
>>> quick_form = QuickTimeForm()
>>> quick_form.quick_time.choices[:2]
[('0.5', '30分'), ('1.0', '1時間')]
>>> ctx.pop()
```

`type="number"` は数だけを打てる入力欄です。`render_kw` に書いた `min`・`max`・`step` と `DataRequired` から付いた `required` が並んでいます。

次に、`0` と `30` を送ったリクエストをまねます。`meta={"csrf": False}` は、`flask shell` で試すときだけ合言葉（`csrf_token`）の確かめを外す書き方です（Day 11）。

```text
>>> ctx = app.test_request_context(method="POST", data={"hours": "0"})
>>> ctx.push()
>>> form = TimeTrackingForm(meta={"csrf": False})
>>> form.validate_on_submit()
False
>>> form.errors
{'hours': ['作業時間は必須です']}
>>> ctx.pop()
>>> ctx = app.test_request_context(method="POST", data={"hours": "30"})
>>> ctx.push()
>>> form = TimeTrackingForm(meta={"csrf": False})
>>> form.validate_on_submit()
False
>>> form.errors
{'hours': ['作業時間は0.1〜24時間の範囲で入力してください']}
>>> ctx.pop()
```

`0` を送ると範囲の文ではなく「作業時間は必須です」が出ました。`DataRequired` は数の `0` も「空」とみなします。空と判断した時点で残りの決まりを見ないので `NumberRange` の文は出ません。`30` は空ではないので `NumberRange` まで進みます。24 を超えているので範囲の文が出ました。

最後に正しい値と選択肢に無い値を送ります。

```text
>>> ctx = app.test_request_context(method="POST", data={"hours": "1.5"})
>>> ctx.push()
>>> form = TimeTrackingForm(meta={"csrf": False})
>>> form.validate_on_submit()
True
>>> form.hours.data
1.5
>>> round(form.hours.data * 60)
90
>>> ctx.pop()
>>> ctx = app.test_request_context(method="POST", data={"quick_time": "5.0"})
>>> ctx.push()
>>> quick_form = QuickTimeForm(meta={"csrf": False})
>>> quick_form.validate_on_submit()
False
>>> quick_form.errors
{'quick_time': ['Not a valid choice.']}
>>> ctx.pop()
>>> exit()
```

![flask shell で作業時間のフォームに 0・30・1.5 と、選択肢に無い 5.0 を送った結果](./screenshots/day26/shell-form.png)

`1.5` は通りました。`form.hours.data` は小数の `1.5` です。`round(…)`（いちばん近い整数に丸める関数）で 60 を掛けた値を丸めると `90` です。Step 3 のビュー関数はこの 90 分を `time_spent` に足します。`5.0` は `choices` に無いので `Not a valid choice.`（選べる値ではない）で断られました。

#### 確認ポイント

- `form.hours()` の入力欄が `type="number"` で `min="0.1"` と `max="24"` が付いている
- `0` は「作業時間は必須です」、`30` は範囲の文で断られる
- `1.5` では `validate_on_submit()` が `True` を返す。`round(form.hours.data * 60)` は `90` になる

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `NameError: name 'NumberRange' is not defined` | 3 行目の `from wtforms.validators import …` に `NumberRange` が無い | `DataRequired, NumberRange` の 2 つを並べる |
| `ModuleNotFoundError: No module named 'app.forms.time_tracking'` | ファイルを `app/forms` の外に作った。または名前が `time-tracking.py` | VS Code の一覧で `app/forms/time_tracking.py` の場所と名前を見直す。つなぎは `_`（アンダースコア） |
| `RuntimeError: Working outside of request context.` | `ctx.push()` を打つ前にフォームを作った | `ctx = app.test_request_context()` と `ctx.push()` を打ってからやり直す |

### Step 3: 作業時間のビューを書く（36分）

作業時間を書き込む 4 つのビュー関数を `app/routes/task.py` に書きます。

| ビュー関数 | URL | 受け取るリクエスト | すること |
|-----------|-----|-------------|---------|
| `time_tracking` | `/tasks/<番号>/time-tracking` | GET・POST | 記録画面を出す。送られた時間を分に直して足す |
| `quick_time_add` | `/tasks/<番号>/quick-time` | POST だけ | `+30分` などのボタンの分を足す |
| `start_task` | `/tasks/<番号>/start` | POST だけ | タイマーを動かす |
| `stop_task` | `/tasks/<番号>/stop` | POST だけ | タイマーを止めて記録する |

どのビュー関数も最初に `_can_edit_task`（Day 19）で権限を確かめます。作業時間を記録してよい人はタスクを直してよい人（作成者・担当者・管理者）と同じにしました。作業時間もタスクの中身の 1 つだからです。

4 つで 94 行あるので 7 つのコードに分けて書き足します。

#### フォームの import を足す

`app/routes/task.py` の上にある import の並びに Step 2 のフォームを足します。

```python
# filepath: app/routes/task.py
# ◆ import に追加
from app.forms.task import TaskForm
from app.forms.time_tracking import QuickTimeForm, TimeTrackingForm
```

`# ◆ import に追加` は「import の並びにまだ無い行を足す」という印です。1 行目の `from app.forms.task import TaskForm` は今もある行です。足す場所の目印にしています。足すのは 2 行目だけです。

#### 記録画面のビュー関数の骨組み

`toggle_task_complete` の関数の下に足します。次の関数 `bulk_complete` の上にある `@task_bp.route("/bulk-complete", …)` の行より上です。`@task_bp.route` と `@login_required` は真下の `def` に付きます。`def bulk_complete` のすぐ上に足すとこの 2 行は `bulk_complete` から外れてしまいます。前後の関数との間は空行を 2 行ずつあけます。

```python
# filepath: app/routes/task.py
# ◆ toggle_task_complete の後に追加
@task_bp.route("/<int:task_id>/time-tracking", methods=["GET", "POST"])
@login_required
def time_tracking(task_id):
    task = db.get_or_404(Task, task_id)

    # アクセス権チェック
    if not _can_edit_task(task):
        abort(403)

    form = TimeTrackingForm()
    quick_form = QuickTimeForm()

    return render_template(
        "task/time_tracking.html", task=task, form=form, quick_form=quick_form
    )
```

ここまでは画面を出すだけの骨組みです。権限の無い人には Day 20 のタスクの `edit` と同じく 403 の画面を出します。権限があれば 2 つのフォームを作って記録画面のテンプレート（Step 4 で作ります）に渡します。

1 つの画面に 2 つのフォームを置きます。どちらも同じ URL へ送ります。次のコードでどちらが送られたかを見分けて処理を分けます。

#### 時間の数を打つフォームを受け取る

`time_tracking` を置き換えて `quick_form = QuickTimeForm()` の下に POST の処理を足します。

```python
# filepath: app/routes/task.py
# ◆ time_tracking を置き換え
# ...
    quick_form = QuickTimeForm()

    if request.method == "POST":
        # どちらのフォームが送信されたかを判定
        if "hours" in request.form and form.validate_on_submit():
            # 詳細フォームの処理
            hours_to_add = form.hours.data or 0
            # time_spent は分で持つ（タイマーの stop_timer と同じ単位）
            task.time_spent = (task.time_spent or 0) + round(hours_to_add * 60)
            task.updated_at = datetime.utcnow()

            db.session.commit()

            flash(f"{hours_to_add}時間の作業時間を記録しました", "success")
            return redirect(url_for("task.detail", task_id=task_id))

    return render_template(
# ...
```

`# ◆ time_tracking を置き換え` は「`time_tracking` の中身をこのコードで置き換える」という印です。先頭の `# ...` は「ここまでの行はそのまま」、最後の `# ...` は「ここから下はそのまま」という意味です。印の行と `# ...` の行は打ちません。

`"hours" in request.form` は「送られてきた欄の名前に `hours` があるか」を見ています（Day 11 の `request.form`）。`hours` の欄があるのは `TimeTrackingForm` だけなので時間の数を打つフォームが送られたと分かります。

| 行 | していること |
|----|-------------|
| `form.hours.data or 0` | 打たれた時間の数。空なら `0` |
| `round(hours_to_add * 60)` | 時間を分に直し、整数に丸める。`1.5` なら `90` |
| `(task.time_spent or 0) + …` | 今までの合計に足す。`time_spent` が空のタスクでも `0` から足せる |
| `task.updated_at = datetime.utcnow()` | 更新日時を今にする |

保存した後は `redirect` でタスクの詳細画面へ送ります（Day 12 の POST の後に別の画面へ送る形）。決まりに合わない値だったときは `if` に入りません。下の `render_template` で記録画面を出し直します。そのときはフォームの欄の下にエラーの文が並びます。

#### 選択肢のフォームを受け取る

もう一度 `time_tracking` を置き換えます。時間の数のフォームの処理の下に選択肢のフォームの処理を足します。

```python
# filepath: app/routes/task.py
# ◆ time_tracking を置き換え
# ...
            flash(f"{hours_to_add}時間の作業時間を記録しました", "success")
            return redirect(url_for("task.detail", task_id=task_id))

        elif "quick_time" in request.form and quick_form.validate_on_submit():
            # クイックフォームの処理
            hours = float(quick_form.quick_time.data or 0)
            task.time_spent = (task.time_spent or 0) + round(hours * 60)
            task.updated_at = datetime.utcnow()

            db.session.commit()

            flash(f"{hours}時間の作業時間を記録しました", "success")
            return redirect(url_for("task.detail", task_id=task_id))

    return render_template(
# ...
```

`elif` は「上の `if` が当てはまらなかったときに次の条件を見る」という書き方です。選択欄の名前 `quick_time` が届いていれば選択肢のフォームが送られたと分かります。

`float(…)` は文字の `"1.0"` を小数の `1.0` に直す関数です。Step 2 で `choices` の値を文字にしました。だからここで数に直してから 60 を掛けます。お知らせには `float` に直した値がそのまま入ります。`1時間` を選ぶと `1.0時間の作業時間を記録しました` と出ます。

#### 決まった分を足すビュー関数

`time_tracking` の下に足します。タスクの詳細画面の `+30分`・`+1時間`・`+2時間` のボタン（Step 5）が送る先です。

```python
# filepath: app/routes/task.py
# ◆ time_tracking の後に追加
@task_bp.route("/<int:task_id>/quick-time", methods=["POST"])
@login_required
def quick_time_add(task_id):
    task = db.get_or_404(Task, task_id)

    if not _can_edit_task(task):
        flash("このタスクの作業時間を記録する権限がありません", "danger")
        return redirect(url_for("task.detail", task_id=task_id))

    minutes = request.form.get("minutes", type=int)
    if not minutes or minutes <= 0 or minutes > 24 * 60:
        flash("記録する時間が正しくありません", "danger")
        return redirect(url_for("task.detail", task_id=task_id))

    task.time_spent = (task.time_spent or 0) + minutes
    task.updated_at = datetime.utcnow()
    db.session.commit()

    flash(f"{minutes}分の作業時間を記録しました", "success")
    return redirect(url_for("task.detail", task_id=task_id))
```

権限の無い人への断り方は `time_tracking` と違い、お知らせを出して詳細画面へ戻します。ボタンを押して頼む処理だからです（Day 17 の表の 2 行目）。

このビュー関数はフォームクラスを使いません。ボタンが送るのは見えない欄の `minutes` 1 つだけです。値も `30`・`60`・`120` の決まった数です。

`request.form.get("minutes", type=int)` は `minutes` の欄を整数に直して取り出します。数に直せない文字なら `None` です（Day 11 の `type=int`）。

ブラウザの外からなら好きな数を送れます。ボタンの値が決まっていても同じです。だから次の `if` でもう一度確かめます。

| 届いた `minutes` | どうなるか |
|-----------------|-----------|
| `None`（無い・数でない）や `0` | `not minutes` で断る |
| `-30` のようなマイナス | `minutes <= 0` で断る |
| `1500`（24 時間 = 1440 分を超える） | `minutes > 24 * 60` で断る |
| `30` | `time_spent` に 30 を足して保存する |

#### タイマーを動かすビュー関数

`quick_time_add` の下に足します。

```python
# filepath: app/routes/task.py
# ◆ quick_time_add の後に追加
@task_bp.route("/<int:task_id>/start", methods=["POST"])
@login_required
def start_task(task_id):
    task = db.get_or_404(Task, task_id)
    if not _can_edit_task(task):
        flash("このタスクのタイマーを操作する権限がありません", "danger")
        return redirect(url_for("task.detail", task_id=task_id))

    task.start_timer(current_user.id)
    db.session.commit()
    flash("タイマーを開始しました", "success")
    return redirect(url_for("task.detail", task_id=task_id))
```

`task.start_timer(current_user.id)` に渡すのはボタンを押した人の番号です。その人が担当者の別のタスクで動いているタイマーは Step 1 の決まり 2 で止まります。止めたタスクの分も含めて次の `commit` が 1 回でまとめて保存します。

#### タイマーを止めるビュー関数

`start_task` の下に足します。

```python
# filepath: app/routes/task.py
# ◆ start_task の後に追加
@task_bp.route("/<int:task_id>/stop", methods=["POST"])
@login_required
def stop_task(task_id):
    task = db.get_or_404(Task, task_id)
    if not _can_edit_task(task):
        flash("このタスクのタイマーを操作する権限がありません", "danger")
        return redirect(url_for("task.detail", task_id=task_id))

    minutes = task.stop_timer()
    db.session.commit()
    flash(f"タイマーを止めました（{minutes}分を記録）", "success")
    return redirect(url_for("task.detail", task_id=task_id))
```

`stop_timer()` が返した分の数をお知らせの文に入れています。

`start_task`・`stop_task`・`quick_time_add` の 3 つはどれも `methods=["POST"]` で POST しか受けません。データベースを書き換える URL が GET で開けるならリンクを開いただけでタイマーが動いてしまいます。ブラウザが先読みのためにリンクを開くこともあります。書き換えはボタンの POST に限ります。Day 12 の CSRF の保護（合言葉の無い POST を断る仕組み）も効かせます。

「開始」のボタンを押したときのやり取りは次のとおりです。

```mermaid
sequenceDiagram
    participant B as ブラウザ
    participant V as start_task
    participant M as Task.start_timer
    participant D as データベース
    B->>V: POST /tasks/1/start（csrf_token つき）
    V->>V: _can_edit_task で権限を確かめる
    V->>M: start_timer(current_user.id)
    M->>D: 自分が担当の、動いているタイマーを探す
    M->>M: 見つかった分を stop_timer()、start_at に今の時刻
    V->>D: commit（まとめて保存）
    V-->>B: 302 で /tasks/1/ へ
    B->>V: GET /tasks/1/（お知らせつきの詳細画面）
```

#### 確認方法

```text
poetry run flask run --debug
```

Day 25 の最後に taro でログインしました。ブラウザを開いたままなら、ナビの右端に `taro` と「ログアウト」が出ています。今日の画面は、タスクを作って担当しているはなこで開きます。右端が `taro` なら「ログアウト」を押し、移ったログイン画面で、はなこ（`hanako@example.com`・パスワード `aikotoba456`）としてログインします。右端が「ログイン」なら、それを押してから、はなことしてログインします。

ナビの右端が `はなこ` になったら、ナビの「タスク」から `11月号の原稿を書く` を開きます。アドレスバーの URL は `http://127.0.0.1:5000/tasks/1/` のように、最後が `/タスクの番号/` です。この番号を使って、次の 2 つの URL をアドレスバーに打って開きます。`1` の所はあなたの画面の番号に置き換えます。

| 開く URL | 出る画面 | 意味 |
|---------|---------|------|
| `http://127.0.0.1:5000/tasks/1/start` | `Method Not Allowed` | `start_task` は POST しか受けない。アドレスバーで開くのは GET なので 405（その URL はあるが、その送り方は受け付けない）が返る |
| `http://127.0.0.1:5000/tasks/1/time-tracking` | `jinja2.exceptions.TemplateNotFound` が見出しに出るエラーの画面 | `time_tracking` までは届いたが、テンプレート `task/time_tracking.html` がまだ無い |

2 つ目は今の時点で正しい結果です。`TemplateNotFound: task/time_tracking.html` の文が出ていれば URL とビュー関数のつながりはできています。テンプレートは次の Step で作ります。確かめたら Ctrl+C で止めます。

#### 確認ポイント

- `/tasks/1/start` を開くと `Method Not Allowed` が出る
- `/tasks/1/time-tracking` を開くと `TemplateNotFound: task/time_tracking.html` が出る
- ナビの右端が `はなこ` になっている（`taro` のままだと、後の Step で作業時間の欄が出ない）

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `NameError: name 'TimeTrackingForm' is not defined` | import の行を足していない | 最初のコードの 2 行目を、`from app.forms.task import TaskForm` の下に足す |
| `/tasks/1/start` が `Not Found` になる | `@task_bp.route` の URL の綴りが違う。または保存していない | `"/<int:task_id>/start"` と見比べて保存し、`flask run` を起動し直す |
| `IndentationError: unexpected indent` | 置き換えのコードで、`# ...` の行まで打った | `# ◆` の行と `# ...` の行は打たず、その間の行だけを打つ |
| `/tasks/1/time-tracking` を開くと「403 アクセスできません」 | taro でログインしている。作業時間を記録できるのは管理者・作成者・担当者だけ | 「ログアウト」を押し、はなこでログインし直す |

### Step 4: 作業時間の画面を書く（19分）

`time_tracking` が出す記録画面のテンプレートを書きます。上に時間の数を打つフォーム、下に選択肢から選ぶフォームを並べます。

`app/templates/task` の中に `time_tracking.html` を新しく作ります。

```text
app/
└── templates/
    └── task/
        ├── _form.html
        ├── _table.html
        ├── detail.html
        ├── edit.html
        ├── list.html
        ├── new.html
        └── time_tracking.html   ← 今日作る
```

29 行あるので 2 つのコードに分けて書きます。

#### 時間の数を打つフォーム

```html
{# filepath: app/templates/task/time_tracking.html #}
{% extends "base.html" %} {% block title %}作業時間の記録{% endblock %}
{% block content %}
<div class="page">
  <nav class="breadcrumb">
    <a class="breadcrumb-item" href="{{ url_for('project.detail', project_id=task.project.id) }}">{{ task.project.name }}</a>
    <a class="breadcrumb-item" href="{{ url_for('task.detail', task_id=task.id) }}">{{ task.title }}</a>
    <span class="breadcrumb-item active">作業時間の記録</span>
  </nav>
  <p class="panel">現在の作業時間: <strong>{{ task.time_spent|format_time }}</strong>
    ／ 担当者: {{ task.assignee.name if task.assignee else '未割り当て' }}</p>

  <form method="POST" class="form-card mb-4">
    {{ form.hidden_tag() }}
    {{ form.hours.label(class="form-label") }}
    {{ form.hours(class="form-control w-auto") }}
    {% for error in form.hours.errors %}
    <div class="text-danger small">{{ error }}</div>
    {% endfor %}
    <button type="submit" class="btn btn-primary mt-2">{{ form.submit.label.text }}</button>
  </form>
</div>
{% endblock %}
```

上の `<nav class="breadcrumb">` は「プロジェクト → タスク → この画面」とたどってきた道を並べるリンクです。タスクの詳細画面と同じ形です。

`{{ task.time_spent|format_time }}` で今までの合計を `1:30` の形で出します。

| 行 | 意味 |
|----|------|
| `<form method="POST">` | `action` を書かないので、今の URL（`/tasks/1/time-tracking`）へ送る |
| `{{ form.hidden_tag() }}` | 見えない欄をまとめて出す。CSRF の合言葉もここに入る |
| `{{ form.hours(class="form-control w-auto") }}` | Step 2 の `type="number"` の入力欄。`w-auto` で中身の幅に縮める。配布の `tokens.css` がこの欄に最小幅を置くので「例: 2.5」の表示は欠けない |
| `{% for error in form.hours.errors %}` | 決まりに合わなかったとき、エラーの文を赤い小さな字で並べる |

#### 選択肢のフォームを足す

`block content` を置き換えて 1 つ目のフォームの `</form>` の下に 2 つ目のフォームを足します。

```html
{# filepath: app/templates/task/time_tracking.html #}
{# ◆ block content を置き換え #}
{# ... #}
  </form>

  <h2 class="section-title">クイック記録</h2>
  <form method="POST" class="d-flex gap-2 form-card">
    {{ quick_form.hidden_tag() }}
    {{ quick_form.quick_time(class="form-select w-auto") }}
    <button type="submit" class="btn btn-outline-secondary">記録</button>
  </form>
</div>
{% endblock %}
```

`{# ◆ block content を置き換え #}` は「`{% block content %}` から `{% endblock %}` までをこのコードで置き換える」という印です。`{# ... #}` は「ここまでの行はそのまま」という意味です。印の行と `{# ... #}` の行は打ちません。

2 つ目のフォームも `action` を書かないので同じ URL へ送ります。送られる欄は合言葉と選択欄の `quick_time` です。`hours` の欄は入っていないので Step 3 の `"hours" in request.form` は `False` になります。だから `elif` の側に進みます。

```mermaid
flowchart TD
    A["POST /tasks/1/time-tracking"] --> B{"届いた欄に hours がある?"}
    B -->|ある（上のフォーム）| C["時間 × 60 を足す"]
    B -->|ない| D{"quick_time がある?"}
    D -->|ある（下のフォーム）| E["選んだ時間 × 60 を足す"]
    C --> F["詳細画面へ redirect"]
    E --> F
```

#### 確認方法

```text
poetry run flask run --debug
```

ログインしてから Step 3 で開いた `http://127.0.0.1:5000/tasks/1/time-tracking` を開き直します（`1` はあなたのタスクの番号）。

![作業時間の記録画面。上にプロジェクトとタスクのリンク、現在の作業時間 0:00 と担当者、作業時間（時間）の入力欄と記録のボタン、下にクイック記録の選択欄と記録のボタンが並ぶ](./screenshots/day26/time-tracking.png)

続けて次の順に試します。

1. 作業時間（時間）の欄に `0` と打って「作業時間を記録」を押す
2. 欄を `1.5` に直して「作業時間を記録」を押す
3. もう一度 `/tasks/1/time-tracking` を開く。クイック記録の選択欄を `30分` のまま「記録」を押す

1 では送信されません。欄の下にブラウザの吹き出しが出ます。`min="0.1"` の入力欄なので 0.1 より小さい数はブラウザが送る前に止めます。ターミナルに `POST` の行は増えません。

2 ではタスクの詳細画面に移ります。上に緑の枠で `1.5時間の作業時間を記録しました` が出ます。表の作業時間の行は `1:30` になります。

![タスクの詳細画面。上に「1.5時間の作業時間を記録しました」のお知らせが出て、表の作業時間が 1:30 になっている](./screenshots/day26/recorded-hours.png)

3 では `0.5時間の作業時間を記録しました` が出て作業時間が `2:00` になります。30 分が足されました。

#### 確認ポイント

- 記録画面に「現在の作業時間」と入力欄・選択欄・2 つのボタンが出る
- `1.5` を記録すると詳細画面の作業時間が `1:30` 増える
- クイック記録で `30分` を記録するとさらに `0:30` 増える

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `jinja2.exceptions.TemplateNotFound: task/time_tracking.html` | ファイルを `templates/task` の外に作った。または名前が違う | `app/templates/task/time_tracking.html` の場所と名前に直す |
| `400 Bad Request` と `The CSRF token is missing.` の画面 | `{{ form.hidden_tag() }}` か `{{ quick_form.hidden_tag() }}` の行が無い | 押したほうのフォームの `<form>` の下に、その行を足す |
| `jinja2.exceptions.UndefinedError: 'quick_form' is undefined` | Step 3 の `render_template` に `quick_form=quick_form` が無い | Step 3 の骨組みのコードの `render_template(…)` と見比べる |

### Step 5: タスク詳細に作業時間欄を足す（18分）

タスクの詳細画面の表の下に「作業時間」の欄を足します。Step 4 の記録画面は URL を打たないと開けませんでした。詳細画面にボタンを並べてタスクを見ているその場で時間を足せるようにします。

2 つのコードに分けて足します。先に決まった分を足すボタンと記録画面へのリンク、次にタイマーのボタンです。

#### 決まった分を足すボタンと記録画面へのリンク

`app/templates/task/detail.html` の `block content` を置き換えて、タスクの内容の表を閉じる `</table>` と見出しの「コメント」の間に足します。

```html
{# filepath: app/templates/task/detail.html #}
{# ◆ block content を置き換え #}
{# ... #}
  </table>

  {% if can_edit %}
  <h2 class="section-title">作業時間</h2>
  <div class="panel d-flex flex-wrap gap-2 align-items-center">
    {% for minutes, label in [(30, '+30分'), (60, '+1時間'), (120, '+2時間')] %}
    <form action="{{ url_for('task.quick_time_add', task_id=task.id) }}" method="post">
      <input type="hidden" name="csrf_token" value="{{ csrf_token() }}" />
      <input type="hidden" name="minutes" value="{{ minutes }}" />
      <button type="submit" class="btn btn-outline-secondary btn-sm">{{ label }}</button>
    </form>
    {% endfor %}
    <a href="{{ url_for('task.time_tracking', task_id=task.id) }}" class="btn btn-outline-secondary btn-sm">作業時間を記録</a>
  </div>
  {% endif %}

  <h2 class="section-title">コメント</h2>
{# ... #}
```

`{% if can_edit %}` の `can_edit` は詳細のビュー関数（Day 19）が渡している `_can_edit_task(task)` の答えです。作業時間を記録できない人には欄ごと出しません。

`{% for minutes, label in [(30, '+30分'), …] %}` は `(分の数, ボタンの文字)` の組を 3 つ並べたリストを回します。組の 1 つ目が `minutes`、2 つ目が `label` に入ります。1 回回るごとに次の形のフォームが 1 つできます。

| 回 | `minutes` | `label` | 送る先と値 |
|----|-----------|---------|-----------|
| 1 回目 | `30` | `+30分` | `quick_time_add` に `minutes=30` |
| 2 回目 | `60` | `+1時間` | `quick_time_add` に `minutes=60` |
| 3 回目 | `120` | `+2時間` | `quick_time_add` に `minutes=120` |

ボタンはどれも灰色の枠（`btn-outline-secondary`）にそろえます。この画面で塗りの目立つボタンは、タイマーの「開始」と「停止」だけにしておくためです。

ボタン 1 つごとに `<form>` を分けたのは押したボタンの `minutes` だけを送るためです。1 つの `<form>` に見えない欄を 3 つ入れると 3 つの値がそろって送られます。どのボタンを押しても同じです。

`csrf_token()` の見えない欄は Day 18 の削除のボタンと同じ合言葉です。この行が無いと `400 Bad Request` になります。

#### タイマーのボタン

もう一度 `block content` を置き換えます。作業時間の欄の `<div>` のすぐ下にタイマーのボタンを足します。

```html
{# filepath: app/templates/task/detail.html #}
{# ◆ block content を置き換え #}
{# ... #}
  <div class="panel d-flex flex-wrap gap-2 align-items-center">
    {% if task.start_at %}
    <span class="doing-mark">作業中（{{ task.start_at.strftime('%Y-%m-%d %H:%M') }} から）</span>
    <form action="{{ url_for('task.stop_task', task_id=task.id) }}" method="post">
      <input type="hidden" name="csrf_token" value="{{ csrf_token() }}" />
      <button type="submit" class="btn btn-warning btn-sm">停止</button>
    </form>
    {% else %}
    <span class="text-muted">停止中</span>
    <form action="{{ url_for('task.start_task', task_id=task.id) }}" method="post">
      <input type="hidden" name="csrf_token" value="{{ csrf_token() }}" />
      <button type="submit" class="btn btn-success btn-sm">開始</button>
    </form>
    {% endif %}
    {% for minutes, label in [(30, '+30分'), (60, '+1時間'), (120, '+2時間')] %}
{# ... #}
```

`{% if task.start_at %}` はタイマーが動いているかどうかで出すものを入れ替えます。

| `task.start_at` | 出る文字 | 出るボタン | 押すと送る先 |
|----------------|---------|-----------|-------------|
| 日時が入っている（動いている） | `作業中（2026-10-31 06:56 から）` | 黄色の枠の「停止」 | `stop_task` |
| `None`（止まっている） | `停止中` | 緑の「開始」 | `start_task` |

動いているときの `作業中（… から）` の文字には、タスク一覧（Day 21）の「作業中」と同じ `doing-mark` の class を付けます。茶色の文字で、先頭に点が付きます。

「開始」と「停止」を同時に出さないので止まっているタイマーを止める操作は画面からはできません。`strftime('%Y-%m-%d %H:%M')` は日時を `2026-10-31 06:56` の形の文字にする書き方です（Day 19 の作成日時と同じです）。

#### 確認方法

```text
poetry run flask run --debug
```

ログインしてからナビの「タスク」で `11月号の原稿を書く` を開きます。

![タスクの詳細画面。左の列の説明の欄の下に作業時間の見出しがあり、停止中の文字と緑の開始・+30分・+1時間・+2時間・作業時間を記録のボタンが横に並ぶ](./screenshots/day26/detail-time.png)

左の列の説明の欄（`内容なし`）の下に「作業時間」の見出しが出ます。`停止中` の文字と 5 つのボタンが横に並びます。右の表の作業時間の行は Step 4 で記録した `2:00` です。

5 つのボタンのうち、ここで押すのは「作業時間を記録」だけです。押すと Step 4 の記録画面に移ります。記録画面が開いたら、何も入れずにブラウザの戻るボタンで詳細画面に戻ります。「開始」・`+30分`・`+1時間`・`+2時間` は作業時間を書き換えるボタンなので、ここでは押しません。次の Step で順に押します。確かめたら Ctrl+C で止めます。

#### 確認ポイント

- 詳細画面の説明の欄の下に見出し「作業時間」と「開始」・`+30分`・`+1時間`・`+2時間`・「作業時間を記録」のボタンが並ぶ
- 「作業時間を記録」で `/tasks/1/time-tracking` の記録画面に移る

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `werkzeug.routing.exceptions.BuildError: Could not build url for endpoint 'task.start'` のように出る | `url_for` の名前が違う。名前はビュー関数の名前で、URL ではない | `'task.start_task'`・`'task.stop_task'`・`'task.quick_time_add'`・`'task.time_tracking'` に直す |
| 作業時間の見出しが出ない | `{% if can_edit %}` の人に当てはまらない（taro でログインしたままなど）。または 1 つ目のコードの位置が `{% if can_edit %}` の外 | ナビの右端が `taro` なら「ログアウト」を押し、はなこでログインし直す。足した行が `</table>` の下にあるか見直す |
| `/login` を開いても、ログイン画面にならずトップページに移る | taro でログインしたまま。Day 12 の `login` は、ログイン中の人をトップページへ送る | ナビの右端の「ログアウト」を押してから、はなこでログインする |
| `jinja2.exceptions.TemplateSyntaxError: Unexpected end of template` | `{% endif %}` か `{% endfor %}` が足りない | 2 つのコードと見比べて、`{% if %}` と `{% for %}` の数だけ閉じる行があるか数える |

### Step 6: flask run で画面を開いて確かめる（10分）

タイマーと `+30分` のボタンをブラウザから通して試します。

```text
poetry run flask run --debug
```

ログインしてから `11月号の原稿を書く` の詳細画面を開きます。

#### タイマーを動かして止める

1. 作業時間の欄の「開始」を押す
2. 1 分ほど待ってから「停止」を押す

1 では上に緑の枠で `タイマーを開始しました` が出ます。見出しの横の札は「進行中」になります。作業時間の欄は `作業中（… から）` と黄色の枠の「停止」に入れ替わります。この Day の最初の「今日のゴール」の画像と同じ形です。

`から` の前の時刻は日本で試すとパソコンの時計より 9 時間前です。`start_timer` が世界標準時で入れているからです。

2 では `タイマーを止めました（1分を記録）` のように待った分の数が出ます。表の作業時間がその分だけ増えます。59 秒以内に押すと `0分` です。`stop_timer` が分より下を切り捨てるからです。

止めた後も札は「進行中」のままです。タイマーを止めてもタスクの仕事が終わったわけではないからです。終わったら Day 20 の「完了にする」を押します。

ターミナルには押すたびに次の 2 行が増えます。

```text
127.0.0.1 - - [31/Oct/2026 06:57:55] "POST /tasks/1/stop HTTP/1.1" 302 -
127.0.0.1 - - [31/Oct/2026 06:57:55] "GET /tasks/1/ HTTP/1.1" 200 -
```

POST の返事は `302` です。すぐ後にブラウザが詳細画面を GET しています。Step 3 の `redirect` が働いた記録です。

#### 決まった分を足す

`+30分` のボタンを押します。上に `30分の作業時間を記録しました` が出て表の作業時間が 30 分増えます。

#### 別のタスクで開始すると前のタイマーが止まる

1. `11月号の原稿を書く` で「開始」を押す
2. ナビの「タスク」から `印刷所に入稿する` を開いて「開始」を押す
3. ナビの「タスク」から `11月号の原稿を書く` を開き直す

2 では `印刷所に入稿する` の札が「完了」から「進行中」に変わります。Day 21 の一括完了で完了にしたタスクです。`start_timer` の最後の行 `self.status = TaskStatus.IN_PROGRESS` が、それまでの状態を見ずに `IN_PROGRESS` を入れました。タイマーを動かすのは作業を続けている印です。だから完了のタスクでも進行中へ戻します。この先の Day では、`印刷所に入稿する` は進行中のタスクとして出てきます。

3 の作業時間の欄は `停止中` に戻っています。2 で `印刷所に入稿する` のタイマーを動かしたときに `start_timer` が自分の担当の動いているタイマーを探して止めたからです。

![11月号の原稿を書くの詳細画面。札は進行中のまま、作業時間の欄は停止中の文字と開始のボタンに戻っている](./screenshots/day26/task1-stopped.png)

最後に `印刷所に入稿する` を開き直して「停止」を押しておきます。札は「進行中」のまま残します。確かめたら Ctrl+C で止めます。

#### 確認ポイント

- 「開始」で `タイマーを開始しました` が出る。札が「進行中」、作業時間の欄が「停止」のボタンになる
- 1 分以上待って「停止」を押すと `（1分を記録）` のように待った分が出る。表の作業時間もその分増える
- `+30分` のボタンで表の作業時間が 30 分増える
- `印刷所に入稿する` で「開始」を押すと札が「完了」から「進行中」に変わる
- 別のタスクで「開始」を押すと前のタスクの欄が `停止中` に戻る

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `400 Bad Request` と `The CSRF token is missing.` の画面 | 押したボタンの `<form>` に `csrf_token` の見えない欄が無い | Step 5 のコードと見比べ、そのボタンの `<form>` の下に `csrf_token` の行を足す |
| 別のタスクで「開始」を押しても前のタスクが `停止中` にならない | 前のタスクの担当者が自分ではない | 担当者が自分の 2 つのタスクで試す。`start_timer` が止めるのは、自分が担当者のタスクだけ |
| 「停止」を押すと `（0分を記録）` になる | 開始から 1 分経っていない | 1 分以上待ってから押す。切り捨てなので 59 秒は 0 分 |

### Step 7: commit・push して Render の自動デプロイを待つ（5分）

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
	modified:   app/models/task.py
	modified:   app/routes/task.py
	modified:   app/templates/task/detail.html

Untracked files:
  (use "git add <file>..." to include in what will be committed)
	app/forms/time_tracking.py
	app/templates/task/time_tracking.html

no changes added to commit (use "git add" and/or "git commit -a")
```

書き足した 3 つのファイルが `modified`、新しく作った 2 つのファイルが `Untracked files` に並びます。`migrations` のファイルは増えていません。今日はモデルに列を足していないからです。`time_spent` と `start_at` の列はタスクの表を作ったときからあります。

```text
git add .
git commit -m "作業時間の記録"
git push
```

```text
[main f4322d2] 作業時間の記録
 5 files changed, 212 insertions(+)
 create mode 100644 app/forms/time_tracking.py
 create mode 100644 app/templates/task/time_tracking.html
```

`[main` の後ろの 7 文字はあなたの画面では違う文字になります。`212` の数は空行の打ち方で少し違うことがあります。`5 files changed` が合っていれば進んで構いません。`git push` の最後には `main -> main` で終わる行が出ます。

```mermaid
flowchart LR
    A["git push"] --> B["GitHub の main"]
    B -->|autoDeploy: true| C["Render が build し直す"]
    C --> D["startCommand の flask db upgrade<br>（今日は足す表も列も無い）"]
    D --> E["gunicorn が新しい版で起動"]
```

公開のときに書いた `render.yaml` の `autoDeploy: true` が push のたびに Render を作り直しに向かわせます。`startCommand` の `flask db upgrade` は今日も起動のたびに走ります。今日は新しい記録のファイルが無いのでデータベースは何も変わらずに次の `gunicorn` へ進みます。

#### 確認方法

本番に今日の版が届いたかは本番の画面で判断します。

公開のときに開いた本番の URL（`https://` から始まり、`.onrender.com` で終わるもの）を開き、本番に登録したユーザーでログインします。ナビの「タスク」から、担当者か作成者が自分のタスクを開きます。

公開の日に本番で登録したばかりなら、本番にはプロジェクトもタスクもまだありません。タスクはどれかのプロジェクトに入れるので、先にプロジェクトを作ります。

1. ナビの「プロジェクト」を開き、「新規プロジェクト」で名前を入れて保存する
2. ナビの「タスク」を開き、「新しいタスク」でタイトルを入れ、プロジェクトに 1 で作ったものを選んで保存する
3. 保存した後に開くタスクの詳細画面を見る

プロジェクトが無いまま「新しいタスク」を押すと、プロジェクト一覧に戻されて `タスクを作成するプロジェクトがありません。` が出ます。そのときは 1 からやり直します。

| 詳細画面の説明の欄の下 | 動いている版 |
|-----------------------|-------------|
| 見出し「コメント」だけがある | 前の版。数分待って開き直す |
| 見出し「作業時間」と「開始」のボタンがある | 今日の版 |

本番の画面でも「開始」を押すと `作業中（… から）` の時刻は日本の時刻より 9 時間前になります。本番のサーバーの時計とは関係がありません。`datetime.utcnow()` が世界標準時を返すからです。

#### 確認ポイント

- `git commit` の出力に `5 files changed, 212 insertions(+)` が出る（`212` は空行の打ち方で少し違ってもよい）
- 本番のタスクの詳細画面に「作業時間」の見出しと「開始」のボタンが出る

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| 10 分以上待っても本番の詳細画面に「作業時間」が出ない | Render の作り直しが失敗し、前の版が動き続けている | ダッシュボードでサービスのログを開き、いちばん上のエラーの行を読む。赤い色で見つからなければ、`Traceback` か `Error` を含む行を探す。手元の `poetry run flask run --debug` で同じエラーが出ないかも確かめる |
| 本番で「作業時間」の欄だけが出ない | 開いたタスクの担当者でも作成者でもないユーザーでログインしている | 自分が作ったタスクを開く |
| 本番で「新しいタスク」を押すと `タスクを作成するプロジェクトがありません。` が出る | 本番にまだプロジェクトが無い | 「新規プロジェクト」でプロジェクトを 1 件作ってから、タスクを作る |
| `fatal: The current branch main has no upstream branch.` | Day 18 の `git push` で `-u` を付けなかった | `git push -u origin main` を打つ |

## 今日手に入れたもの

タスクの詳細画面から作業時間を 3 つの手段で記録できるようになりました。タイマーの「開始」と「停止」、`+30分` のような決まった分のボタン、時間の数を打つ記録画面です。どの手段も最後は `time_spent` に分の数を足します。

タイマーは 1 人 1 つまでです。別のタスクで「開始」を押すと前のタスクのタイマーは止まってそれまでの分が記録されます。

## 今日学んだ用語

| 用語 | 意味 |
|------|------|
| `timedelta` | 2 つの時刻の間の長さを表す値。日時から日時を引くとできる。`timedelta(minutes=25)` で長さを作れる |
| `total_seconds()` | `timedelta` の長さを秒の数で返すメソッド |
| `isnot(None)` | SQLAlchemy で「その列が空でない」（SQL の `IS NOT NULL`）を表す書き方 |
| `FloatField` | 小数を受け取るフォームの入力欄。HTML では `type="number"` になる |
| `NumberRange` | 数が `min` 以上 `max` 以下かを確かめるフォームの決まり |
| `round()` | いちばん近い整数に丸める関数 |
| 405 Method Not Allowed | URL はあるが、その送り方（GET か POST か）は受け付けないという返事 |

## 理解チェック

今日書いたコードと画面に出た結果を思い出しながら答えてみてください。答えは各問のすぐ下にあります。

**Q1. 作業時間の記録画面で `1.5` を記録すると `time_spent` には何が足されますか。なぜその数ですか。**

A. `90` が足されます。`time_spent` は分で持つと決めました。だからビュー関数が `round(1.5 * 60)` で時間を分に直してから足します。

**Q2. `start_timer` の最初に `if self.start_at is not None: return` が無いとします。動いているタイマーで「開始」を押すと何が起きますか。**

A. `start_at` が今の時刻で上書きされます。それまで動いていた分は記録されずに消えます。最初の `if` はもう動いているタイマーを始め直さないための行です。

**Q3. 「開始」のボタンを `<a href="/tasks/1/start">` のリンクにしないのはなぜですか。**

A. タイマーを動かすとデータベースが書き換わるからです。リンクは GET で開きます。ブラウザの先読みなどで開いただけでも書き換わってしまいます。書き換えは POST のボタンに限ります。`csrf_token` の合言葉で本人の操作かも確かめます。

## 次回予告

明日の Day 27 ではプロジェクトとタスクをキーワード 1 つでまとめて探せる検索画面を作ります。

今日までにタスクには説明・コメント・作業時間がたまってきました。数が増えたタスクの中から目当ての 1 件を見つける入口を作ります。

---

## 次に読むもの

- 前の日: [Day 25](./day25_管理者のユーザー管理.md)
- 次の日: [Day 27](./day27_横断検索.md)
- 最初の日: [Day 1](./day01_ターミナルを開きPythonを入れて値と変数を試す.md)

<!-- textlint-disable ja-technical-writing/ja-no-mixed-period, ja-technical-writing/no-doubled-conjunction, ja-technical-writing/no-exclamation-question-mark -->

---

## 奥付

| | |
|---|---|
| タイトル | Day 26: 作業時間の記録 |
| 著者 | 磯貝光佑 |
| 版 | 第1版（2026年10月31日） |

© 2026 磯貝光佑

本書は購入者個人の利用に限ります。本書に掲載されたコードの写経、および自分のプロジェクトへの転用・改変は自由です。本書（PDF・Markdown）および付属コードの再配布・転売・第三者との共有は、形態を問わず禁止します。

<!-- textlint-enable ja-technical-writing/ja-no-mixed-period, ja-technical-writing/no-doubled-conjunction, ja-technical-writing/no-exclamation-question-mark -->
