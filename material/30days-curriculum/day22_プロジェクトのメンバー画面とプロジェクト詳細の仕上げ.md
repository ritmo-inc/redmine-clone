# Day 22: プロジェクトのメンバー画面と、プロジェクト詳細の仕上げ

Day 21 でタスクの一覧ができました。担当者の選択欄には 2 人目のユーザー taro も並びます。ただ、taro はまだ、Day 18 で作った`社内ポータルの改修（第2期）`のメンバーではありません。だから担当者に選ぶと断られ、taro のプロジェクトの一覧にもこのプロジェクトは出てきません。この Day の画像では、プロジェクトの名前が「社内報」、自分のユーザーの名前が `hanako` になっています。

今日はプロジェクトに人を足したり外したりする画面を作ります。あわせて Day 17 から空けておいたプロジェクト詳細のボタンの場所とタスクの表を埋めます。

## 今日のゴール

今日の終わりにはプロジェクトの作成者がメンバー画面から人を足したり外したりできるようになります。プロジェクトの詳細画面にはメンバー画面・編集・削除へ進むボタンが付きます。その下にはそのプロジェクトのタスクが表で並びます。

![メンバーの表に hanako（作成者）と taro（メンバー）が並び、taro の行に外すボタンがあるメンバー画面](./screenshots/day22/members-full.png)

- [ ] `app/routes/project.py` にメンバー画面・追加・外すの 3 つのビュー関数を書く
- [ ] メンバー画面のテンプレート `members.html` を書く
- [ ] プロジェクト詳細にメンバー・編集・削除のボタンと、タスクの表を足す
- [ ] タスクの作成画面に「キャンセル」を足す
- [ ] ブラウザで taro を足して外し、taro でログインして見え方を比べる
- [ ] 今日の変更を commit する

## なぜこれをやるのか

このアプリでプロジェクトを見られる人を決めているのはメンバーの表です。プロジェクト一覧は「自分がメンバーになっているプロジェクト」だけを並べます。タスクの作成画面のプロジェクトの選択肢も自分が入っているプロジェクトだけです。

メンバーを足す画面が無いと、プロジェクトは作った人ひとりのものから広がりません。taro に原稿の仕事を頼んでも、taro はそのプロジェクトを開けず、タスクを足すこともできません。今日の画面で、作成者が誰を入れるかを決められるようにします。

今日は新しいモデルを作りません。Day 15 で作ったメンバーの中間テーブル（プロジェクトと人の組を 1 行ずつ持つ表）を画面から読み書きします。

```mermaid
erDiagram
    project ||--o{ project_members : "メンバー"
    user ||--o{ project_members : "入っている"
    project {
        int id
        string name
        int created_by
    }
    project_members {
        int project_id
        int user_id
    }
    user {
        int id
        string name
    }
```

`project.members.append(user)` で `project_members` に 1 行増え、`project.members.remove(user)` で 1 行消えます。今日のビューがデータベースを変える操作はこの 2 つだけです。

## 実装ステップ一覧

| ステップ | 作業内容 | 所要時間 |
|---------|---------|---------|
| Step 1 | メンバーのビューを書く | 43分 |
| Step 2 | メンバー画面を書く | 27分 |
| Step 3 | プロジェクト詳細にボタンとタスクの表を足す | 13分 |
| Step 4 | タスクの作成画面にキャンセル（タスク一覧へ）を足す | 8分 |
| Step 5 | flask run で画面を開いて確かめる | 10分 |
| Step 6 | git add と git commit でこの Day の終わりを残す | 3分 |

**合計時間**: 約 104 分です。

表の分は手を動かす時間です。説明を読む時間とエラーを直す時間に 10 分ほどを足して全部で約 114 分を見込んでください。Step 1 では 107 行を足します。Step 1 の後で一度休むと続けやすくなります。

### Step 1: メンバーのビューを書く（43分）

`app/routes/project.py` の最後に 3 つのビュー関数を足します。

| 関数 | URL | 受け付ける | すること |
|------|-----|-----------|---------|
| `members` | `/projects/<番号>/members/` | GET | メンバーの表と、追加のフォームを出す |
| `add_member` | `/projects/<番号>/members/add/` | POST | 選んだ人をメンバーに足し、メンバー画面へ戻す |
| `remove_member` | `/projects/<番号>/members/<人の番号>/remove/` | POST | その人をメンバーから外し、メンバー画面へ戻す |

画面を持つのは `members` だけです。足す・外すはデータベースを変えるので POST だけにします。終わったらメンバー画面へ送り返します。Day 18 の `delete` と同じ考え方です。権限が無くて断るときも、詳細の画面ではなくメンバー画面へ戻します。足す・外すのボタンがあるのはメンバー画面なので、そこへ戻れば続けて別の操作を選べるからです。

```text
app/routes/project.py
├── check_project_access
├── list_projects
├── detail
├── create
├── edit
├── delete
├── members         ← 今日足す
├── add_member      ← 今日足す
└── remove_member   ← 今日足す（ファイルの最後）
```

ファイルの先頭の import はそのままで足ります。`ProjectMemberForm`（人を 1 人選ぶフォーム）は Day 18 で `ProjectForm` と 1 行にまとめて読み込みました。`User` も読み込んであります。

#### members の骨組みを書く

```python
# filepath: app/routes/project.py
# ◆ delete の後に追加
@project_bp.route("/<int:project_id>/members/", methods=["GET"])
@login_required
def members(project_id):
    project = db.get_or_404(Project, project_id)

    # アクセス権限をチェック
    if not check_project_access(project):
        abort(403)

    # メンバー管理権限をチェック（作成者または管理者のみ）
    can_manage = current_user.is_admin or project.created_by == current_user.id

    form = ProjectMemberForm()

    return render_template(
        "project/members.html", project=project, form=form, can_manage=can_manage
    )
```

ファイルの最後の関数 `delete` の下に 2 行空けて書きます。

メンバーの表を見てよい人はプロジェクトを見てよい人と同じです。そこで詳細画面の `detail` と同じ `check_project_access`（作成者・管理者・メンバーなら `True` を返す関数）で確かめ、見てよい人でなければ `detail` と同じく 403 の画面にします。

