# Day 25: ユーザー管理（管理者）

Day 24 でアプリをインターネットに公開しました。登録の画面から誰でもユーザーを作れます。ところが今のアプリには「登録した人を一覧で見る」画面がありません。間違ったメールアドレスで登録した人がいても本人以外は直せません。

今日はユーザーの一覧・詳細・編集の 3 つの画面を作ります。一覧を開けるのは管理者だけです。詳細はログインしていれば誰でも開けます。編集できるのは本人と管理者です。ナビの一覧へのリンクも管理者にだけ出します。

## 今日のゴール

Day 25 を終えると管理者でログインした人はナビの「ユーザー」から全員の一覧を開けるようになります。一覧は名前やメールアドレスで絞り込めます。詳細を開けば 1 人ずつの名前とメールアドレスを直せます。管理者でない人が一覧の URL を開くとトップページへ戻されます。編集の画面は本人のものなら開けて、他人のものは 403（権限が無いことを示す番号）の画面で止まります。最後に今日の変更を本番へデプロイ（新しいコードで本番のアプリを作り直すこと）します。

![ナビに「ユーザー」が増え、hanako（管理者）と taro（一般ユーザー）が表に並んだユーザー一覧](./screenshots/day25/users-list.png)

- [ ] `app/routes/user.py` に一覧・詳細・編集の 3 つのビュー関数を書く
- [ ] ユーザー一覧のテンプレート `list.html` を書く
- [ ] ユーザー詳細のテンプレート `detail.html` を書く
- [ ] ユーザー編集のテンプレート `edit_user.html` を書く
- [ ] ナビに管理者だけの「ユーザー」のリンクを足す
- [ ] 自分のユーザーを管理者にして画面を確かめ、taro からの見え方と比べる
- [ ] 今日の変更を commit・push し、本番に届いたことを確かめる

## なぜこれをやるのか

公開したアプリには作った人の知らない人も登録します。誰が登録しているか、メールアドレスが正しいかを見られる人が要ります。その役が管理者です。

Day 8 からユーザーの表には `is_admin` の列があります。Day 18 からはプロジェクトの編集や削除を「作成者か管理者なら許す」と書いてきました。管理者だけが開ける画面を作るのは今日が初めてです。

### 新しく学ぶ概念

| 概念 | 読み方 | 役割 | 例え |
|------|--------|------|------|
| 管理者の画面（`is_admin` での出し分け） | かんりしゃのがめん | ビューの入口で `current_user.is_admin` を確かめる。管理者でなければ追い返す。テンプレートでは同じ値でリンクを出すかどうかを決める | 学校の職員室。生徒は入口で止められ、廊下の案内板にも生徒向けには職員室の行き方を書かない |
| ページ分け（`db.paginate`） | ぺーじわけ | 問い合わせの結果を決まった件数ずつに分けて、今のページの分だけを取り出す | 分厚い名簿を 10 人ずつのページに綴じる。1 回に開くのは 1 ページだけ |
| `abort` | あぼーと | 渡した番号（403 など）のエラーをその場で起こす。関数はその行で止まり、Day 7 のエラーページが後を受け持つ | 学校の非常ベル。鳴らした所で授業が止まり、決まった避難の手順に移る |

職員室の例えの 2 つの部分は今日のコードの 2 か所に当たります。入口で止めるのが Step 1 のビュー、案内板に書かないのが Step 5 のナビです。

```mermaid
flowchart LR
    A["GET /users"] --> B{"current_user.is_admin"}
    B -->|True| C["ユーザー一覧の画面"]
    B -->|False| D["「管理者権限が必要です。」<br>トップページへ"]
```

## 実装ステップ一覧

| ステップ | 作業内容 | 所要時間 |
|---------|---------|---------|
| Step 1 | ユーザー管理のビューを書く | 33分 |
| Step 2 | ユーザー一覧を書く | 34分 |
| Step 3 | ユーザー詳細を書く | 12分 |
| Step 4 | ユーザー編集を書く | 16分 |
| Step 5 | 管理者のナビを足す | 9分 |
| Step 6 | flask run で画面を開いて確かめる | 10分 |
| Step 7 | commit・push して Render の自動デプロイを待つ | 5分 |

**合計時間**: 約 119 分です。

表の分は手を動かす時間です。説明を読む時間とエラーを直す時間に 20 分ほどを足して、全部で約 139 分を見込んでください。Step 1 で 94 行、Step 2 で 67 行を書きます。Step 2 の後で一度休むと続けやすくなります。

### Step 1: ユーザー管理のビューを書く（33分）

`app/routes/user.py` に 3 つのビュー関数を足します。

| 関数 | URL | 受け付ける | すること |
|------|-----|-----------|---------|
| `list_users` | `/users` | GET | 管理者にだけ条件に合うユーザーの一覧を出す |
| `view_user` | `/user/<番号>` | GET | 1 人の名前とメールアドレスを出す |
| `edit_user` | `/user/<番号>/edit` | GET・POST | 名前とメールアドレスを直す |

足す場所は `edit_profile` と `change_password` の間です。

```text
app/routes/user.py
├── register
├── login
├── logout
├── profile
├── edit_profile
├── list_users       ← 今日足す
├── view_user        ← 今日足す
├── edit_user        ← 今日足す
└── change_password
```

ファイルの先頭の import はそのままで足ります。`abort`・`request`・`db`・`User` は Day 13 までに読み込んであります。

#### list_users の骨組みを書く

```python
# filepath: app/routes/user.py
# ◆ edit_profile の後に追加
@user_bp.route("/users")
@login_required
def list_users():
    if not current_user.is_admin:
        flash("管理者権限が必要です。", "error")
        return redirect(url_for("main.index"))

    filters = {
        "keyword": request.args.get("keyword", "").strip(),
        "role": request.args.get("role", ""),
        "status": request.args.get("status", ""),
    }
    query = db.select(User).order_by(User.name)

    users = db.paginate(
        query,
        page=request.args.get("page", 1, type=int),
        per_page=10,
        error_out=False,
    )
    return render_template("user/list.html", users=users, filters=filters)
```

`edit_profile` の関数の下に 2 行空けて書きます。

関数に入って最初にするのが管理者かどうかの判定です。`@login_required` はログインしているかしか見ません。ログインした人の中から管理者だけを通すのはこの `if` の役目です。管理者でなければお知らせを出してトップページへ送り返します。

`filters` は Day 21 のタスク一覧と同じ形の辞書です。URL の `?` より後ろ（クエリ文字列）から絞り込みの条件を集めています。3 つの条件は次のコードで問い合わせに足します。

`db.paginate` は今日初めて使う書き方です。ページ分け（全部を 1 画面に並べないで決まった件数ずつ分けて出すこと）をします。

| 引数 | 意味 |
|------|------|
| `query` | 並べたいものの問い合わせ。ここでは名前の順のユーザー全員 |
| `page=…` | 何ページ目か。URL の `?page=2` を数の `2` で受け取る。無ければ `1` |
| `per_page=10` | 1 ページに 10 人まで |
| `error_out=False` | ページの番号が大きすぎても 404 にせず空のページを返す |