見る操作と変える操作では許す人の範囲が違います。人を足したり外したりできるのは管理者と作成者だけです。その判定の結果を `can_manage` に入れてテンプレートに渡します。Step 2 の画面は `can_manage` が `True` のときだけ追加のフォームと「外す」のボタンを出します。

#### 足せる人を集める

```python
# filepath: app/routes/project.py
# ◆ members を置き換え
# ...
    can_manage = current_user.is_admin or project.created_by == current_user.id

    # 追加可能なユーザー一覧（まだメンバーでないユーザー）
    eligible_users = []
    if can_manage:
        current_member_ids = [member.id for member in project.members]
        eligible_users = (
            db.session.execute(
                db.select(User).filter(
                    User.is_active.is_(True), User.id.notin_(current_member_ids)
                )
            )
            .scalars()
            .all()
        )

    form = ProjectMemberForm()
# ...
```

先頭と最後の `# ...` は「ここは今の行のまま」の印で打ちません。`can_manage = …` の行と `form = ProjectMemberForm()` の行の間に空行と `# 追加可能な…` から `)` までを差し込みます。

選択欄に出すのは「有効なユーザーのうち、まだメンバーでない人」です。すでに入っている人を選べても意味がありません。

`[member.id for member in project.members]` は内包表記（`for` で取り出した 1 つずつから新しいリストを作る書き方）です。今のメンバーの番号を `[1]` のようなリストに集めます。

`db.select(User).filter(A, B)` の `A` と `B` はカンマで並べると「両方を満たす」になります。`User.is_active.is_(True)` は有効なユーザー、`User.id.notin_(…)` は「番号がリストに入っていない」という条件です。`notin_` はリストに入っているものを選ぶ `in_` の逆です。

`.scalars().all()` はプロジェクト一覧の `list_projects` と同じ書き方です。結果を `User` のリストにします。

管理できない人には選択欄を出しません。だから `if can_manage:` の外では `eligible_users` を空のリストのままにします。データベースに無駄な問い合わせをしません。

#### 選択欄に選択肢を入れる

```python
# filepath: app/routes/project.py
# ◆ members を置き換え
# ...
    form = ProjectMemberForm()
    form.user_id.choices = [
        (user.id, f"{user.name} ({user.email})") for user in eligible_users
    ]

    return render_template(
# ...
```

`form = ProjectMemberForm()` の行と空行の下の `return render_template(` の行の間に 3 行を差し込みます。

`ProjectMemberForm` の `user_id` は選択欄（`SelectField`）です。選択肢はフォームのクラスに書けません。誰がまだメンバーでないかは画面を開いたときのデータベースで決まるからです。そこでビューの中で `choices` に入れます。

選択肢は `(値, 画面に出す文字)` の組のリストです。値は人の番号です。画面には `taro (taro@example.com)` のように名前とメールアドレスを出します。同じ名前の人がいてもメールアドレスで見分けられます。

#### add_member の骨組みを書く

```python
# filepath: app/routes/project.py
# ◆ members の後に追加
@project_bp.route("/<int:project_id>/members/add/", methods=["POST"])
@login_required
def add_member(project_id):
    project = db.get_or_404(Project, project_id)

    # メンバー管理権限をチェック
    if not (current_user.is_admin or project.created_by == current_user.id):
        flash("メンバーを追加する権限がありません。", "error")
        return redirect(url_for("project.members", project_id=project_id))

    form = ProjectMemberForm()

    return redirect(url_for("project.members", project_id=project_id))
```

`members` の関数の下に 2 行空けて書きます。

権限の確かめは画面のボタンを隠すだけでは足りません。ボタンが無くても POST はブラウザの開発者ツールやほかのプログラムから送れます。だから送られてきた側の `add_member` でも管理者か作成者かを確かめます。

最後の `return redirect(…)` は足せたときも失敗したときもメンバー画面へ送り返す行です。POST の後は画面を返さずに別の URL へ送り返します。こうしておけばブラウザの再読み込みで同じ POST が二重に送られません。

#### 送られた人が選択肢にあるかを確かめる

```python
# filepath: app/routes/project.py
# ◆ add_member を置き換え
# ...
    form = ProjectMemberForm()

    # 追加可能なユーザー一覧を設定
    current_member_ids = [member.id for member in project.members]
    eligible_users = (
        db.session.execute(
            db.select(User).filter(
                User.is_active.is_(True), User.id.notin_(current_member_ids)
            )
        )
        .scalars()
        .all()
    )
    form.user_id.choices = [
        (user.id, f"{user.name} ({user.email})") for user in eligible_users
    ]

    return redirect(url_for("project.members", project_id=project_id))
```

`form = ProjectMemberForm()` の行と最後の `return redirect(…)` の間に空行と `# 追加可能な…` から `]` までを差し込みます。中身は `members` で書いた選択肢の作り方と同じです。

画面を出さない `add_member` でも選択肢を作る理由はフォームの検査です。`SelectField` は送られてきた値が `choices` の中にあるかを確かめます。`choices` が無いと検査の時点で `TypeError: Choices cannot be None.` で止まります。

この検査があるので送られた番号は「有効でまだメンバーでない人」に限られます。番号を書き換えてすでにメンバーの人や無効にした人を送られても検査を通りません。

#### 選ばれた人をメンバーに足す

```python
# filepath: app/routes/project.py
# ◆ add_member を置き換え
# ...
    ]

    if form.validate_on_submit():
        try:
            user = db.session.get(User, form.user_id.data)
            if user:
                project.members.append(user)
                db.session.commit()
                flash(f"{user.name}をプロジェクトメンバーに追加しました。", "success")
            else:
                flash("指定されたユーザーが見つかりません。", "error")
        except Exception:
            db.session.rollback()
            flash("メンバー追加中にエラーが発生しました。", "error")

    return redirect(url_for("project.members", project_id=project_id))
```

選択肢のリストを閉じる `]` の行と最後の `return redirect(…)` の間に空行と `if` から最後の `flash` までを差し込みます。

`form.user_id.data` は選ばれた人の番号です。フォームのクラスで `coerce=int` を付けてあります。だから送られた文字の `"2"` が数の `2` になって入っています。`db.session.get(User, 番号)` はその番号の人を読みます。いなければ `None` を返します。

`project.members.append(user)` は、プロジェクトのメンバーのリストに人を 1 人足す書き方です。`commit` すると `project_members` の表に、そのプロジェクトと taro の組が 1 行増えます。中間テーブルの行を自分で作らなくても、SQLAlchemy がリストの変化から作ります。

#### remove_member を書く

```python
# filepath: app/routes/project.py
# ◆ add_member の後に追加
@project_bp.route("/<int:project_id>/members/<int:user_id>/remove/", methods=["POST"])
@login_required
def remove_member(project_id, user_id):
    project = db.get_or_404(Project, project_id)
    user = db.get_or_404(User, user_id)

    # メンバー管理権限をチェック
    if not (current_user.is_admin or project.created_by == current_user.id):
        flash("メンバーを削除する権限がありません。", "error")
        return redirect(url_for("project.members", project_id=project_id))

    return redirect(url_for("project.members", project_id=project_id))
```

`add_member` の関数の下に 2 行空けて書きます。

URL に番号が 2 つ入ります。`<int:project_id>` がプロジェクトの番号、`<int:user_id>` が外す人の番号です。どちらも同じ名前の引数で受け取ります。外す人は画面の行ごとに違います。そこでフォームの欄ではなく URL に入れて送ります。

#### 作成者を守ってから外す

```python
# filepath: app/routes/project.py
# ◆ remove_member を置き換え
# ...
        flash("メンバーを削除する権限がありません。", "error")
        return redirect(url_for("project.members", project_id=project_id))

    # プロジェクト作成者は削除できない
    if user.id == project.created_by:
        flash("プロジェクト作成者をメンバーから削除することはできません。", "error")
        return redirect(url_for("project.members", project_id=project_id))

    try:
        project.members.remove(user)
        db.session.commit()
        flash(f"{user.name}をプロジェクトメンバーから削除しました。", "success")
    except Exception:
        db.session.rollback()
        flash("メンバー削除中にエラーが発生しました。", "error")

    return redirect(url_for("project.members", project_id=project_id))
```

権限の `if` の中の `flash` と `return redirect(…)` の 2 行の下に空行と `# プロジェクト作成者は…` から最後までを書きます。元からあった最後の `return redirect(…)` はこのコードの最後の行と同じものです。2 つにならないよう 1 つだけ残します。

作成者を外せないようにしている理由はプロジェクト一覧の作りにあります。一覧はメンバーの表だけを見て並べます。作成者がメンバーから抜けると自分で作ったプロジェクトが自分の一覧から消えます。

`project.members.remove(user)` は `append` の逆です。`commit` すると `project_members` の行が 1 つ消えます。消えるのは組の行だけです。ユーザーとプロジェクトはそのまま残ります。

メンバーでない人の番号を URL に入れて送られたときは `remove` が例外を出します。`except` がそれを受けて `rollback` します。画面には「メンバー削除中にエラーが発生しました。」が出てメンバー画面へ戻ります。書き換えた番号でデータベースが変わらない点は `add_member` の選択肢の検査と同じです。

#### 確認方法

`redmine-clone` の中で次を打ちます。

```text
poetry run flask routes
```

```text
Endpoint                   Methods    Rule
-------------------------  ---------  --------------------------------------------------------
project.add_member         POST       /projects/<int:project_id>/members/add/
project.create             GET, POST  /projects/create/
project.delete             POST       /projects/<int:project_id>/delete/
project.detail             GET        /projects/<int:project_id>/
project.detail             GET        /projects/<int:project_id>
project.edit               GET, POST  /projects/<int:project_id>/edit/
project.list_projects      GET        /projects/
project.members            GET        /projects/<int:project_id>/members/
project.remove_member      POST       /projects/<int:project_id>/members/<int:user_id>/remove/
```

`project.` で始まる行だけを抜き出しました。実際にはほかの行も上下に並びます。`remove_member` の URL が長いので `Rule` の列の幅も広がっています。

#### 確認ポイント

- `project.members`・`project.add_member`・`project.remove_member` の 3 行が増えている
- `project.add_member` と `project.remove_member` の `Methods` が `POST` だけになっている

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `AssertionError: View function mapping is overwriting an existing endpoint function: project.members` | `members` を 2 回書いた | ファイルの中で `def members` を探し、1 つだけ残す |
| `IndentationError: unexpected indent` | `form.user_id.choices = [` の行頭の空白が 4 個でない | `form = ProjectMemberForm()` の行と行頭をそろえる |
| `TypeError: Choices cannot be None.`（Step 5 で「追加」を押したときに出る） | `add_member` に `form.user_id.choices = [` からの 3 行が無い | 「送られた人が選択肢にあるかを確かめる」のコードと見比べて足す |
| `AttributeError: Neither 'InstrumentedAttribute' object nor 'Comparator' object associated with User.id has an attribute 'not_in_'` で始まる文（Step 2 で画面を開いたときに出る） | `notin_` の綴りが違う | `notin_`（`not` と `in` の間に下線なし、最後に下線 1 本）と打ち直す |

### Step 2: メンバー画面を書く（27分）

メンバー画面のテンプレートを作ります。49 行あるので 4 回に分けて書きます。

```text
app/templates/project/
├── _form.html
├── detail.html
├── edit.html
├── list.html
├── members.html   ← 今作る
└── new.html
```

画面は上から 3 つの部分に分かれます。

```mermaid
flowchart TD
    A["パンくずリスト<br>プロジェクト一覧 / プロジェクトの名前 / メンバー"] --> B["メンバーの表<br>名前・担当タスク・役割・外す"]
    B --> C{"can_manage"}
    C -->|True| D["メンバー追加の見出しと選択欄"]
    C -->|False| E["何も出さない"]
```

#### 外側と表の見出しを書く

`app/templates/project` を右クリックして `New File...` で `members.html` を作ります。

```html
{# filepath: app/templates/project/members.html #}
{% extends "base.html" %} {% block title %}{{ project.name }} - メンバー{% endblock %}
{% block content %}
<div class="page">
  <nav class="breadcrumb">
    <a class="breadcrumb-item" href="{{ url_for('project.list_projects') }}">プロジェクト一覧</a>
    <a class="breadcrumb-item" href="{{ url_for('project.detail', project_id=project.id) }}">{{ project.name }}</a>
    <span class="breadcrumb-item active">メンバー</span>
  </nav>
  <h1 class="page-title mb-4">メンバー</h1>
  <table class="table align-middle table-card">
    <thead>
      <tr><th>メンバー</th><th>担当タスク</th><th>役割</th><th></th></tr>
    </thead>
    <tbody>
    </tbody>
  </table>
</div>
{% endblock %}
```