`type=int` を付けたのは URL から届く値がいつも文字だからです。文字の `"2"` のまま渡すと `TypeError` になります。ページの計算で数と比べるところで止まるためです。

ユーザーは登録のたびに増えます。100 人を 1 枚の表に並べると画面を開くたびに 100 人分を読み出して書き出します。10 人ずつに分けておけば 1 回に読むのは 10 人分で済みます。

#### 絞り込みの条件を足す

```python
# filepath: app/routes/user.py
# ◆ list_users を置き換え
# ...
    query = db.select(User).order_by(User.name)
    if filters["keyword"]:
        pattern = f"%{filters['keyword']}%"
        query = query.filter(
            db.or_(User.name.ilike(pattern), User.email.ilike(pattern))
        )
    if filters["role"] in ("admin", "user"):
        query = query.filter(User.is_admin == (filters["role"] == "admin"))
    if filters["status"] in ("active", "inactive"):
        query = query.filter(User.is_active == (filters["status"] == "active"))

    users = db.paginate(
# ...
```

先頭と最後の `# ...` は「ここは今の行のまま」の印です。この 2 行は打ちません。`query = db.select(…)` の行と `users = db.paginate(` の行の間に `if` から始まる 9 行と空行を差し込みます。

言葉の条件は Day 21 のタスクの検索と同じ組み立てです。`ilike` は部分一致を見ます。`db.or_` は「名前かメールアドレスのどちらかに言葉が入っている人」を残します。

役割と状態の条件は少し読みにくい形をしています。

| 送られた `role` | `filters["role"] == "admin"` | 足される条件 |
|------|------|------|
| `admin` | `True` | `User.is_admin == True`（管理者だけ） |
| `user` | `False` | `User.is_admin == False`（一般ユーザーだけ） |
| 空・それ以外 | 比べない | 足さない（全員） |

`in ("admin", "user")` があるので決めた 2 つの値のときだけ条件を足します。URL に `?role=abc` と打たれても条件を足さずに全員を出します。`status` も `active` と `inactive` の 2 つで同じ作りです。

状態の条件が見るのは `is_active` の列です。`is_active` が `False` の人はログインの画面で止められます。ユーザーを消さずにログインだけを止めておくための列です。このアプリには `is_active` を `False` にする画面がありません。Step 2 の確認で `flask shell` から書き換えて試します。

#### view_user を書く

```python
# filepath: app/routes/user.py
# ◆ list_users の後に追加
@user_bp.route("/user/<int:user_id>")
@login_required
def view_user(user_id):
    user = db.get_or_404(User, user_id)
    return render_template("user/detail.html", user=user)
```

`list_users` の関数の下に 2 行空けて書きます。

詳細には管理者の判定がありません。ログインしていれば誰でもほかの人の名前とメールアドレスを見られます。番号は 1、2、3 と順に振られます。URL の番号を変えていけば登録した全員を見られます。

この範囲は Day 22 のメンバーの追加と同じです。プロジェクトを作った人の選択欄にはメンバーにまだ入っていない人が全員並びます。どの人も名前とメールアドレスが出ます。プロジェクトは誰でも作れます。だから登録した人どうしのメールアドレスはもともと見える作りです。仲間うちのタスク管理ならこれで足ります。知らない人どうしが登録するサービスにするときは詳細も管理者と本人だけに絞ります。

番号の人がいなければ `db.get_or_404`（Day 9）が 404 の画面を出します。

#### edit_user の骨組みを書く

```python
# filepath: app/routes/user.py
# ◆ view_user の後に追加
@user_bp.route("/user/<int:user_id>/edit", methods=["GET", "POST"])
@user_bp.route("/users/<int:user_id>/edit", methods=["GET", "POST"])  # テスト互換性
@login_required
def edit_user(user_id):
    user = db.get_or_404(User, user_id)

    # 自分のプロフィールまたは管理者のみ編集可能
    if user.id != current_user.id and not current_user.is_admin:
        flash("他のユーザーのプロフィールは編集できません。", "error")
        abort(403)

    return render_template("user/edit_user.html", user=user)
```

`view_user` の関数の下に 2 行空けて書きます。

`@user_bp.route` が 2 行あります。`/user/2/edit` と `/users/2/edit` のどちらを開いても、同じ `edit_user` が動きます。

あなたのアプリの画面のリンクは、どれも 1 行目の `/user/…` の形を使います。2 行目の `/users/…` を開くリンクは、画面のどこにもありません。それでもこの行を打つのは、作者がアプリを自動で動かして確かめるプログラム（テスト）が、`/users/2/edit` の形で開くからです。コメントの「テスト互換性」は「テストのプログラムが使う URL でも開けるようにしておく」という意味です。この行の有る無しで、画面の動きは変わりません。写すコードと 1 字ずつ見比べやすいように、この行もそのまま打ちます。

編集してよいのは本人と管理者です。どちらでもなければ `abort(403)` で 403 の画面を出します。

`abort` は渡した番号のエラーをその場で起こす Flask の関数です。名前は Day 7 で紹介しました。使うのは今日が初めてです。Python ではエラーが起きた行で関数が止まります。下の行には進みません。だから `abort(403)` の後に `return` は要りません。起きた 403 は Day 7 で登録した `render_error` に届きます。そこで `403 アクセスできません` の画面になります。

ここは本人なら開ける画面です。だから一覧のように「トップページへ戻す」にはしません。開けない理由は「管理者でない」ことではなく「他人のページを開いた」ことです。そこで権限が無いことを示す 403 を返します。

#### 送られた値で更新する

```python
# filepath: app/routes/user.py
# ◆ edit_user を置き換え
# ...
        abort(403)

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()

        if not name or not email:
            flash("名前とメールアドレスを入力してください。", "error")
            return render_template("user/edit_user.html", user=user)

        # ユーザー情報を更新
        user.name = name
        user.email = email
        db.session.commit()

        flash("ユーザー情報を更新しました。", "success")
        return redirect(url_for("user.view_user", user_id=user.id))

    return render_template("user/edit_user.html", user=user)
```

`abort(403)` の行と最後の `return render_template(…)` の行の間に、空行と `if request.method == "POST":` から `return redirect(…)` までを差し込みます。

形は Day 13 のプロフィール編集の `edit_profile` に似ています。違いは書き換える相手です。`edit_profile` はログイン中の `current_user` を直しました。`edit_user` は URL の番号で読んだ `user` を直します。管理者がほかの人を直せるのはこの違いのおかげです。

メールアドレスは `.lower()` で小文字にそろえます。ログインのときも打たれたメールアドレスを小文字にして探します（Day 12）。大文字のまま保存するとその人はログインできなくなります。

#### 長すぎる名前とメールアドレスを止める