上の `<nav class="breadcrumb">` は、Day 19 のタスク詳細と同じパンくずリスト（今いる場所をリンクの並びで示すもの）です。プロジェクトの名前を押すと詳細画面へ戻れます。

表の見出しは 4 列です。最後の `<th></th>` は空です。ここは行ごとの「外す」のボタンを置く列です。`<tbody>` の中身は次のコードで書きます。

#### メンバーを 1 人 1 行で並べる

```html
{# filepath: app/templates/project/members.html #}
{# ◆ block content を置き換え #}
{# ... #}
    <tbody>
      {% for member in project.members %}
      <tr>
        <td><span class="user-avatar avatar-sm">{{ member.name[0] }}</span>{{ member.name }} <small class="text-muted">{{ member.email }}</small></td>
        <td>{{ member.assigned_tasks|selectattr("project_id", "equalto", project.id)|list|length }}</td>
        <td><span class="status-badge status-{{ 'warning' if project.created_by == member.id else 'info' }}">{{ "作成者" if project.created_by == member.id else "メンバー" }}</span></td>
        <td class="text-end">
        </td>
      </tr>
      {% else %}
      <tr><td colspan="4" class="text-muted">メンバーが登録されていません。</td></tr>
      {% endfor %}
    </tbody>
{# ... #}
```

`{# ... #}` は Jinja の書き方の「今の行のまま」の印で打ちません。`<tbody>` と `</tbody>` の行の間に 11 行を差し込みます。

名前の前の `<span class="user-avatar avatar-sm">{{ member.name[0] }}</span>` は、名前の頭の 1 文字を小さな丸に入れて顔の代わりに見せる部分です。`member.name[0]` は Day 2 の文字の取り出しと同じで、名前の 1 文字目です。`user-avatar` が丸の見た目、`avatar-sm` が小さい大きさを決める `tokens.css` の class です。役割の列は Day 13 と同じ縁取りの札で、作成者を茶（`status-warning`）、ほかのメンバーを灰色（`status-info`）にします。外すボタンの列の `text-end` は、ボタンを列の右端に寄せる Bootstrap の class です。

`{% for %}` の中に `{% else %}` を書くとリストが空のときだけ `else` の下が出ます。作成者はプロジェクトを作った時点でメンバーへ入ります。だから普段は空になりません。それでも表が空のまま何も出ない画面を避けるために書いておきます。

担当タスクの列はフィルター（`|` の後ろに書いて値を変える Jinja の部品）を 4 つつないでいます。

```mermaid
flowchart LR
    A["member.assigned_tasks<br>その人が担当の全タスク"] -->|"selectattr(…)"| B["project_id が<br>このプロジェクトのものだけ"]
    B -->|list| C["リストにする"]
    C -->|length| D["件数"]
```

`assigned_tasks` はユーザーに付けてある関係です。その人が担当のタスクがリストで入っています。ほかのプロジェクトのタスクも混ざっています。`selectattr("project_id", "equalto", project.id)` は `project_id` の値がこのプロジェクトの番号と等しいものだけを残します。`selectattr` の結果は 1 つずつ取り出す途中の形です。そこで `list` でリストにしてから `length` で数えます。

役割の列の `"作成者" if 条件 else "メンバー"` は Python の `A if 条件 else B` と同じ書き方です。プロジェクトを作った人の行にだけ「作成者」と出します。

#### 外すボタンを書く

```html
{# filepath: app/templates/project/members.html #}
{# ◆ block content を置き換え #}
{# ... #}
        <td class="text-end">
          {% if can_manage and project.created_by != member.id %}
          <form action="{{ url_for('project.remove_member', project_id=project.id, user_id=member.id) }}" method="POST"
            onsubmit="return confirm('このメンバーをプロジェクトから外してもよろしいですか？')">
            <input type="hidden" name="csrf_token" value="{{ csrf_token() }}" />
            <button type="submit" class="btn btn-sm btn-outline-danger">外す</button>
          </form>
          {% endif %}
        </td>
{# ... #}
```

行の最後にある中が空の `<td>` と `</td>` の間に 7 行を差し込みます。

ボタンを出す条件は 2 つです。見ている人が管理者か作成者であること（`can_manage`）と、その行が作成者でないことです。作成者は Step 1 で外せないようにしました。だから作成者の行にはボタンを出しません。

`url_for` に `project_id` と `user_id` の 2 つを渡すと `/projects/1/members/2/remove/` の形の URL ができます。`csrf_token` の見えない欄は Day 18 のプロジェクトの削除のボタンと同じ合言葉です。

確認の小窓の文には外す人の名前を入れていません。ここは名前を入れてはいけない場所です。

| 段階 | 名前が `x');alert(1);//` の人の場合 |
|------|----------------------------------|
| Jinja が書き出す | `'` を `&#39;` に変えて HTML に書く（自動エスケープ） |
| ブラウザが属性を読む | `onsubmit="…"` の中の `&#39;` を `'` に戻す |
| JavaScript として動く | `confirm('x')` で文字が閉じ、続きの `alert(1)` が命令として動く |

`onsubmit` の中身はブラウザが HTML の属性として読んだ後に JavaScript として動きます。自動エスケープで変えた文字はその間に元へ戻ってしまいます。だから利用者が決められる値（名前など）を `onsubmit` に入れず、決まった文だけを出します。

#### メンバー追加のフォームを書く

```html
{# filepath: app/templates/project/members.html #}
{# ◆ block content を置き換え #}
{# ... #}
  </table>

  {% if can_manage %}
  <h2 class="section-title mt-4">メンバー追加</h2>
  {% if form.user_id.choices %}
  <form action="{{ url_for('project.add_member', project_id=project.id) }}" method="POST" class="d-flex gap-2 form-card">
    {{ form.csrf_token }}
    {{ form.user_id(class="form-select w-auto") }}
    {{ form.submit(class="btn btn-primary") }}
  </form>
  {% else %}
  <p class="text-muted">追加できるユーザーがいません。</p>
  {% endif %}
  {% endif %}
</div>
{# ... #}
```