```python
# filepath: app/routes/user.py
# ◆ edit_user を置き換え
# ...
            return render_template("user/edit_user.html", user=user)

        # 名前は登録画面と同じ50文字まで。メールは列の長さの120文字まで。列より長い値は
        # PostgreSQL が保存のときに断って 500 になるので、保存の前に断る
        if len(name) > 50 or len(email) > 120:
            flash(
                "名前は50文字以内、メールアドレスは120文字以内で入力してください。",
                "error",
            )
            return render_template("user/edit_user.html", user=user)

        # ユーザー情報を更新
# ...
```

空のときの `return render_template(…)` の行と、`# ユーザー情報を更新` の行の間に、空行と 2 行のコメントから 2 つ目の `return` までを差し込みます。`len(name)` は名前の文字数です。

この画面の値は、`request.form.get(…)` で直接読んでいます。登録画面のようなフォームのクラス（Day 11）を通らないので、文字数の決まりはこの関数の中に書きます。上限は次の 2 つから決めました。

| 欄 | 上限 | 決めた元 |
|----|------|---------|
| 名前 | 50 文字 | 登録画面のフォームが名前を 50 文字までにしている。編集で、登録できない長さの名前にできないようにそろえる |
| メールアドレス | 120 文字 | ユーザーの表の `email` の列が `db.String(120)`（120 文字まで）になっている |

手元で試すと、この `if` が無くても 121 文字のメールアドレスは保存できてしまいます。手元の SQLite は `String(120)` の長さを確かめずに、そのまま入れるからです。ところが本番の PostgreSQL（Day 12・Day 24）は列の長さを守ります。`commit` のときに `value too long for type character varying(120)` のエラーを出し、画面は 500 になります。

| データベース | 121 文字のメールアドレスを `commit` すると |
|-------------|------------------------------------------|
| 手元の SQLite | そのまま保存される |
| 本番の PostgreSQL | エラーで止まり、500 の画面になる |

手元では保存できても本番では 500 になる値です。そこで、データベースへ渡す前に断ります。断ったときは赤い枠で理由を出し、編集画面をもう一度返します。

#### ほかの人と同じ名前を止める

```python
# filepath: app/routes/user.py
# ◆ edit_user を置き換え
# ...
                "error",
            )
            return render_template("user/edit_user.html", user=user)

        # ユーザー名の重複チェック（編集される人以外）
        existing_user = db.session.execute(
            db.select(User).filter(User.name == name, User.id != user.id)
        ).scalar_one_or_none()
        if existing_user:
            flash("このユーザー名は既に使用されています。", "error")
            return render_template("user/edit_user.html", user=user)

        # ユーザー情報を更新
# ...
```

長さの `if` の最後の `return render_template(…)` の行と、`# ユーザー情報を更新` の行の間に差し込みます。`"error",` と `)` の 2 行は、今ある行で足す場所の目印です。

ユーザーの表の `name` の列は `unique=True`（Day 8）で、同じ名前を 2 人に付けられません。確かめずに `commit` すると、データベースが `UNIQUE constraint failed: user.name` のエラーで断り、画面は 500 になります。こちらは SQLite でも PostgreSQL でも同じです。そこで `commit` の前に同じ名前の人を探し、いれば赤い枠で知らせて止めます。

`scalar_one_or_none()` は、見つかればその 1 人を、いなければ `None` を返します。`if existing_user:` は「誰か見つかった」ときだけ進みます。

#### メールアドレスの重なりを止める

```python
# filepath: app/routes/user.py
# ◆ edit_user を置き換え
# ...
            flash("このユーザー名は既に使用されています。", "error")
            return render_template("user/edit_user.html", user=user)

        # メールアドレスの重複チェック（編集される人以外）
        existing_user = db.session.execute(
            db.select(User).filter(User.email == email, User.id != user.id)
        ).scalar_one_or_none()
        if existing_user:
            flash("このメールアドレスは既に使用されています。", "error")
            return render_template("user/edit_user.html", user=user)

        # ユーザー情報を更新
# ...
```

名前の重なりの `return render_template(…)` の行と、`# ユーザー情報を更新` の行の間に、空行と `# メールアドレスの重複チェック…` から 2 つ目の `return` までを差し込みます。名前の確かめと同じ形で、探す列が `email` に変わります。

`edit_user` に入った値は、上から次の順に確かめます。どれかで止まれば、残りは通りません。

```mermaid
flowchart TD
    A["POST で名前とメールアドレスが届く"] --> B{"空ではない？"}
    B -- 空 --> X["赤い枠で知らせて<br>編集画面を返す"]
    B -- 入っている --> C{"50 文字・120 文字以内？"}
    C -- 超えた --> X
    C -- 以内 --> D{"同じ名前の人がいない？"}
    D -- いる --> X
    D -- いない --> E{"同じメールアドレスの人がいない？"}
    E -- いる --> X
    E -- いない --> F["commit して詳細画面へ"]
```

ログインはメールアドレスで人を探します。同じメールアドレスの人が 2 人いるとどちらでログインするかが決まりません。そこでほかの人がもう使っているメールアドレスには直せないようにします。

条件の `User.id != user.id` は「直している本人を除く」です。名前だけを直してメールアドレスは今のまま送ることがあります。本人を除かないと自分のメールアドレスと重なったと判定して止まってしまいます。

#### 確認方法

`redmine-clone` の中で次を打ちます。

```text
poetry run flask routes
```

```text
Endpoint                   Methods    Rule
-------------------------  ---------  --------------------------------------------------------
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

`user.` で始まる行だけを抜き出しました。実際には `main.index` や `project.` の行も上下に並びます。

続けて管理者でない今のまま一覧を開いてみます。

```text
poetry run flask run --debug
```

自分のユーザー（画像では hanako）でログインします。アドレスバーに `http://127.0.0.1:5000/users` と打って開きます。

![トップページの上に赤い枠で「管理者権限が必要です。」が出た画面](./screenshots/day25/users-denied.png)

トップページへ戻されて赤い枠で「管理者権限が必要です。」が出れば正しく動いています。一覧のテンプレートはまだありません。それでも画面が出たのはテンプレートを使う前の `if` で追い返したからです。確かめたら Ctrl+C で止めます。

#### 確認ポイント

- `user.list_users`・`user.view_user`・`user.edit_user` の行が増える。`user.edit_user` は 2 行ある
- 管理者でないユーザーで `/users` を開くとトップページに「管理者権限が必要です」のお知らせが出る

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `AssertionError: View function mapping is overwriting an existing endpoint function: user.list_users` | `list_users` を 2 回書いた | ファイルの中で `def list_users` を探し、1 つだけ残す |
| `jinja2.exceptions.TemplateNotFound: user/list.html` | 自分のユーザーがもう管理者になっている | Step 2 でテンプレートを作れば出なくなる。そのまま Step 2 へ進む |
| `NameError: name 'or_' is not defined. Did you mean: 'ord'?`（Step 2 で絞り込んだときに出る） | `db.or_` の `db.` が抜けている | `db.or_(User.name.ilike(pattern), …)` に直す |
| `SyntaxError: '(' was never closed` | 長さの `if` の `flash(` を閉じる `)` の行が無い | `"error",` の下に、字下げ 12 個で `)` の行を足す |
| `TypeError: '<' not supported between instances of 'str' and 'int'`（Step 2 でページの番号を押したときに出る） | `request.args.get("page", 1, type=int)` の `type=int` が無い | 「list_users の骨組みを書く」のコードと見比べて足す |

### Step 2: ユーザー一覧を書く（34分）

ユーザー一覧のテンプレートを作ります。67 行あるので 5 回に分けて書きます。

```text
app/templates/user/
├── edit_profile.html
├── list.html          ← 今作る
├── login.html
├── password_change.html
├── profile.html
└── register.html
```

画面は上から 3 つの部分に分かれます。

```mermaid
flowchart TD
    A["絞り込みのフォーム<br>言葉・役割・状態"] --> B["ユーザーの表<br>名前・メール・役割・状態・担当タスク・リンク"]
    B --> C{"users.pages > 1"}
    C -->|True| D["ページの番号のリンク"]
    C -->|False| E["何も出さない"]
```

#### 外側と表の見出しを書く

`app/templates/user` を右クリックして `New File...` で `list.html` を作ります。

```html
{# filepath: app/templates/user/list.html #}
{% extends "base.html" %}
{% block title %}ユーザー一覧{% endblock %}
{% block content %}
<div class="page">
  <h1 class="page-title mb-4">ユーザー一覧</h1>

  <table class="table table-card">
    <thead>
      <tr><th>名前</th><th>メール</th><th>役割</th><th>状態</th><th>担当タスク</th><th></th></tr>
    </thead>
    <tbody>
    </tbody>
  </table>
</div>
{% endblock %}
```

表の見出しは 6 列です。最後の `<th></th>` は詳細と編集のリンクを置く列なので見出しの文字がありません。`<tbody>` の中身は次のコードで書きます。

#### ユーザーを 1 人 1 行で並べる

```html
{# filepath: app/templates/user/list.html #}
{# ◆ block content を置き換え #}
{# ... #}
    <tbody>
      {% for user in users %}
      <tr>
        <td><span class="user-avatar avatar-sm">{{ user.name[0] }}</span>{{ user.name }}</td>
        <td>{{ user.email }}</td>
        <td><span class="status-badge status-{{ 'warning' if user.is_admin else 'info' }}">{{ "管理者" if user.is_admin else "一般ユーザー" }}</span></td>
        <td><span class="status-badge status-{{ 'success' if user.is_active else 'secondary' }}">{{ "アクティブ" if user.is_active else "非アクティブ" }}</span></td>
        <td>{{ user.assigned_tasks|length }} 件</td>
        <td class="text-end text-nowrap">
          <a href="{{ url_for('user.view_user', user_id=user.id) }}">詳細</a>
          <a href="{{ url_for('user.edit_user', user_id=user.id) }}">編集</a>
        </td>
      </tr>
      {% else %}
      <tr><td colspan="6" class="text-muted">条件に合うユーザーはいません。</td></tr>
      {% endfor %}
    </tbody>
{# ... #}
```

`{# ... #}` は Jinja の書き方の「今の行のまま」の印です。この 2 行は打ちません。`<tbody>` と `</tbody>` の行の間に 16 行を差し込みます。

`users` は Step 1 の `db.paginate` が返したページ分けの入れ物です。`{% for user in users %}` は今のページの 10 人までを順に取り出します。

役割と状態の列は Day 13 のプロフィールと同じ `A if 条件 else B` の書き方です。担当タスクの列の `|length` はその人が担当のタスクのリストの件数です。`{% for %}` の `{% else %}` は Day 22 と同じ書き方です。絞り込みで 1 人も残らなかったときだけ「条件に合うユーザーはいません。」を出します。

#### 絞り込みのフォームを書く

```html
{# filepath: app/templates/user/list.html #}
{# ◆ block content を置き換え #}
{# ... #}
  <h1 class="page-title mb-4">ユーザー一覧</h1>

  <form class="row g-3 mb-4 filter-bar" method="GET" action="{{ url_for('user.list_users') }}">
    <div class="col-md-4">
      <input type="text" name="keyword" class="form-control" placeholder="名前またはメールで検索"
        value="{{ filters.keyword }}">
    </div>
    <div class="col-md-2 d-grid">
      <button type="submit" class="btn btn-outline-secondary">絞り込む</button>
    </div>
  </form>

  <table class="table table-card">
{# ... #}
```

`<h1>` の行の下の空行と `<table class="table">` の行の間に `<form` から `</form>` までと空行を差し込みます。

フォームは Day 21 のタスクの絞り込みと同じ `method="GET"` です。入力欄の `name="keyword"` が Step 1 の `request.args.get("keyword", "")` の名前と対になります。

`value="{{ filters.keyword }}"` があるので絞り込んだ後の画面にも打った言葉が残ります。これが無いと絞り込むたびに入力欄が空に戻ります。何で絞ったのかが画面から分からなくなります。

`row`・`col-md-4`・`d-grid` は Bootstrap（Day 3 で読んだ見た目を整える class の集まり）の並べ方のクラスです。横幅を 12 に分けて入力欄に 4、ボタンに 2 を使います。残りの 6 は次のコードの 2 つの選択欄に 3 ずつ使います。

#### 役割と状態の選択欄を書く

```html
{# filepath: app/templates/user/list.html #}
{# ◆ block content を置き換え #}
{# ... #}
        value="{{ filters.keyword }}">
    </div>
    <div class="col-md-3">
      <select name="role" class="form-select">
        <option value="">全ての役割</option>
        <option value="admin" {% if filters.role == 'admin' %}selected{% endif %}>管理者</option>
        <option value="user" {% if filters.role == 'user' %}selected{% endif %}>一般ユーザー</option>
      </select>
    </div>
    <div class="col-md-3">
      <select name="status" class="form-select">
        <option value="">全てのステータス</option>
        <option value="active" {% if filters.status == 'active' %}selected{% endif %}>アクティブ</option>
        <option value="inactive" {% if filters.status == 'inactive' %}selected{% endif %}>非アクティブ</option>
      </select>
    </div>
    <div class="col-md-2 d-grid">
{# ... #}
```

言葉の入力欄の `</div>` の行と `<div class="col-md-2 d-grid">` の行の間に 2 つの `<div class="col-md-3">` のまとまりを差し込みます。

`<option>` の `value` が URL で送られる値です。`admin`・`user`・`active`・`inactive` の綴りは Step 1 の `in ("admin", "user")` と `in ("active", "inactive")` の値と同じにします。1 字でも違うと Step 1 の `if` が条件を足しません。何を選んでも全員が出ます。

`{% if filters.role == 'admin' %}selected{% endif %}` は選んでいた項目に `selected`（初めから選ばれた状態にする印）を付けます。言葉の入力欄の `value` と同じく絞り込んだ条件を画面に残すためです。