`</table>` と `</div>` の行の間に空行と外側の `{% if can_manage %}` から最後の `{% endif %}` までを差し込みます。

外側の `if` で管理できる人にだけ見出しとフォームを出します。内側の `if` は選択肢が 1 つも無いときの分かれ道です。全員がもうメンバーなら `choices` は空のリストです。空のリストは `if` では「無い」と同じに扱われます。そのときは選択欄の代わりに「追加できるユーザーがいません。」と出します。

`{{ form.user_id(class="…") }}` は Step 1 で入れた選択肢を `<option>` に並べた `<select>` を書き出します。`{{ form.submit(…) }}` はフォームのクラスの「追加」のボタンです。見出しの `section-title` は画面の中の小見出しの大きさを決める `tokens.css` の class です。`<form>` の `form-card` は Day 13 と同じで、選択欄とボタンを白い面で囲みます。

`{{ form.csrf_token }}` はフォームが持つ合言葉の欄を見えない入力欄として書き出します。送られる欄の名前（`csrf_token`）と値は外すボタンの `csrf_token()` と同じです。違うのは `id="csrf_token"` が付くことだけです。フォームのクラスを使う画面ではこちらを使います。クラスを持たないボタンだけのフォームでは `csrf_token()` を使います。

#### 確認方法

プロジェクトの詳細画面にはまだメンバー画面へのボタンがありません。URL を直接打って開きます。

```text
poetry run flask run --debug
```

Day 21 の最後にログアウトしたので、ナビの「ログイン」から、プロジェクトを作ったはなこ（`hanako@example.com`・パスワード `aikotoba456`）でログインします。ナビの「プロジェクト」から`社内ポータルの改修（第2期）`を開きます。アドレスバーの URL の最後に `members/` を足して開きます（`http://127.0.0.1:5000/projects/1/` なら `http://127.0.0.1:5000/projects/1/members/`）。

![メンバーの表に hanako（作成者）が 1 行あり、その下にメンバー追加の見出しと taro を選んだ選択欄が出たメンバー画面](./screenshots/day22/members.png)

表に自分の行が「作成者」で出て、その下に「メンバー追加」の見出しと選択欄が出れば正しく動いています。選択欄には taro が名前とメールアドレスで並びます。自分の行の担当タスクは `4` です。Day 21 までに作った 4 件は、どれも自分が担当です。まだ「追加」は押さずに Ctrl+C で止めます。

#### 確認ポイント

- 自分の行の役割が「作成者」で、「外す」のボタンが無い
- 「メンバー追加」の見出しの下に、`taro (taro@example.com)` の入った選択欄と「追加」のボタンが並ぶ

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `jinja2.exceptions.TemplateSyntaxError: Encountered unknown tag 'endblock'.` の後に `looking for 'endfor'` と続く文 | `{% endfor %}` が無い | 2 つ目のコードの `{% endfor %}` の行を足す |
| `werkzeug.routing.exceptions.BuildError: Could not build url for endpoint 'project.remove_members'` で始まる文 | `url_for` の名前が関数の名前と違う | 末尾の `Did you mean` の後の名前を見て、`project.remove_member` に直す |
| 「メンバー追加」の見出しが出ない | Step 1 の `render_template` に `can_manage=can_manage` が無い | 「members の骨組みを書く」のコードの最後の 3 行と見比べる |
| `/login` を開いても、ログイン画面にならずトップページに移る | 誰かでログインしたまま。Day 12 の `login` は、ログイン中の人をトップページへ送る | ナビの右端の名前を見る。`はなこ` ならそのまま進む。`taro` なら「ログアウト」を押し、はなこでログインし直す |
| 選択欄が出ず「追加できるユーザーがいません。」と出る | taro（Day 12 に `flask shell` で入れたユーザー）がいないか、もうメンバーに入っている | 表に taro の行があれば、もう入っている。無ければログアウトしてナビの「登録」から、ユーザー名 `taro`・メールアドレス `taro@example.com`・パスワード `himitsu123` で登録し、自分のユーザーでログインし直す |

### Step 3: プロジェクト詳細にボタンとタスクの表を足す（13分）

Day 17 で作ったプロジェクトの詳細画面には見出しの右に中身の無い `<div class="page-actions">` があります。ここに 3 つのボタンを置きます。画面の下にはそのプロジェクトのタスクの表を足します。

#### メンバー・編集・削除のボタン

```html
{# filepath: app/templates/project/detail.html #}
{# ◆ block content を置き換え #}
{# ... #}
    <div class="page-actions">
      <a href="{{ url_for('project.members', project_id=project.id) }}" class="btn btn-outline-secondary btn-sm">メンバー</a>
      {% if current_user.is_admin or project.created_by == current_user.id %}
      <a href="{{ url_for('project.edit', project_id=project.id) }}" class="btn btn-outline-secondary btn-sm">編集</a>
      <form action="{{ url_for('project.delete', project_id=project.id) }}" method="POST"
        onsubmit="return confirm('このプロジェクトを、中のタスクも一緒に削除します。取り消せません。')">
        <input type="hidden" name="csrf_token" value="{{ csrf_token() }}" />
        <button type="submit" class="btn btn-outline-danger btn-sm">削除</button>
      </form>
      {% endif %}
    </div>
  </div>

  <div class="panel">
{# ... #}
```

`<div class="page-actions">` の行とその下の `</div>` の行の間に 9 行を差し込みます。下の 3 行は今ある行です。差し込む場所の目印にします。

「メンバー」と「編集」は画面を開くだけなのでリンク（`<a>`）です。「削除」はデータベースを変えます。だから Day 18 の一覧の削除と同じく `csrf_token` 入りの POST のフォームで送ります。

「メンバー」のボタンは詳細画面を見られる人全員に出します。「編集」と「削除」は `{% if %}` で囲み、作成者か管理者にだけ出します。Day 18 の一覧で付けた条件と同じ `current_user.is_admin or project.created_by == current_user.id` です。押しても断られるボタンは見せません。権限は見せる側と押された先のビューの両方で確かめます。メンバーの taro には「メンバー」だけが見え、作成者の hanako と管理者には 3 つ全部が見えます。