#### ページの番号のリンクを書く

```html
{# filepath: app/templates/user/list.html #}
{# ◆ block content を置き換え #}
{# ... #}
  </table>
  {% if users.pages > 1 %}
  <nav class="mt-4" aria-label="ページ送り">
    <ul class="pagination">
      {% for page_num in users.iter_pages() %}
      {% if page_num %}
      <li class="page-item {% if page_num == users.page %}active{% endif %}">
        <a class="page-link" href="{{ url_for('user.list_users', page=page_num, **filters) }}">{{ page_num }}</a>
      </li>
      {% endif %}
      {% endfor %}
    </ul>
  </nav>
  {% endif %}
</div>
{# ... #}
```

`</table>` と `</div>` の行の間に `{% if users.pages > 1 %}` から最後の `{% endif %}` までを差し込みます。

ページ分けの入れ物は次の値を持っています。

| 書き方 | 中身 |
|------|------|
| `users.pages` | 全部で何ページあるか。11 人なら 2 |
| `users.page` | 今開いているページの番号 |
| `users.iter_pages()` | リンクに並べるページの番号を 1 つずつ出す。ページが多いと間を飛ばす所に `None` が入る |

1 ページに収まるときは `{% if users.pages > 1 %}` が番号のリンクを出しません。`{% if page_num %}` は間を飛ばす所の `None` を出さないための `if` です。今のページの番号には `active` のクラスが付きます。Bootstrap がそこに色を付けます。

`**filters` は辞書の中身を `keyword=…, role=…, status=…` の引数に広げて渡す書き方です。ページのリンクの URL が `/users?page=2&keyword=taro&role=&status=` の形になります。2 ページ目へ進んでも絞り込んだ条件が消えません。

#### 確認方法

自分のユーザーを管理者にしてから画面を開きます。管理者にする画面はこのアプリにありません。そこで Day 9 で使った `flask shell` から `is_admin` の列を書き換えます。`redmine-clone` の中で次を打ちます。続けて `>>>` の後ろを 1 行ずつ打ちます。`hanako@example.com` は自分がログインに使っているメールアドレスに置き換えます。

```text
poetry run flask shell
```

```text
>>> hanako = db.session.execute(db.select(User).filter_by(email="hanako@example.com")).scalar_one_or_none()
>>> hanako.is_admin
False
>>> hanako.is_admin = True
>>> db.session.commit()
>>> db.session.get(User, hanako.id).is_admin
True
>>> exit()
```

`scalar_one_or_none()` は Day 9 で使った「1 人だけ取り出す。いなければ `None`」です。属性に `True` を入れて `commit` するとデータベースの `is_admin` の列が書き換わります。最後の行で表から読み直して `True` になったことを確かめています。

```text
poetry run flask run --debug
```

ログインし直す必要はありません。そのままアドレスバーに `http://127.0.0.1:5000/users` と打って開きます。ログインしている人の情報は画面を開くたびにデータベースから読み直されるからです。

表に自分と taro が並びます。自分の行の役割が「管理者」になっていれば正しく動いています（今日のゴールの画像）。担当タスクの件数は Day 24 までに作ったタスクによって画像と違います。

並ぶ順は、Step 1 の `order_by(User.name)` で決まる名前の順です。この教材の手順どおりなら、1 行目が `taro`、2 行目が `はなこ` です。英字の名前は、ひらがなの名前より前に並びます。画像は作者の手元で撮ったもので、自分のユーザーの名前が英字の `hanako` なので、`hanako` が 1 行目に来ています。

続けて、言葉の入力欄に `taro` と打って「絞り込む」を押します。

![言葉の欄に taro が残り、表が taro の 1 行だけになったユーザー一覧](./screenshots/day25/users-filter.png)

表が taro の 1 行だけになります。入力欄には `taro` が残ります。アドレスバーの URL は `http://127.0.0.1:5000/users?keyword=taro&role=&status=` です。役割の選択欄で「管理者」を選んで絞り込むと表が自分の 1 行になります。確かめたら Ctrl+C で止めます。

ユーザーが 2 人なのでページの番号のリンクは出ません。11 人以上になると表の下に `1` と `2` のリンクが出ます。

状態の「非アクティブ」で絞り込んでも今は誰も出ません。`is_active` が `False` の人がいないからです。`flask shell` で taro を非アクティブにして確かめます。

```text
poetry run flask shell
```

```text
>>> taro = db.session.execute(db.select(User).filter_by(email="taro@example.com")).scalar_one_or_none()
>>> taro.is_active = False
>>> db.session.commit()
>>> exit()
```

`poetry run flask run --debug` で起動し直して `/users` を開きます。状態の選択欄で「非アクティブ」を選んで「絞り込む」を押すと taro の 1 行が出ます。状態の列は「非アクティブ」です。このままでは taro がログインできません。Ctrl+C で止めて taro を元に戻します。

```text
poetry run flask shell
```

```text
>>> taro = db.session.execute(db.select(User).filter_by(email="taro@example.com")).scalar_one_or_none()
>>> taro.is_active = True
>>> db.session.commit()
>>> db.session.get(User, taro.id).is_active
True
>>> exit()
```

#### 確認ポイント

- `flask shell` の最後の `is_admin` が `True` になる
- `/users` に「ユーザー一覧」の見出しと自分と taro の 2 行が出る
- `taro` で絞り込むと taro の 1 行だけになる。入力欄に `taro` が残る
- 状態の「非アクティブ」で絞り込むと非アクティブにした taro だけが出る。最後に taro の `is_active` が `True` に戻る

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `AttributeError: 'NoneType' object has no attribute 'is_admin'` で始まる文（`flask shell` で出る） | メールアドレスの綴りが違って `hanako` が `None` になった | 1 行目のメールアドレスを、ログインに使うものと見比べて打ち直す |
| `jinja2.exceptions.UndefinedError: 'filters' is undefined` | Step 1 の `render_template` に `filters=filters` が無い | 「list_users の骨組みを書く」のコードの最後の行と見比べる |
| `jinja2.exceptions.TemplateSyntaxError: Encountered unknown tag 'endblock'.` の後に `looking for 'endfor'` と続く文 | `{% endfor %}` が無い | 2 つ目のコードの `{% endfor %}` の行を足す |
| 役割で「管理者」を選んでも全員が出る | `<option>` の `value` の綴りが Step 1 と違う | `value="admin"`・`value="user"` に直す |
| 「詳細」を押すと `jinja2.exceptions.TemplateNotFound: user/detail.html` | 詳細のテンプレートはまだ無い | Step 3 で作る。そのまま進む |
| taro でログインすると「アカウントが無効化されています。」と出る | taro の `is_active` が `False` のまま | 上の最後の `flask shell` の 5 行で `True` に戻す |

### Step 3: ユーザー詳細を書く（12分）

一覧の「詳細」から開く画面を作ります。`app/templates/user` に `detail.html` を作ります。

```text
app/templates/user/
├── detail.html        ← 今作る
├── edit_profile.html
├── list.html
├── login.html
├── password_change.html
├── profile.html
└── register.html
```

```html
{# filepath: app/templates/user/detail.html #}
{% extends "base.html" %} {% block title %}{{ user.name }}{% endblock %}
{% block content %}
<div class="page">
  <h1 class="page-title mb-3"><span class="user-avatar me-2">{{ user.name[0] }}</span>{{ user.name }}{% if user.is_admin %} (Admin){% endif %}</h1>
  <p class="panel">メールアドレス: {{ user.email }}</p>
  {% if current_user.is_admin or current_user.id == user.id %}
  <a href="{{ url_for('user.edit_user', user_id=user.id) }}" class="btn btn-secondary">編集</a>
  {% endif %}
</div>
{% endblock %}
```

見出しの名前の後ろには管理者のときだけ ` (Admin)` を付けます。

「編集」のボタンを出す条件は Step 1 の `edit_user` が通す条件と同じにしています。

| 見ている人 | 開いた詳細 | ボタン | 押したとき |
|------|------|------|------|
| 管理者 | 誰でも | 出る | 編集画面が開く |
| taro | taro 自身 | 出る | 編集画面が開く |
| taro | hanako | 出ない | （押せない） |

条件をそろえておくと押せるボタンは必ず開けます。押した後で 403 の画面に出会うのは URL を直接打ったときだけになります。

#### 確認方法

```text
poetry run flask run --debug
```

`http://127.0.0.1:5000/users` を開きます。taro の行の「詳細」を押します。

![見出しが taro で、その下の白いカードにメールアドレス、さらに下に灰色の枠の編集のボタンが出たユーザー詳細](./screenshots/day25/user-detail.png)

見出しに `taro`、その下に `メールアドレス: taro@example.com` と「編集」のボタンが出れば正しく動いています。一覧に戻って自分の行の「詳細」を押すと、見出しが `はなこ (Admin)` になります。自分のユーザーの名前の後ろに ` (Admin)` が付いた形です。作者の手元の名前は `hanako` なので、`hanako (Admin)` と出ました。確かめたら Ctrl+C で止めます。

#### 確認ポイント

- `/user/<taro の番号>` の見出しが `taro` で「編集」のボタンがある
- 自分の詳細の見出しの後ろに ` (Admin)` が付く

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `jinja2.exceptions.TemplateNotFound: user/detail.html` | ファイル名が違う（`details.html` など）か別のフォルダに作った | `app/templates/user/detail.html` の場所と綴りを見直す |
| 「編集」を押すと `jinja2.exceptions.TemplateNotFound: user/edit_user.html` | 編集のテンプレートはまだ無い | Step 4 で作る。そのまま進む |

### Step 4: ユーザー編集を書く（16分）

詳細の「編集」から開く画面を作ります。`app/templates/user` に `edit_user.html` を作ります。

```text
app/templates/user/
├── detail.html
├── edit_profile.html
├── edit_user.html     ← 今作る
├── list.html
├── login.html
├── password_change.html
├── profile.html
└── register.html
```

```html
{# filepath: app/templates/user/edit_user.html #}
{% extends "base.html" %} {% block title %}ユーザー編集{% endblock %}
{% block content %}
<div class="page">
  <h1 class="page-title mb-4">ユーザー編集</h1>
  <form method="POST" class="form-card">
    <input type="hidden" name="csrf_token" value="{{ csrf_token() }}" />
    <div class="mb-3">
      <label for="name" class="form-label">名前</label>
      <input type="text" class="form-control" id="name" name="name" value="{{ user.name }}" required />
    </div>
    <div class="mb-3">
      <label for="email" class="form-label">メールアドレス</label>
      <input type="email" class="form-control" id="email" name="email" value="{{ user.email }}" required />
    </div>
    <button type="submit" class="btn btn-primary">更新</button>
    <a href="{{ url_for('user.view_user', user_id=user.id) }}" class="btn btn-secondary">キャンセル</a>
  </form>
</div>
{% endblock %}
```

`edit_user` はフォームのクラスを使いません。`request.form.get("name")` で値を読みます。入力欄の `name="name"` と `name="email"` がその名前と対になります。

`<form method="POST">` には `action` がありません。`action` を書かないとブラウザは今開いている URL へ送ります。編集画面は `/users/2/edit` で開くので送り先も同じ `edit_user` になります。

`csrf_token` の見えない欄は Day 18 の削除のボタンと同じ合言葉です。フォームのクラスを使わない画面でも POST には必要です。

入力欄の `required` は空のまま「更新」を押すとブラウザが止める印です。ブラウザの検査は開発者ツールで外せます。だから Step 1 の `if not name or not email:` でも同じことを確かめています。

#### 確認方法

```text
poetry run flask run --debug
```

taro の詳細で「編集」を押します。名前に `taro`、メールアドレスに `taro@example.com` が入った画面が開きます。メールアドレスを `hanako@example.com` に書き換えて「更新」を押します。

![ユーザー編集の画面の上に赤い枠で、メールアドレスが使用済みというお知らせが出た画面](./screenshots/day25/user-edit-dup.png)

赤い枠で `このメールアドレスは既に使用されています。` が出て編集画面のままなら正しく動いています。入力欄は `taro@example.com` に戻ります。テンプレートが出しているのは `user.email` です。その `user` の中身はまだ書き換えていません。

そのまま何も変えずに「更新」を押します。taro の詳細に移って緑の枠で「ユーザー情報を更新しました。」が出ます。自分のメールアドレスと同じでも止まりません。Step 1 の重なりの検査で本人を除いたからです。確かめたら Ctrl+C で止めます。

#### 確認ポイント

- 他人のメールアドレスに直そうとするとメールアドレスが使用済みというお知らせが出る
- 今のままの値で「更新」を押すと詳細に「ユーザー情報を更新しました」のお知らせが出る

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `400 Bad Request` と `The CSRF token is missing.` の画面 | `csrf_token` の見えない欄が無い | `<form method="POST">` の次の行に `<input type="hidden" name="csrf_token" …>` を足す |
| 「名前とメールアドレスを入力してください。」が何を入れても出る | 入力欄の `name` が `name`・`email` でない | `name="name"` と `name="email"` の綴りを見直す |

### Step 5: 管理者のナビを足す（9分）

管理者にだけナビに「ユーザー」のリンクを出します。今は一覧を開くのに URL を打つしかありません。

```html
{# filepath: app/templates/base.html #}
{# ◆ ファイル全体を置き換え #}
{# ... #}
            <li class="nav-item"><a class="nav-link" href="{{ url_for('task.list_tasks') }}">タスク</a></li>
            {% if current_user.is_admin %}
            <li class="nav-item"><a class="nav-link" href="{{ url_for('user.list_users') }}">ユーザー</a></li>
            {% endif %}
            {% endif %}
          </ul>
          <ul class="navbar-nav">
{# ... #}
```