確認の小窓の文は「このプロジェクトを、中のタスクも一緒に削除します。」です。「OK」を押したときに何が消えるかを、押す前に知らせるためです。中で起きることは次の図のとおりです。

```mermaid
sequenceDiagram
    participant F as delete
    participant S as SQLAlchemy
    participant D as データベース
    F->>S: db.session.delete(project)
    S->>D: そのプロジェクトのタスクを消す（cascade）
    S->>D: プロジェクトを消す
    F->>F: commit して「プロジェクトが削除されました。」
```

Day 16 で `Project` の `tasks` に `cascade="all, delete-orphan"` を書きました。だから「OK」を押すと、タスクの入ったプロジェクトでも消え、そのタスクも一緒に消えます。Day 16 と Day 17 の片付けで、`db.session.delete(p)` だけでタスクの表まで空になったのと同じ動きです。タスクが残っているから断られる、ということは起きません。小窓の文に「中のタスクも一緒に」と書いてあるのは、このためです。消したくないプロジェクトでは「キャンセル」を押します。

このプロジェクトは Day 23 からも使います。ここで「削除」を押して確かめないでください。押すとプロジェクトとそのタスクが全部消え、消したものは元に戻せません。


#### タスクの表を置く

```html
{# filepath: app/templates/project/detail.html #}
{# ◆ block content を置き換え #}
{# ... #}
      {{ "%.1f"|format(statistics.completion_rate) }}%
    </div>
  </div>

  <div class="d-flex justify-content-between align-items-center mb-2">
    <h2 class="section-title mb-0">タスク一覧（{{ tasks|length }}件）</h2>
    <a href="{{ url_for('task.create') }}" class="btn btn-primary btn-sm">新規タスク</a>
  </div>
  {% with selectable = false %}{% include "task/_table.html" %}{% endwith %}
</div>
{# ... #}
```

進み具合の棒の `</div>` 2 つの下に空行と見出しの `<div>` から `{% with %}` の行までの 6 行を差し込みます。`<div class="page">` を閉じる最後の `</div>` はその下に残ります。

`tasks` は詳細画面のビュー `detail` がテンプレートに渡しているリストです。このプロジェクトのタスクが新しい順に入っています。`{{ tasks|length }}` で件数を見出しに出します。

表は Day 21 で作った部品 `task/_table.html` をそのまま読み込みます。タスクの一覧画面と同じ列で並びます。列を足す日が来ても直すのは部品の 1 か所です。

`{% with selectable = false %}` から `{% endwith %}` の間だけ `selectable` という名前が `false` になります。`_table.html` は `selectable` が真のときだけ一括完了のチェックボックスの列を出します。詳細画面には一括完了のボタンが無いので列を出しません。

`with` を書かなくても `selectable` は「無い名前」になります。無い名前は `if` では偽と同じに扱われます。だから画面の結果は変わりません。それでも `with` で書いておけば `detail.html` を読むだけで「この表にはチェックボックスが無い」と分かります。

#### 確認方法

```text
poetry run flask run --debug
```

ログインして、ナビの「プロジェクト」から`社内ポータルの改修（第2期）`を開きます。

![見出しの右にメンバー・編集・削除のボタンが並び、下にタスク一覧（4件）の表が出たプロジェクトの詳細画面](./screenshots/day22/project-detail.png)

見出しの右に 3 つのボタンが並び、下に「タスク一覧（件数）」の見出しとタスクの表が出れば正しく動いています。Day 21 までのとおりに進めていれば `タスク一覧（4件）` で、Day 21 の一覧と同じ新しい順に 4 行が並びます。表の行のタイトルを押すとタスクの詳細画面へ進みます。確かめたら Ctrl+C で止めます。

#### 確認ポイント

- 見出しの右に「メンバー」「編集」「削除」の 3 つのボタンが並ぶ
- 「タスク一覧（件数）」の見出しの件数と、表の行の数が同じ
- 表に「選択」の列が無い

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `jinja2.exceptions.TemplateSyntaxError: Encountered unknown tag 'endblock'.` の後に `looking for 'endwith'` と続く文 | `{% endwith %}` が無い | `{% with %}` の行の最後に `{% endwith %}` を足す |
| `werkzeug.routing.exceptions.BuildError: Could not build url for endpoint 'project.member'` で始まる文 | `url_for` の名前が `members` の関数名と違う | 末尾の `Did you mean` の後の `project.members` に直す |
| `jinja2.exceptions.TemplateNotFound: task/_table.html` | Day 21 の部品の名前か置き場が違う | `app/templates/task/_table.html` にあるかを見る |
| 表に「選択」の列とチェックボックスが出る | `selectable = false` が `true` になっている | `false` に直す |

### Step 4: タスクの作成画面にキャンセル（タスク一覧へ）を足す（8分）

Day 19 でタスクの作成画面を作ったときは戻る先のタスク一覧がまだありませんでした。Day 21 で一覧ができました。そこで何も保存せずに一覧へ戻る「キャンセル」を足します。

```mermaid
flowchart LR
    A["タスク一覧"] -->|新しいタスク| B["作成画面"]
    B -->|保存| C["タスクの詳細"]
    B -->|キャンセル| A
```

```html
{# filepath: app/templates/task/new.html #}
{# ◆ block content を置き換え #}
{# ... #}
    <button type="submit" class="btn btn-primary">保存</button>
    <a href="{{ url_for('task.list_tasks') }}" class="btn btn-secondary">キャンセル</a>
  </form>
{# ... #}
```

「保存」のボタンの行と `</form>` の行の間に 1 行を差し込みます。

キャンセルはフォームを送らないただのリンク（`<a>`）です。`<form>` の中に置いてあっても押すと一覧の URL を開くだけです。入力した値はどこにも送られません。Day 20 の編集画面のキャンセルも同じくフォームを送らない `<a>` でした。

#### 確認方法

```text
poetry run flask run --debug
```

ログインして `http://127.0.0.1:5000/tasks/create/` を開きます。「保存」のボタンが見えるところまで画面を下へ送ります。