「タスク」のリンクの行とその下の `{% endif %}` の行の間に 3 行を差し込みます。上の 1 行と下の 3 行は今ある行です。差し込む場所の目印に載せました。

印は `ファイル全体を置き換え` です。ナビの行はどの `{% block %}` にも入っていないので単位の名前で指せません。上と下の `{# ... #}` が今の行をそのまま残すので、ファイルを丸ごと書き直す必要はありません。打つのは 3 行だけです。

```mermaid
flowchart TD
    A{"current_user.is_authenticated"} -->|True| B["プロジェクト・タスク"]
    B --> C{"current_user.is_admin"}
    C -->|True| D["ユーザー"]
    A -->|False| E["何も出さない"]
```

新しい `{% if %}` はログインしているかの `{% if %}` の内側に置きます。「ユーザー」のリンクは「プロジェクト」「タスク」と同じくログインした人向けの項目だからです。外に置いてもエラーにはなりません。ログインしていない人の `current_user` には `is_admin` がありません。Jinja は無い値を空として扱い、空の値は `if` を通りません。

ナビからリンクを消しても URL を打てば一覧の入口までは来られます。そこで止めているのは Step 1 の `if not current_user.is_admin:` です。ナビの `if` は開けない画面へのリンクを見せないための出し分けです。守りは Step 1 が受け持ちます。

#### 確認方法

```text
poetry run flask run --debug
```

`http://127.0.0.1:5000/` を開きます。

![ナビに「プロジェクト」「タスク」「ユーザー」が並んだトップページ](./screenshots/day25/nav-admin.png)

ナビの「タスク」の右に「ユーザー」が出れば正しく動いています。押すとユーザー一覧が開きます。確かめたら Ctrl+C で止めます。

#### 確認ポイント

- 管理者でログインするとナビの「タスク」の右に「ユーザー」が出る

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `jinja2.exceptions.TemplateSyntaxError: Unexpected end of template. Jinja was looking for the following tags: 'elif' or 'else' or 'endif'.` で始まる文 | 足した `{% endif %}` が無い | `{% endif %}` が 2 行続く形になっているかを見比べる |
| `werkzeug.routing.exceptions.BuildError: Could not build url for endpoint 'user.users'. Did you mean 'user.list_users' instead?` | `url_for` の名前が関数の名前と違う | `url_for('user.list_users')` に直す |

### Step 6: flask run で画面を開いて確かめる（10分）

管理者の hanako と一般ユーザーの taro で見え方を比べます。

```text
poetry run flask run --debug
```

#### 管理者で見る

1. 自分のユーザー（画像では hanako）でログインしてナビの「ユーザー」を押す
2. taro の行の「編集」を押してアドレスバーの URL を見る

一覧に 2 人が並びます。編集画面の URL は `http://127.0.0.1:5000/users/2/edit` のように `users` で始まります（番号はあなたの画面と違います）。

`url_for` は 1 つの関数が URL を 2 つ持つとき先に登録した方を作ります。デコレーター（`@` の行）は関数に近い下の行から 1 行ずつ働きます。`edit_user` では `/users/…` の行が下にあります。だからこちらが先に登録されます。どちらの URL を開いても同じ `edit_user` が動きます。画面は変わりません。

#### taro で見る

右上の「ログアウト」を押して taro でログインし直します。

![taro でログインしたトップページ。緑の枠で「おかえりなさい、taroさん！」が出て、ナビにユーザーのリンクが無い](./screenshots/day25/nav-taro.png)

ナビに「ユーザー」が出ません。アドレスバーに `http://127.0.0.1:5000/users` と打つとトップページに戻されて「管理者権限が必要です。」が出ます。

次に、はなこの編集画面を直接開きます。はなこの番号は、はなこでログインしたときの一覧の「詳細」のリンクの URL で分かります。この教材の手順どおりなら、Day 12 の taro が 1 番、Day 13 に登録したはなこが 2 番（Day 23 で見た `user_id` の `2`）なので、`http://127.0.0.1:5000/user/2/edit` です。下の画像とターミナルの記録は作者の手元のもので、自分のユーザーが 1 番だったため `/user/1/edit` になっています。

![赤い枠で「他のユーザーのプロフィールは編集できません。」が出た 403 アクセスできませんの画面](./screenshots/day25/edit-403.png)

上に赤い枠で「他のユーザーのプロフィールは編集できません。」、その下に「403 アクセスできません」が出ます。Step 1 で `flash` の後に `abort(403)` を呼んだのでお知らせと 403 の画面が一緒に出ました。ターミナルには次の行が出ます。

```text
127.0.0.1 - - [31/Oct/2026 06:49:40] "GET /user/1/edit HTTP/1.1" 403 -
```

最後に taro 自身の番号（この教材の手順どおりなら 1。`http://127.0.0.1:5000/user/1/edit`）で開くと、編集画面が開きます。本人は自分を直せます。確かめたら Ctrl+C で止めます。

#### 確認ポイント

- 管理者でログインすると `/users` に「ユーザー一覧」の見出しが出る
- 管理者でログインするとナビに「ユーザー」が出る
- taro でログインするとナビに「ユーザー」が出ない。`/users` を開くとトップページに戻される
- taro でも hanako の詳細は開ける。「編集」のボタンは出ない
- taro で hanako の編集画面を開くと 403 の画面が出る

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| taro でもナビに「ユーザー」が出る | taro も管理者になっている（`flask shell` で taro を書き換えた） | 表の下の `flask shell` の 5 行で taro の `is_admin` を `False` に戻す |
| taro で hanako の編集画面が開ける | Step 1 の `if user.id != current_user.id and not current_user.is_admin:` の `and` が `or` になっている | 「edit_user の骨組みを書く」のコードと見比べる |

taro を一般ユーザーに戻すときは `poetry run flask shell` を打ってから次の 5 行を打ちます。Step 2 で hanako を管理者にした手順の `True` を `False` に変えた形です。

```text
>>> taro = db.session.execute(db.select(User).filter_by(email="taro@example.com")).scalar_one_or_none()
>>> taro.is_admin = False
>>> db.session.commit()
>>> db.session.get(User, taro.id).is_admin
False
>>> exit()
```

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
	modified:   app/routes/user.py
	modified:   app/templates/base.html

Untracked files:
  (use "git add <file>..." to include in what will be committed)
	app/templates/user/detail.html
	app/templates/user/edit_user.html
	app/templates/user/list.html

no changes added to commit (use "git add" and/or "git commit -a")
```

```text
git add .
git commit -m "管理者のユーザー管理の画面を足す"
git push
```

```text
[main 5c1e0a7] 管理者のユーザー管理の画面を足す
 5 files changed, 193 insertions(+)
 create mode 100644 app/templates/user/detail.html
 create mode 100644 app/templates/user/edit_user.html
 create mode 100644 app/templates/user/list.html