![タスクの作成画面の下の端に、赤い保存と灰色の枠のキャンセルのボタンが並ぶ](./screenshots/day22/task-new-cancel.png)

「保存」の右に灰色の枠の「キャンセル」が並べば正しく動いています。押すとタスク一覧に移ります。アドレスバーは `http://127.0.0.1:5000/tasks/` になります。確かめたら Ctrl+C で止めます。

#### 確認ポイント

- 「保存」の右に「キャンセル」のボタンが出る
- 「キャンセル」を押すと `/tasks/` のタスク一覧が開き、タスクは増えていない

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `werkzeug.routing.exceptions.BuildError: Could not build url for endpoint 'task.list'` で始まる文 | 一覧の関数の名前は `list_tasks` | `url_for('task.list_tasks')` に直す。末尾の `Did you mean` に出る `task.edit` は編集画面の関数なので当てにしない |

### Step 5: flask run で画面を開いて確かめる（10分）

メンバーを足したり外したりします。最後はメンバーになった taro からの見え方を確かめます。

```text
poetry run flask run --debug
```

#### taro を足す

1. 自分のユーザー（画像では hanako）でログインし、`社内ポータルの改修（第2期）`の詳細画面で「メンバー」を押す
2. 選択欄で `taro (taro@example.com)` を選び、「追加」を押す

![上に taro をプロジェクトメンバーに追加しましたのお知らせが出て、表に taro の行が増えたメンバー画面](./screenshots/day22/member-added.png)

上に緑の枠で `taroをプロジェクトメンバーに追加しました。` が出ます。表には taro の行が「メンバー」で増えます。taro の行にだけ「外す」のボタンが出ます。足せる人がいなくなったので選択欄の代わりに「追加できるユーザーがいません。」が出ます。

ターミナルには次の行が増えます。

```text
127.0.0.1 - - [31/Oct/2026 06:30:50] "POST /projects/1/members/add/ HTTP/1.1" 302 -
127.0.0.1 - - [31/Oct/2026 06:30:50] "GET /projects/1/members/ HTTP/1.1" 200 -
```

POST の `302` は `add_member` が足した後にメンバー画面へ送り返したしるしです。続く GET でメンバー画面を開き直しています。日時と番号はあなたの画面と違います。

#### taro を外して、もう一度足す

1. taro の行の「外す」を押し、「このメンバーをプロジェクトから外してもよろしいですか？」の小窓で「キャンセル」を押す
2. もう一度「外す」を押し、今度は「OK」を押す
3. 選択欄に taro が戻ったのを見て、もう一度「追加」を押す

1 では何も起きません。2 では `taroをプロジェクトメンバーから削除しました。` が出ます。表は自分の 1 行に戻ります。3 の後はまた taro が入った状態になります。

#### 表紙の写真を選ぶ を taro に任せる

taro がメンバーになったので、taro を担当者にできます。ナビの「タスク」から「表紙の写真を選ぶ」を開き、「編集」を押します。担当者を taro にして「更新」を押します。Day 21 では断られた組み合わせが、今度は保存されます。Day 20 の `edit` も保存の前に担当者がメンバーかを確かめていて、taro がメンバーになったので通りました。

期限の日が過ぎていると、変わりに期限の欄の下に「期限は今日以降の日付に設定してください」と出て保存されません。Day 19 で入れた期限が今日より前の日付になったときは、期限の欄を今日以降の日付に直してから「更新」を押し直します。

メンバー画面に戻ると、担当タスクの数が自分は `3`、taro は `1` になっています。

#### taro から見る

右上の「ログアウト」を押し、taro でログインし直します。taro のパスワードは、Day 12 に `flask shell` で入れた `himitsu123` です。ナビの「プロジェクト」を開くと、一覧に`社内ポータルの改修（第2期）`が出ます。メンバーになったので、taro もこのプロジェクトを見られるようになりました。

プロジェクトを開いて「メンバー」を押します。

![taro でログインしたメンバー画面。表に 2 人が並ぶが、外すボタンとメンバー追加の欄が無い](./screenshots/day22/members-as-taro.png)

表は見えます。ただし「外す」のボタンも「メンバー追加」の欄もありません。taro は作成者ではないので `can_manage` が `False` になったからです。

プロジェクトの詳細画面に戻ります。「編集」と「削除」のボタンは出ません（Step 3 の `{% if %}`）。アドレスバーの URL の最後に `edit/` を足して開きます（例: `/projects/1/` なら `/projects/1/edit/`）。「403 アクセスできません」の画面が出ます。ボタンを隠しても、URL を打てばビューまでは届きます。止めているのは Day 18 の `edit` の `if` です。確かめたら Ctrl+C で止めます。

#### 確認ポイント

- `/projects/<番号>/members/` に「メンバー追加」の見出しが出る（作成者でログインしたとき）
- `/projects/<番号>/` に「タスク一覧（件数）」の見出しが出る
- taro を足すとメンバーの表に行が増え、外すと消える
- taro をメンバーにした後は、タスクの担当者を taro にして保存できる
- taro でログインすると、プロジェクト一覧に自分のプロジェクトが出て、メンバー画面に追加の欄が出ない

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `400 Bad Request` と `The CSRF token is missing.` の画面（追加か外すを押したとき） | フォームに合言葉の欄が無い | 追加のフォームには `{{ form.csrf_token }}`、外すのフォームには `<input type="hidden" name="csrf_token" …>` を足す |
| 「追加」を押しても、お知らせが何も出ずに同じ画面に戻る | 送った人が選択肢に無く、フォームの検査を通らなかった（別のタブで先に足した、など） | メンバー画面を開き直し、選択欄に出ている人を選び直す |
| 「プロジェクト作成者をメンバーから削除することはできません。」と出る | 作成者の行の外すを押した。ボタンの条件の `project.created_by != member.id` が抜けている | Step 2 の外すボタンのコードの `{% if %}` の行と見比べる |
| taro でログインしても一覧にプロジェクトが出ない | 3 で追加を押していないので、taro がメンバーでない | 自分のユーザーでログインし直し、メンバー画面で taro を足す |

### Step 6: git add と git commit でこの Day の終わりを残す（3分）

今日の変更を記録して GitHub にも送ります。

```text
git status
```