```

`[main` の後ろの 7 文字はあなたの画面では違う文字になります。

```mermaid
flowchart LR
    A["git push"] --> B["GitHub の main"]
    B -->|autoDeploy: true| C["Render が build し直す"]
    C -->|成功| D["新しい版に切り替わる"]
    C -->|失敗| E["前の版が動き続ける"]
```

公開のときに書いた `render.yaml` の `branch: main` と `autoDeploy: true` の 2 行がこの流れを決めています。`main` に push があるたびに Render が `buildCommand` と `startCommand` を初めからやり直します。手で「デプロイ」を押す必要はありません。

Render の説明書には作り直しが途中で失敗したときは前の版が動き続けると書かれています（[Deploying on Render](https://render.com/docs/deploys)。2026 年 10 月 31 日に確認）。本番の画面が開けても新しい版に切り替わったとは限りません。だから今日の変更が届いたかは今日足した URL で確かめます。

#### 確認方法

デプロイが終わったかは本番の URL で判断します。Render のダッシュボードの表示は Render の都合で変わることがあるからです。

公開のときに開いた本番の URL（`https://` から始まり、`.onrender.com` で終わるもの）を開きます。本番に登録したユーザーでログインします。アドレスバーの URL の最後に `/users` を足して開きます。

| 画面 | 動いている版 |
|------|------|
| `404 ページが見つかりません` | 前の版。`/users` の URL がまだ無い。数分待って開き直す |
| トップページに「管理者権限が必要です。」 | 今日の版。`list_users` が管理者でない人を追い返した |

本番のデータベースは手元の `instance/site.db` とは別のものです。手元で `flask shell` から管理者にしたのは手元の hanako だけです。本番のユーザーは管理者ではありません。だから本番では「管理者権限が必要です。」が出るのが正しい動きです。ナビにも「ユーザー」は出ません。

この教材では本番に管理者を作りません。本番のデータベースを手で書き換える操作は打ち間違えると本番のユーザーの情報を直接壊すからです。今日のゴールは管理者の画面を手元で確かめるところまでです。

#### 確認ポイント

- `git commit` の出力に `5 files changed, 193 insertions(+)` が出る
- 本番の URL の `/users` を開くと、トップページに「管理者権限が必要です」のお知らせが出る

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| 10 分以上待っても本番の `/users` が 404 のまま | Render の作り直しが失敗し、前の版が動き続けている | ダッシュボードでサービスのログを開き、いちばん上のエラーの行を読む。赤い色で見つからなければ、`Traceback` か `Error` を含む行を探す。手元の `poetry run flask run --debug` で同じエラーが出ないかも確かめる |
| `git push` の後も Render のデプロイの一覧が増えない | `render.yaml` の `branch` が `main` でない | 手元の `render.yaml` を開いて `branch:` の行を `branch: main` に直し、commit・push する |
| `fatal: The current branch main has no upstream branch.` | Day 18 の `git push` で `-u` を付けなかった | `git push -u origin main` を打つ |

## 今日手に入れたもの

管理者はナビの「ユーザー」から全員の一覧を開いて言葉・役割・状態で絞り込めるようになりました。1 人ずつの詳細を開いて名前とメールアドレスを直せます。ほかの人と同じメールアドレスには直せません。

管理者でない人にはナビのリンクを出しません。URL を打っても一覧の入口で追い返します。詳細はログインした人なら誰でも開けます。他人の編集画面は 403 で止めます。今日の版は本番にも届きました。

## 今日学んだ用語

| 用語 | 意味 |
|------|------|
| `current_user.is_admin` | ログイン中の人が管理者なら `True`。ビューの入口とテンプレートの出し分けの両方で使う |
| ページ分け | 全部を 1 画面に並べないで決まった件数ずつ分けて出すこと |
| `db.paginate` | 問い合わせとページの番号・1 ページの件数から、そのページの分だけを取り出す Flask-SQLAlchemy の書き方 |
| `users.pages` / `users.page` / `users.iter_pages()` | 全部のページの数、今のページの番号、リンクに並べるページの番号 |
| `**filters` | 辞書の中身を名前つきの引数に広げて渡す書き方 |
| `selected` | `<option>` を初めから選ばれた状態にする印 |
| `abort` | 渡した番号のエラーをその場で起こす Flask の関数。起こした行で関数が止まる |
| 自動デプロイ（`autoDeploy`） | GitHub の決めたブランチに push があるたびに Render が本番を作り直すこと |

## 理解チェック

今日書いたコードと画面に出た結果を思い出しながら答えてみてください。答えは各問のすぐ下にあります。

**Q1. ナビに「ユーザー」のリンクを出さないのに、`list_users` の入口でも `is_admin` を確かめるのはなぜですか。**

A. リンクが無くてもアドレスバーに `/users` と打てば一覧の URL に来られるからです。ナビの `if` が決めるのは見せ方だけです。開くのを止めるのはビューの `if` です。Step 6 で taro が URL を打ったときに追い返されたのはビューの `if` のおかげです。

**Q2. メールアドレスの重なりを調べる条件に `User.id != user.id` を入れたのはなぜですか。**

A. 名前だけを直すときもメールアドレスは今のまま送られるからです。本人を除かないと自分のメールアドレスと重なったと判定して止まります。Step 4 で何も変えずに「更新」を押して通ったのはこの条件があるからです。

**Q3. 本番で `/users` を開くと「管理者権限が必要です。」が出ました。手元では hanako を管理者にしたのに、なぜですか。**

A. 本番のデータベースは手元の `instance/site.db` と別のものだからです。手元の `flask shell` で書き換えたのは手元の表だけです。本番のユーザーの `is_admin` は `False` のままです。

## 次回予告

明日の Day 26 では、タスクにかかった作業時間を記録できるようにします。

今日の一覧の担当タスクの列は件数を数えるだけでした。明日からはそのタスクに何時間かけたかも残していきます。

---

## 次に読むもの

- 前の日: [Day 24](./day24_コメントの投稿・編集・削除とRenderへの公開.md)
- 次の日: [Day 26](./day26_作業時間の記録.md)
- 最初の日: [Day 1](./day01_ターミナルを開きPythonを入れて値と変数を試す.md)

<!-- textlint-disable ja-technical-writing/ja-no-mixed-period, ja-technical-writing/no-doubled-conjunction, ja-technical-writing/no-exclamation-question-mark -->

---

## 奥付

| | |
|---|---|
| タイトル | Day 25: ユーザー管理（管理者） |
| 著者 | 磯貝光佑 |
| 版 | 第1版（2026年10月31日） |

© 2026 磯貝光佑

本書は購入者個人の利用に限ります。本書に掲載されたコードの写経、および自分のプロジェクトへの転用・改変は自由です。本書（PDF・Markdown）および付属コードの再配布・転売・第三者との共有は、形態を問わず禁止します。

<!-- textlint-enable ja-technical-writing/ja-no-mixed-period, ja-technical-writing/no-doubled-conjunction, ja-technical-writing/no-exclamation-question-mark -->