```text
On branch main
Your branch is up to date with 'origin/main'.

Changes not staged for commit:
  (use "git add <file>..." to update what will be committed)
  (use "git restore <file>..." to discard changes in working directory)
	modified:   app/routes/project.py
	modified:   app/templates/project/detail.html
	modified:   app/templates/task/new.html

Untracked files:
  (use "git add <file>..." to include in what will be committed)
	app/templates/project/members.html

no changes added to commit (use "git add" and/or "git commit -a")
```

Day 21 の終わりに `git push` をしていないと 2 行目は `Your branch is ahead of 'origin/main' by 1 commit.` になります。そのままで構いません。下の `git push` で Day 21 の記録も一緒に送ります。

```mermaid
flowchart LR
    A["変えた 3 つと<br>新しい 1 つのファイル"] -->|git add .| B["次の記録に入れるもの"]
    B -->|git commit| C["今日の記録"]
    C -->|git push| D["GitHub の記録"]
```

```text
git add .
git commit -m "プロジェクトのメンバー画面と、プロジェクト詳細の仕上げ"
```

```text
[main 3a40233] プロジェクトのメンバー画面と、プロジェクト詳細の仕上げ
 4 files changed, 171 insertions(+)
 create mode 100644 app/templates/project/members.html
```

`[main` の後ろの 7 文字はあなたの画面では違う文字になります。`create mode` の行は今日新しく作った `members.html` です。

```text
git push
```

#### 確認ポイント

- `git commit` の出力に `4 files changed` が出る
- `git push` の後に `git status` を打つと、2 行目が `Your branch is up to date with 'origin/main'.` になる

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `no changes added to commit` で始まる文 | `git add .` を打たずに `git commit` を打った | `git add .` を打ってから `git commit` を打ち直す |
| `fatal: The current branch main has no upstream branch.` | Day 18 の `git push` で `-u` を付けなかった | `git push -u origin main` を打つ |

## 今日手に入れたもの

プロジェクトの作成者は、メンバー画面から人を足し、外せるようになりました。足した人はプロジェクト一覧にそのプロジェクトが出るようになり、タスクの作成画面でもそのプロジェクトを選べます。作成者自身は外せないので、作ったプロジェクトが自分の一覧から消えることはありません。

プロジェクトの詳細画面にはメンバー・編集・削除のボタンと、そのプロジェクトのタスクの表が並びました。Day 17 から空けていた場所はこれで全部埋まりました。

## 今日学んだ用語

| 用語 | 意味 |
|------|------|
| `notin_` | 「値がリストに入っていない」という検索の条件。`in_` の逆 |
| `cascade="all, delete-orphan"`（復習） | Day 16 で `Project.tasks` に付けた設定。プロジェクトを消すとそのタスクも一緒に消える |
| `SelectField` の `choices` | 選択欄の `(値, 画面の文字)` の組のリスト。送られた値がこの中にあるかをフォームが確かめる |
| `project.members.append` / `remove` | 中間テーブルに組の行を足す・消す書き方。`commit` で書き込まれる |
| `selectattr` | リストから、属性が条件に合うものだけを残す Jinja のフィルター |
| `{% for %}` の `{% else %}` | リストが空のときだけ出す部分 |
| `{% with %}` | `{% endwith %}` までの間だけ使える名前を決める Jinja の書き方 |
| `{{ form.csrf_token }}` | フォームのクラスが持つ CSRF の合言葉を、見えない入力欄として書き出す |

## 理解チェック

今日書いたコードと画面に出た結果を思い出しながら答えてみてください。答えは各問のすぐ下にあります。

**Q1. 画面を出さない `add_member` でも `form.user_id.choices` を作るのはなぜですか。**

A. `SelectField` は送られた値が `choices` の中にあるかを確かめるからです。無いと `TypeError: Choices cannot be None.` で止まります。選択肢は「有効でまだメンバーでない人」だけで作ります。だからすでにメンバーの人の番号を送られても足しません。

**Q2. 外すボタンの確認の小窓に外す人の名前を入れないのはなぜですか。**

A. `onsubmit` の中身はブラウザが `&#39;` を `'` に戻してから JavaScript として動かすからです。名前に `'` を入れられると文字がそこで閉じます。続きは命令として動いてしまいます。だから利用者が決める値は入れず、決まった文だけを出しました。

**Q3. taro の画面には「編集」のボタンが出ません。それなら Step 3 の `{% if %}` があれば、Day 18 の `edit` の権限の `if` は消してもよいですか。**

A. 消せません。`{% if %}` が決めるのはボタンを描くかどうかだけです。URL を打てば `edit` に届きます。作成者と管理者のどちらでもない taro を止めているのは、`edit` の `abort(403)` です。

## 次回予告

明日の Day 23 ではコメントを 1 件ずつしまう `Comment` のモデルと、コメントを書き込むフォームを作ります。

今日のメンバー画面で、taro が`社内ポータルの改修（第2期）`に入りました。Day 24 でタスクの詳細画面にコメント欄が付けば、hanako と taro が同じタスクについてやり取りを書き残せるようになります。


---

## 次に読むもの

- 前の日: [Day 21](./day21_タスク一覧・絞り込み・一括完了.md)
- 次の日: [Day 23](./day23_Commentモデルとコメントのフォーム.md)
- 最初の日: [Day 1](./day01_ターミナルを開きPythonを入れて値と変数を試す.md)

<!-- textlint-disable ja-technical-writing/ja-no-mixed-period, ja-technical-writing/no-doubled-conjunction, ja-technical-writing/no-exclamation-question-mark -->

---

## 奥付

| | |
|---|---|
| タイトル | Day 22: プロジェクトのメンバー画面と、プロジェクト詳細の仕上げ |
| 著者 | 磯貝光佑 |
| 版 | 第1版（2026年10月31日） |

© 2026 磯貝光佑

本書は購入者個人の利用に限ります。本書に掲載されたコードの写経、および自分のプロジェクトへの転用・改変は自由です。本書（PDF・Markdown）および付属コードの再配布・転売・第三者との共有は、形態を問わず禁止します。

<!-- textlint-enable ja-technical-writing/ja-no-mixed-period, ja-technical-writing/no-doubled-conjunction, ja-technical-writing/no-exclamation-question-mark -->
