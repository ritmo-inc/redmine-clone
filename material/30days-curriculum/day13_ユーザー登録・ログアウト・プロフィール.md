# Day 13: ユーザー登録・ログアウト・プロフィール

昨日はログインの画面を作りました。ただし今ログインできるのは、`flask shell` で表に入れた人だけです。新しい人が自分でアカウントを作る画面も、ログインをやめる入口もまだありません。

今日はユーザーまわりの残りの画面を全部作ります。登録・ログアウト・プロフィール・プロフィールの編集・パスワード変更の 5 つです。このうち 4 つは「ログインしている人だけが開ける画面」です。ログインしていない人をログイン画面へ回す `@login_required` という見張りも今日の中心です。

## 今日のゴール

Day 13 を終えると、ブラウザから自分でアカウントを作ってログインできるようになります。ログインした人は自分のプロフィールを開き、名前とメールアドレスとパスワードを変えられます。ログインしていない人がプロフィールを開くと、ログイン画面へ回されます。

![ログインした hanako が開いたプロフィールの編集画面](./screenshots/day13/edit-profile.png)

- [ ] `app/routes/user.py` に 5 つのビュー関数を足し、ログインしていない人がログイン画面へ回されることを確かめる
- [ ] 登録画面を作り、ブラウザからアカウントを作る
- [ ] プロフィール画面を作り、ログインした人の情報を表で見る
- [ ] プロフィールの編集画面を作り、名前とメールアドレスを変える
- [ ] パスワード変更の画面を作り、パスワードを変える
- [ ] `flask run --debug` で 5 つの画面を順に開き、ターミナルの記録を見る
- [ ] 5 つのファイルを commit にする

## なぜこれをやるのか

プロフィールの画面は「今ログインしている人」の情報を出します。Day 10 で見たとおり、ログインしている人は `current_user` で取り出せます。ではログインしていない人がプロフィールの URL を打ったらどうなるでしょうか。`current_user` には「ログインしていない人」を表す値が入っていて、名前もメールアドレスもありません。画面を作ろうとしてエラーになります。

そこで、ログインの要る画面には入口に見張りを置きます。ログインしていない人が来たら画面を作る前に止めて、ログイン画面へ回します。この見張りが `@login_required` です。

```mermaid
sequenceDiagram
    participant B as ブラウザ
    participant G as @login_required
    participant V as profile（ビュー関数）
    B->>G: GET /profile（ログインしていない）
    G-->>B: 302 で /login?next=%2Fprofile へ回す
    B->>G: GET /profile（ログインしている）
    G->>V: そのまま通す
    V-->>B: 200 でプロフィールの画面を返す
```

Day 10 で `login_manager` に書いた 3 行（`login_view`・`login_message`・`login_message_category`）は、この「回す先」と「回したときに出す知らせ」を決めた行でした。その 3 行が使われる場面が今日やっと来ます。

### 新しく学ぶ概念

今日の新しい概念は 3 つです。1 つ目は「ログインが要る画面の見張り」で、次の表の 3 行はその部品です。

| 部品 | 読み方 | 役割 | 例え |
|------|--------|------|------|
| `@login_required` | ログイン・リクワイアード | ビュー関数の前に置くデコレーター。ログインしていない人のリクエストを止め、`login_view` の画面へ回す | 職員室の入口の当番。名札の無い人は中に入れず、受付へ案内する |
| `login_view` | ログイン・ビュー | ログインしていない人を回す先のエンドポイント。Day 10 で `"user.login"` にした | 当番が「受付はあちら」と指す先 |
| `next` | ネクスト | 回した先の URL の `?next=` に付ける、元の行き先の URL | 受付に渡すメモ「この人は職員室に行きたかった」 |

2 つ目と 3 つ目は、Step 3 のプロフィール画面で使う小さな書き方です。

| 概念 | 役割 |
|------|------|
| 条件式 | `A if 条件 else B` の形で、条件によって 2 つの値の片方を選ぶ 1 行の if |
| Jinja のフィルター | `値\|length` のように `\|` の右の名前で、左の値に手を加える |

同じ Step で、日時を文字にする `strftime` というメソッドも初めて使います。Step 1 で出る `strip()` や `lower()` と同じく値に付いているメソッドの 1 つで、新しい書き方は要らないので概念には数えていません。

## 実装ステップ一覧

| ステップ | 作業内容 | 所要時間 |
|---------|---------|---------|
| Step 1 | 5 つのビューを書く | 40分 |
| Step 2 | 登録画面を書く | 16分 |
| Step 3 | プロフィール画面を書く | 14分 |
| Step 4 | プロフィール編集画面を書く | 16分 |
| Step 5 | パスワード変更画面を書く | 16分 |
| Step 6 | flask run で画面を開いて確かめる | 10分 |
| Step 7 | git add と git commit でこの Day の終わりを残す | 3分 |

**合計時間**: 約 115 分です。

表の分は手を動かす時間です。今日は写すコードが 152 行あります。読む時間とエラーを直す時間で 20 分ほどを足してください。全部で約 135 分です。2 回に分けるなら、Step 3 の確認が終わったところで区切れます。

### Step 1: 5つのビューを書く（40分）

`app/routes/user.py` に、今日の 5 つの画面のビュー関数を足します。テンプレートは Step 2 から 1 つずつ書きます。ビュー関数を先にそろえるのは、どの URL がどの関数につながり、どれにログインが要るかを先に一覧で見ておくためです。

足す場所は、昨日書いた `login` の上と下です。ファイルの中は次の順に並びます。

```mermaid
flowchart TB
    A["import の並びと user_bp（Day 12 から）"] --> B["register（1 つ目のブロック）"]
    B --> C["login（Day 12 から）"]
    C --> D["logout と profile（2 つ目のブロック）"]
    D --> E["edit_profile（3 つ目から 6 つ目のブロック）"]
    E --> F["change_password（7 つ目のブロック）"]
```

import の並びは変えません。`flash`・`login_required`・`logout_user`・`check_password_hash` などの今日使う名前は、昨日の import の並びに入っています。

#### 1 つ目のブロック: 登録のビュー

```python
# filepath: app/routes/user.py
# ◆ user_bp の後に追加
@user_bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("main.index"))

    # 必須・メールの形式・パスワードの長さと一致・重複は RegistrationForm の検証で見る
    form = RegistrationForm()
    if form.validate_on_submit():
        new_user = User()
        new_user.name = form.name.data.strip()
        new_user.email = form.email.data.strip().lower()
        new_user.set_password(form.password.data)

        db.session.add(new_user)
        db.session.commit()

        flash("アカウントが正常に作成されました。ログインしてください。", "success")
        return redirect(url_for("user.login"))

    return render_template("user/register.html", form=form)
```

`# ◆ user_bp の後に追加` は「`user_bp = Blueprint(…)` の行の下に足す」という印です。空行を 2 行にする場所が 2 か所あります。`user_bp` の行と `@user_bp.route("/register"…` の間が 1 か所目です。`return render_template("user/register.html"…` と `@user_bp.route("/login"…` の間が 2 か所目です。

登録の画面は誰でも開けます。まだアカウントの無い人が使う画面なので、`@login_required` は付けません。代わりに先頭の 2 行で、ログイン中の人が開いたときはトップへ送り返します。Day 12 の `login` にあるのと同じ 2 行です。ログイン中に登録画面を出しても、もう 1 つアカウントを作るだけなので、画面を出す意味がありません。

中身は昨日の `login` と同じ骨組みです。`validate_on_submit()` は Day 11 で見たとおり、POST で届いて全部の欄が決まりを満たすときだけ `True` を返します。GET で開いたときと、決まりを満たさない欄があったときは `False` になり、最後の行の `render_template` で画面を出します。

`True` のときの中身を上から読みます。

| 行 | していること |
|----|--------------|
| `form.name.data.strip()` | `strip()`（文字の前後の空白を取る文字列のメソッド）で、うっかり入れた空白を落とす |
| `.strip().lower()` | メールアドレスは `lower()`（英字を小文字にするメソッド）でそろえる。`Taro@Example.com` と `taro@example.com` を同じ人として扱うため |
| `new_user.set_password(…)` | Day 10 のメソッド。パスワードはハッシュにしてから表に入れる |
| `db.session.add`・`commit` | Day 9 で見た、表に行を 1 つ入れる 2 行 |
| `flash(…, "success")` | 次の画面に 1 回だけ出す知らせを預ける |
| `redirect(url_for("user.login"))` | ログイン画面へ移らせる |

`flash`（フラッシュ）は、知らせの文を次のリクエストまでセッションに預けておく Flask の関数です。2 つ目の引数は知らせの種類です。Day 7 で読んだ `base.html` の `get_flashed_messages` の行が預かった知らせを取り出し、種類に合わせた色の枠で出します。1 回取り出した知らせは消えるので、画面を開き直すと出ません。

保存の後に画面を返さずにログイン画面へ移らせるのは、昨日の `login` と同じ理由です。POST の結果の画面でブラウザの再読み込みを押すと、同じ POST がもう一度送られます。登録なら同じ人をもう一度入れようとします。別の画面へ移らせておけば、再読み込みはその画面の GET になります。

#### 2 つ目のブロック: ログアウトとプロフィール

```python
# filepath: app/routes/user.py
# ◆ login の後に追加
@user_bp.route("/logout", methods=["GET", "POST"])
@login_required
def logout():
    logout_user()
    flash("ログアウトしました。", "info")
    return redirect(url_for("user.login"))

# ◆ logout の後に追加
@user_bp.route("/profile")
@login_required
def profile():
    return render_template("user/profile.html", user=current_user)
```

印が 2 つあります。上の印で `login` の下に `logout` を足し、下の印でその `logout` の下に `profile` を足します。どちらも関数の間の空行は 2 行です。

ここで初めて `@login_required` が出ます。`@user_bp.route(…)` の行と `def` の行の間に置きます。順番には意味があります。

```mermaid
flowchart BT
    A["def profile()<br>（画面を作る関数）"] --> B["@login_required<br>見張りを付けた関数にくるむ"]
    B --> C["@user_bp.route('/profile')<br>くるんだ関数を URL に登録する"]
```

デコレーターは `def` に近い行から順に効きます。まず `@login_required` が `profile` を「見張り付きの関数」にくるみます。次に `@user_bp.route` が、そのくるんだ関数を `/profile` の URL に登録します。2 行を逆にすると、URL に登録されるのは見張りの無い `profile` です。ログインしていない人も通ってしまいます。

`logout` にも `@login_required` を付けます。ログインしていない人にはやめるログインがありません。その人が `/logout` を開くとログイン画面へ回されます。`methods=["GET", "POST"]` にしてあるのは、Day 14 でナビに置く「ログアウト」がリンク（GET）だからです。`logout_user()` は Day 10 の `flask shell` で試した関数で、セッションからユーザーの番号を消します。

`profile` は、テンプレートに `user` という名前で `current_user` を渡すだけの関数です。プロフィールを開けるのはログインしている人だけなので、`current_user` には必ず `User` が入っています。

#### 3 つ目のブロック: プロフィールの編集（保存まで）

`edit_profile` は長いので 4 回に分けて書きます。先に「受け取って保存する」までを書き、4 つ目から 6 つ目のブロックで、保存の前に断る場合を 1 つずつ間に足します。長すぎる値・ほかの人と同じ名前・ほかの人と同じメールアドレスの 3 つです。

```python
# filepath: app/routes/user.py
# ◆ profile の後に追加
@user_bp.route("/profile/edit", methods=["GET", "POST"])
@login_required
def edit_profile():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()

        if not name or not email:
            flash("名前とメールアドレスを入力してください。", "error")
            return render_template("user/edit_profile.html", user=current_user)

        # ユーザー情報を更新
        current_user.name = name
        current_user.email = email
        db.session.commit()

        flash("プロフィールを更新しました。", "success")
        return redirect(url_for("user.profile"))

    return render_template("user/edit_profile.html", user=current_user)
```

`profile` の下に、空行 2 行をあけて足します。

この関数はフォームクラスを使いません。Day 11 で見た `request.form` から値を直接読みます。`request.method` には、届いたリクエストが `"GET"` か `"POST"` かが文字で入っています。`request.form.get("name", "")` は、`name` の欄が届かなかったときに `None` の代わりに空の文字 `""` を返します。`None` のままだと次の `.strip()` がエラーになるので、空の文字にしておきます。

保存の行は `db.session.add` を呼びません。`current_user` は表から取り出した行そのものなので、属性を書き換えて `commit` すれば表の行が書き換わります。Day 9 で見た「取り出して書き換えて commit」と同じ形です。

#### 4 つ目のブロック: 長すぎる名前とメールアドレスを断る

```python
# filepath: app/routes/user.py
# ◆ edit_profile を置き換え
    # ...
            flash("名前とメールアドレスを入力してください。", "error")
            return render_template("user/edit_profile.html", user=current_user)

        # 名前は登録画面と同じ50文字まで。メールは列の長さの120文字まで。列より長い値は
        # PostgreSQL が保存のときに断って 500 になるので、保存の前に断る
        if len(name) > 50 or len(email) > 120:
            flash(
                "名前は50文字以内、メールアドレスは120文字以内で入力してください。",
                "error",
            )
            return render_template("user/edit_profile.html", user=current_user)

        # ユーザー情報を更新
    # ...
```

`# ◆ edit_profile を置き換え` と `# ...` は Day 8 から使っている形です。`flash("名前とメールアドレスを…` の行と、その下の `return` の行は、3 つ目のブロックで書いた行です。この 2 行が足す場所の目印になります。その `return` の行と `# ユーザー情報を更新` の行の間に、空行と 8 行を足します。`# ...` の行は打ちません。

`len(name)` は文字の数を返します。`len(name) > 50 or len(email) > 120` は「名前が 50 文字より多い、またはメールアドレスが 120 文字より多い」です。登録画面は Day 11 の `RegistrationForm` の `Length(min=2, max=50)` と `Length(max=120)` で長さを確かめていました。この画面はフォームクラスを使わないので、同じ上限をここで確かめます。

2 つの上限は、決まり方が違います。名前の 50 文字は登録画面に合わせた上限で、表の `name` の列（Day 8 の `String(120)`）には 120 文字まで入ります。メールアドレスの 120 文字は、表の `email` の列の長さそのものです。

列より長い値をそのまま `commit` すると、どうなるでしょうか。手元の SQLite は列の長さを確かめずに保存します。公開に使う PostgreSQL は保存の時点でエラーを出し、利用者の画面は 500 のエラーページになります。先に断れば、どちらのデータベースでも「何文字までか」を赤い枠で知らせられます。

#### 5 つ目のブロック: ほかの人と同じ名前を断る

```python
# filepath: app/routes/user.py
# ◆ edit_profile を置き換え
    # ...
                "error",
            )
            return render_template("user/edit_profile.html", user=current_user)

        # ユーザー名の重複チェック（自分以外）
        existing_user = db.session.execute(
            db.select(User).filter(User.name == name, User.id != current_user.id)
        ).scalar_one_or_none()
        if existing_user:
            flash("このユーザー名は既に使用されています。", "error")
            return render_template("user/edit_profile.html", user=current_user)

        # ユーザー情報を更新
    # ...
```

4 つ目のブロックの `"error",`・`)`・`return` の 3 行が目印です。その `return` の行と `# ユーザー情報を更新` の行の間に、空行と 7 行を足します。

足した 7 行は、「自分以外の人で、同じ名前の人」を表から探します。`filter` に 2 つの条件を並べると、両方を満たす行だけが選ばれます。

| 条件 | 意味 |
|------|------|
| `User.name == name` | 名前が、今送られてきたものと同じ |
| `User.id != current_user.id` | 自分ではない（`!=` は「等しくない」） |

Day 8 で `User` の `name` 列に `unique=True`（同じ値を 2 つ入れない決まり）を付けました。ほかの人と同じ名前のまま `commit` すると、データベースが保存を断り、画面は 500 のエラーページになります。表へ入れる前に自分で探しておけば、`このユーザー名は既に使用されています。` と知らせて画面を出し直せます。

#### 6 つ目のブロック: ほかの人と同じメールアドレスを断る

```python
# filepath: app/routes/user.py
# ◆ edit_profile を置き換え
    # ...
            flash("このユーザー名は既に使用されています。", "error")
            return render_template("user/edit_profile.html", user=current_user)

        # メールアドレスの重複チェック（自分以外）
        existing_user = db.session.execute(
            db.select(User).filter(User.email == email, User.id != current_user.id)
        ).scalar_one_or_none()
        if existing_user:
            flash("このメールアドレスは既に使用されています。", "error")
            return render_template("user/edit_profile.html", user=current_user)

        # ユーザー情報を更新
    # ...
```

5 つ目のブロックの `flash("このユーザー名は…` と `return` の 2 行が目印です。その `return` の行と `# ユーザー情報を更新` の行の間に、空行と 7 行を足します。

形は 5 つ目のブロックと同じで、比べる列が `User.email` に変わりました。`email` の列にも `unique=True` が付いています。

2 つの探し方のどちらにも `User.id != current_user.id` を付けています。この条件が無いとどうなるか考えてみてください。メールアドレスを変えずに名前だけ変えて保存すると、表には「同じメールアドレスの人」として自分が見つかります。自分のアドレスなのに `このメールアドレスは既に使用されています。` と断られてしまいます。

#### 7 つ目のブロック: パスワード変更

```python
# filepath: app/routes/user.py
# ◆ edit_profile の後に追加
@user_bp.route("/change_password", methods=["GET", "POST"])
@user_bp.route("/user/change_password", methods=["GET", "POST"])  # 別名の URL
@login_required
def change_password():
    form = PasswordChangeForm()

    if form.validate_on_submit():
        current_password = form.current_password.data or ""
        new_password = form.new_password.data or ""

        # 現在のパスワードを確認
        if not check_password_hash(current_user.password_hash, current_password):
            flash("現在のパスワードが正しくありません。", "error")
            return render_template("user/password_change.html", form=form)

        # 新しいパスワードを設定
        current_user.password_hash = generate_password_hash(new_password)
        db.session.commit()

        flash("パスワードを変更しました。", "success")
        return redirect(url_for("user.profile"))

    return render_template("user/password_change.html", form=form)
```

`edit_profile` の下に、空行 2 行をあけて足します。これでファイルの最後の関数になります。

`@user_bp.route` が 2 行あります。1 つの関数に URL を 2 つ付けられて、`/change_password` と `/user/change_password` のどちらを開いても同じ画面が出ます。

2 つ目の行は、このアプリの元の版から残っている別名（エイリアス）です。後ろの `# 別名の URL` は、どちらのアドレスでも同じ画面が開くことを書いたコメントです。ほかの画面からこの URL を文字で書いて開くことはしません。それでも写しておくのは、Step 3 のボタンの行き先と Step 6 の記録を教材と同じにするためです（Step 3 で説明します）。

`@login_required` は 2 行の `@user_bp.route` の下、`def` のすぐ上に置きます。

入力欄の決まり（空でない・8 文字以上・確認と一致）は、Day 11 の `PasswordChangeForm` が見ます。フォームクラスでは確かめられないことが 1 つ残ります。「今のパスワードが合っているか」です。表のハッシュと比べる必要があるので、ビュー関数の中で確かめます。

`check_password_hash` と `generate_password_hash` は、Day 10 で `User` の `check_password` と `set_password` の中に書いた関数と同じ物です。合わなければ知らせを出して画面を出し直し、合えば新しいパスワードのハッシュで書き換えます。`form.current_password.data or ""` の `or ""` は、値が `None` のときに空の文字を使う書き方です。

#### 確認方法

ターミナルで URL の一覧を出します。

```text
poetry run flask routes
```

```text
Endpoint              Methods    Rule
--------------------  ---------  -----------------------
main.index            GET        /
static                GET        /static/<path:filename>
user.change_password  GET, POST  /user/change_password
user.change_password  GET, POST  /change_password
user.edit_profile     GET, POST  /profile/edit
user.login            GET, POST  /login
user.logout           GET, POST  /logout
user.profile          GET        /profile
user.register         GET, POST  /register
```

![flask routes で今日の URL を一覧にした結果](./screenshots/day13/flask-routes.png)

`user.` で始まる行が 7 行になりました。`user.change_password` は URL が 2 つあるので 2 行あります。

続けて `poetry run flask run --debug` で起動します。Day 12 の終わりに taro でログインしたので、ブラウザはまだ taro のセッションの Cookie を持っています。先に、2 つ目のブロックで書いた `logout` を使ってログアウトします。アドレス欄に `http://127.0.0.1:5000/logout` を打って開きます。

| 出た画面 | 意味 |
|---------|------|
| ログイン画面に水色の枠で「ログアウトしました。」 | taro のままだったので、`logout_user()` でログアウトした |
| ログイン画面に黄色の枠で「このページにアクセスするにはログインが必要です。」 | ブラウザを閉じたときなどに Cookie が消え、もうログアウトしていた。`@login_required` がログイン画面へ回した |

`logout_user()` は「ログインを記憶する」の Cookie も消します。シークレットウィンドウ（Cookie を持たない別の窓）で開いても同じ確認ができます。どちらの画面でも、ここからはログインしていない状態です。続けて `http://127.0.0.1:5000/profile` を開きます。ブラウザのアドレス欄が `http://127.0.0.1:5000/login?next=%2Fprofile` に変わり、黄色の枠の知らせが付いたログイン画面が出ます。

![ログインせずに /profile を開くとログイン画面へ回される](./screenshots/day13/s1-login-required.png)

アドレス欄の `?next=%2Fprofile` が、`@login_required` が付けた「元の行き先」のメモです。`%2F` は `/` を URL の中で書くときの形で、読むと `next=/profile` です。黄色の枠の文は Day 10 の `login_message`、黄色は `login_message_category` の `"warning"` です。`/logout` と `/profile` を開いたあとのターミナルには、次の 4 行が出ます。


```text
127.0.0.1 - - [02/Nov/2026 15:45:57] "GET /logout HTTP/1.1" 302 -
127.0.0.1 - - [02/Nov/2026 15:45:57] "GET /login HTTP/1.1" 200 -
127.0.0.1 - - [02/Nov/2026 15:45:57] "GET /profile HTTP/1.1" 302 -
127.0.0.1 - - [02/Nov/2026 15:45:57] "GET /login?next=/profile HTTP/1.1" 200 -
```

上の 2 行がログアウト、下の 2 行がプロフィールです。`/profile` は `302`（別の URL へ移れという返事）で、画面を作る前に止められました。テンプレートがまだ無くてもこの確認ができるのは、`profile` の中身が一度も動いていないからです。

`/register` は、まだ開いても `jinja2.exceptions.TemplateNotFound: user/register.html` のエラーの画面になります。テンプレートは次の Step で作ります。確かめたら Ctrl+C で止めます。

#### 確認ポイント

- `flask routes` に `user.register`・`user.logout`・`user.profile`・`user.edit_profile`・`user.change_password` が出る
- `/logout` を開くとログイン画面に移り、水色か黄色の枠の知らせが出る
- ログアウトした後に `/profile` を開くと、アドレス欄が `/login?next=%2Fprofile` になり、黄色の知らせが出る

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `/profile` を開くと `jinja2.exceptions.TemplateNotFound: user/profile.html` が出る | 昨日の taro のログインが残っていて、`@login_required` が通した | 先に `/logout` を開いてから `/profile` を開き直す |
| `flask routes` で `IndentationError` で始まる文が出る | 足した関数の中の行の空白の数がそろっていない | エラーの `line` の番号の行を見て、関数の中は空白 4 つ、`if` の中は 8 つにそろえる |
| `AssertionError: View function mapping is overwriting an existing endpoint function: user.profile` | 同じ名前の関数を 2 回書いた | `def profile` などを検索して、2 つ目を消す |
| ログインせずに `/profile` を開くと `jinja2.exceptions.UndefinedError: 'werkzeug.local.LocalProxy object' has no attribute 'created_at'` が出る（Step 3 の後） | `@login_required` を `@user_bp.route` の上に書いた | `@login_required` を `@user_bp.route` と `def` の間に移す |
| `NameError: name 'login_required' is not defined` | Day 12 の import の並びの `from flask_login import` の行が違う | `from flask_login import current_user, login_required, login_user, logout_user` の 1 行になっているか見比べる |
| `/profile` を開くと `jinja2.exceptions.TemplateNotFound: user/profile.html` が出る | Day 12 の taro でログインしたままなので、見張りを通って `profile` が動き、まだ無いテンプレートを探した | `http://127.0.0.1:5000/logout` を開いてログアウトしてから、`/profile` を開き直す |

### Step 2: 登録画面を書く（16分）

`/register` で出す画面を作ります。入力欄は Day 11 の `RegistrationForm` の 4 つです。作りは昨日のログイン画面とほぼ同じで、並べる欄が違います。

ファイルは `app/templates/user/` フォルダの中に作ります。昨日 `login.html` を作ったフォルダです。

```text
app/templates/user/
├── login.html      （Day 12）
└── register.html   （今日作る）
```

```jinja
{# filepath: app/templates/user/register.html #}
{% extends "base.html" %} {% block title %}登録{% endblock %} {% block content
%}
<div class="auth-page"><div class="auth-card">
  <h1 class="auth-brand">登録</h1>
  <form method="POST" action="{{ url_for('user.register') }}">
    {{ form.hidden_tag() }}
    {% for field in [form.name, form.email, form.password, form.password_confirm] %}
    <div class="mb-3">
      {{ field.label(class="form-label") }}
      {{ field(class="form-control", required=True) }}
      {% for error in field.errors %}
      <div class="text-danger small">{{ error }}</div>
      {% endfor %}
    </div>
    {% endfor %}
    <button type="submit" class="btn btn-primary w-100">登録</button>
  </form>
</div></div>
{% endblock %}
```

先頭の `{# filepath: … #}` の行は打ちません。今日の教材で「N 行目」と書くときは、この打たない行を数えずに、あなたが作るファイルの行で数えます。

1 行目の終わりの `{% block content` と 2 行目の `%}` は、2 行に分かれていても 1 つの `{% block content %}` です。Jinja は `{%` と `%}` の間の改行を空白と同じに扱います。昨日の `login.html` も 1 行目の終わりの `{% block` と 2 行目の `content %}` で 1 つのタグを 2 行に分けていました。分ける位置は違っても意味は同じです。

`login.html` との違いは 3 か所です。

| 場所 | login.html | register.html |
|------|-----------|---------------|
| `{% block title %}` と `<h1>` | ログイン | 登録 |
| `action` の送り先 | `url_for('user.login')` | `url_for('user.register')` |
| `for` で並べる欄 | `form.email`・`form.password` | `form.name`・`form.email`・`form.password`・`form.password_confirm` |

`{{ form.hidden_tag() }}` は、Day 12 で見た CSRF の合言葉 `csrf_token` を、見えない入力欄として出す行です。この行が無いと、送信したときにアプリが合言葉の無い POST として断ります。

`for` の中の 1 回分が、入力欄 1 つのまとまりです。ラベル・入力欄・その欄のエラーの文を縦に並べます。`field.errors` は Day 11 の `form.errors` の、その欄の分のリストです。エラーが無ければ `for` の中は 1 回も動かず、何も出ません。

#### 確認方法

`poetry run flask run --debug` で起動し、`http://127.0.0.1:5000/register` を開きます。見出し「登録」と、ユーザー名・メールアドレス・パスワード・パスワードを確認の 4 つの入力欄が出ます。

まず間違った入力を送ります。ユーザー名に `hanako`、メールアドレスに `hanako@example.com` を入れます。パスワードに `himitsu123`、確認に `himitsu124` を入れて「登録」を押します。

![パスワードの確認が違うと登録画面に戻り、ユーザー名とメールアドレスだけが残る](./screenshots/day13/register-error.png)

確認の欄の下に赤い字で「パスワードが一致しません」が出ます。アドレス欄は `/register` のままです。`validate_on_submit()` が `False` を返し、ビュー関数の最後の行の `render_template` で画面を出し直したからです。ユーザー名とメールアドレスは入れた文字が残っています。パスワードの 2 つの欄は空に戻ります。パスワードを画面に書き戻さないのは `PasswordField` の決まりです。

パスワードを 2 つとも `himitsu123` にして、もう一度「登録」を押します。

![登録に成功するとログイン画面へ移り、緑の知らせが出る](./screenshots/day13/register-done.png)

ログイン画面へ移り、緑の枠で「アカウントが正常に作成されました。ログインしてください。」が出ます。`flash` の 2 つ目の引数の `"success"` が、`base.html` で `alert-success`（緑の枠）になりました。

表には、Day 12 に `flask shell` で入れた taro（`taro@example.com`）もいます。これで 2 人です。taro は Step 4 でメールアドレスの重複を試すときに使うので、登録画面で作り直しません。

最後に、taro と同じメールアドレスで 3 人目を作ろうとしてみます。ユーザー名 `jiro`、メールアドレス `Taro@Example.com`、パスワードは 2 つとも `himitsu123` で送ります。メールアドレスの欄の下に `このメールアドレスは既に登録されています。` が出ます。大文字の `Taro@Example.com` でも断られたのは、`RegistrationForm` の `validate_email` が小文字に直してから表を探すからです。

#### 確認ポイント

- 確認のパスワードが違うと、`/register` のまま「パスワードが一致しません」が出る
- 正しく送ると `/login` へ移り、緑の知らせが出る
- `Taro@Example.com` でも、メールアドレスの欄の下に「登録済み」を知らせるエラーの文が出る

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `jinja2.exceptions.TemplateNotFound: user/register.html` | ファイルの名前か置き場が違う | `app/templates/user/register.html` になっているか確かめる。`templates` の `s` の抜けにも気をつける |
| 「登録」を押すと `Bad Request` と `The CSRF token is missing.` の画面になる | `{{ form.hidden_tag() }}` の行が無い | `<form …>` の次の行に `{{ form.hidden_tag() }}` を足す |
| `jinja2.exceptions.UndefinedError: 'app.forms.user.RegistrationForm object' has no attribute 'pasword_confirm'` のように欄の名前が出る | `for` の `[…]` の中の欄の名前を打ち間違えた | Day 11 の `RegistrationForm` の欄の名前と見比べる |
| 正しく送ると、ログイン画面ではなくトップページに移り、緑の枠の知らせが出る | taro でログインしたままだった。登録の後に開いた `/login` が、ログイン中の人をトップページへ送った | hanako の登録は済んでいる。`http://127.0.0.1:5000/logout` を開いてログアウトし、Step 3 へ進む。登録をやり直すと `このメールアドレスは既に登録されています。` で断られる |
| ユーザー名 `taro` で登録すると `このユーザー名は既に使用されています。` が出る | taro は Day 12 に入れてあり、表にもういる | taro は作り直さずに先へ進む |

### Step 3: プロフィール画面を書く（14分）

ログインした人の情報を表で見せる画面を作ります。Step 1 の `profile` が `user=current_user` で渡した値を、テンプレートの中で `user` として使います。

```jinja
{# filepath: app/templates/user/profile.html #}
{% extends "base.html" %} {% block title %}プロフィール{% endblock %}
{% block content %}
<div class="page">
  <h1 class="page-title mb-4">プロフィール</h1>
  <table class="table detail-table mb-4">
    <tr><th>名前</th><td>{{ user.name }}</td></tr>
    <tr><th>メールアドレス</th><td>{{ user.email }}</td></tr>
    <tr><th>役割</th><td><span class="status-badge status-{{ 'warning' if user.is_admin else 'info' }}">{{ "管理者" if user.is_admin else "一般ユーザー" }}</span></td></tr>
    <tr><th>登録日</th><td>{{ user.created_at.strftime('%Y-%m-%d') }}</td></tr>
    <tr><th>担当タスク</th><td>{{ user.assigned_tasks|length }} 件</td></tr>
  </table>
  <a href="{{ url_for('user.edit_profile') }}" class="btn btn-primary">プロフィールを編集</a>
  <a href="{{ url_for('user.change_password') }}" class="btn btn-outline-secondary">パスワードを変更</a>
</div>
{% endblock %}
```

`app/templates/user/profile.html` を作って書きます。1 行目の `{# filepath: … #}` の行は打ちません。

`<table>` の 1 行（`<tr>`）が、見出し（`<th>`）と値（`<td>`）の組 1 つです。Day 3 で読んだ表のタグです。`class="table detail-table mb-4"` の `table` は Bootstrap の class で、表に罫線を引きます。`detail-table` は配布の `tokens.css` の class で、表を白い枠の中に入れ、左の見出しの列を小さな灰色の文字にします。`mb-4` は下の余白です。

いちばん外の `<div class="page">` と見出しの `page-title` も配布の `tokens.css` の class です。今日からログインした後の画面は、どれもこの 2 つで始めます。

| class | 見た目 |
|------|------|
| `page` | 中身の横幅の上限を決めて画面の中央に寄せ、上下左右に余白を取る |
| `page-title` | ページの見出しの大きさと太さ |
| `status-badge` | 文字を小さな札にする。後ろに付ける `status-warning`（茶）・`status-info`（濃い灰）などで色と形を選ぶ |

役割の行の `status-{{ 'warning' if user.is_admin else 'info' }}` は、管理者なら `status-warning`、そうでなければ `status-info` になります。class の名前の一部を条件で選ぶ書き方です。

札は 2 つの形を使い分けます。`status-warning`・`status-info`・`status-danger` は縁取りの札で、役割や優先度のような「その物の性質」に使います。`status-secondary`・`status-primary`・`status-success` は先頭に点の付いた丸い札で、未対応・進行中・完了のような「今の状態」に使います。Day 17 から出てくる札も、この決まりで形が決まります。

値の 5 行のうち 3 行は、`{{ user.name }}` のような列の値をそのまま出す形ではありません。

| 書き方 | 意味 |
|--------|------|
| `"管理者" if user.is_admin else "一般ユーザー"` | 条件式（1 行で書く if）。`is_admin` が `True` なら前の文字、`False` なら後ろの文字になる |
| `user.created_at.strftime('%Y-%m-%d')` | `strftime`（日時を決まった形の文字にするメソッド）で `2026-10-31` の形にする。`%Y` が年、`%m` が月、`%d` が日 |
| `user.assigned_tasks\|length` | `\|length` はフィルター（`\|` の左の値に手を加える Jinja の書き方）で、値の個数を数える |

`assigned_tasks` は「その人が担当しているタスクの一覧」です。タスクの表はまだ無いので、今の `User` にこの名前はありません。Jinja は無い名前を空の値として扱い、`|length` は `0` を返します。だから今は「0 件」と出ます。Day 16 で `User` に `assigned_tasks` を足すと、この行に本物の担当の数が入ります。

この「無い名前でもエラーにしない」動きは、打ち間違いも隠します。`{{ user.name }}` を `{{ user.nmae }}` と打ち間違えても、エラーは出ずに名前の欄が空になります。表のどこかが空なら、まずその行の名前の綴りを見てください。

下の 2 つのボタンは、`<a>` のリンクに Bootstrap の `btn` の class を付けてボタンの見た目にしたものです。

`url_for('user.change_password')` は、URL が 2 つある `change_password` のうち `/user/change_password` を作ります。Step 1 で見たとおりデコレーターは `def` に近い行から効くので、`/user/change_password` の行が先に登録されます。`url_for` は先に登録された URL を使います。どちらを開いても同じ画面なので困ることはありません。

#### 確認方法

`http://127.0.0.1:5000/login` を開き、Step 2 で作った `hanako@example.com` と `himitsu123` でログインします。トップページに移り、緑の枠で `おかえりなさい、hanakoさん！` が出ます。

アドレス欄に `http://127.0.0.1:5000/profile` を打って開きます。ナビの「プロフィール」のリンクは Day 14 で足すので、今日は URL を打って開きます。名前・メールアドレス・役割・登録日・担当タスクの表と、2 つのボタンが出ます。

![ログインした hanako のプロフィール画面](./screenshots/day13/profile.png)

今度は `next` が働くところを見ます。右上の「ログアウト」はまだ無いので、アドレス欄に `http://127.0.0.1:5000/logout` を打ってログアウトします。続けて `http://127.0.0.1:5000/profile` を開くと、Step 1 の確認と同じく `/login?next=%2Fprofile` のログイン画面へ回されます。この画面で hanako としてログインすると、トップページではなく `/profile` へ移り、プロフィールの画面が出ます。

戻り先へ移れるのは、Day 12 で書いた 2 か所が組になっているからです。

```mermaid
sequenceDiagram
    participant B as ブラウザ
    participant L as login（Day 12）
    B->>L: GET /login?next=/profile
    L-->>B: ログイン画面（送り先は /login?next=/profile）
    B->>L: POST /login?next=/profile（メールアドレスとパスワード）
    L->>L: next の 4 つの条件を確かめる
    L-->>B: 302 で /profile へ
```

1 か所目は `login.html` の `action="{{ url_for('user.login', next=request.args.get('next')) }}"` です。画面を開いた URL の `next` を、ボタンを押したときの送り先にも付け直します。2 か所目は `login` の 5 つ目のブロックです。POST の URL から `next` を読み、このサイトの中のパスだけに送ります。`/login?next=https://evil.example/` のように外のサイトを指す `next` でログインした場合は、トップページへ移ります。

登録日は登録した日の日付です。あなたの画面では違う日付になります。

#### 確認ポイント

- `/profile` に hanako の名前とメールアドレスが出る
- 役割が「一般ユーザー」、担当タスクが「0 件」になる
- ログアウトしてから `/profile` を開き、回されたログイン画面でログインすると `/profile` に移る

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `jinja2.exceptions.TemplateSyntaxError: unexpected '}'` で始まる文 | `{{` と `}}` の組の片方が欠けた | エラーに出る行番号の行の `{{` と `}}` を数えてそろえる |
| `werkzeug.routing.exceptions.BuildError: Could not build url for endpoint 'user.edit_profiles'` のようにエンドポイントの名前が出る | `url_for` の中の名前を打ち間違えた | `user.edit_profile` と `user.change_password` に直す。Step 1 の `flask routes` の `Endpoint` の列と同じ名前にする |
| 登録日の欄が `2026-10-31 06:43:26.705343` のように時刻まで出る | `.strftime('%Y-%m-%d')` を書き忘れた | `{{ user.created_at.strftime('%Y-%m-%d') }}` に直す |
| hanako でログインしようとして `/login` を開くと、すぐトップページに移る。または `おかえりなさい、taroさん！` のまま変わらない | taro でログインしたままなので、`login` の最初の 2 行がトップページへ送り返した | `http://127.0.0.1:5000/logout` を開いてログアウトしてから、hanako でログインし直す |

### Step 4: プロフィール編集画面を書く（16分）

名前とメールアドレスを書き換える画面を作ります。Step 1 の `edit_profile` はフォームクラスを使わないので、入力欄の HTML も自分で書きます。

```jinja
{# filepath: app/templates/user/edit_profile.html #}
{% extends "base.html" %} {% block title %}プロフィールの編集{% endblock %}
{% block content %}
<div class="page">
  <h1 class="page-title mb-4">プロフィールの編集</h1>
  <form method="POST" action="{{ url_for('user.edit_profile') }}" class="form-card">
    <input type="hidden" name="csrf_token" value="{{ csrf_token() }}" />
    <div class="mb-3">
      <label for="name" class="form-label">名前</label>
      <input type="text" class="form-control" id="name" name="name" value="{{ request.form.get('name', user.name) }}" required />
    </div>
    <div class="mb-3">
      <label for="email" class="form-label">メールアドレス</label>
      <input type="email" class="form-control" id="email" name="email" value="{{ request.form.get('email', user.email) }}" required />
    </div>
    <button type="submit" class="btn btn-primary">保存</button>
    <a href="{{ url_for('user.profile') }}" class="btn btn-secondary">キャンセル</a>
  </form>
</div>
{% endblock %}
```

`app/templates/user/edit_profile.html` を作って書きます。1 行目の `{# filepath: … #}` の行は打ちません。

`<form>` に付けた `form-card` は、フォームを白い面・枠で囲み、横幅を読みやすい長さに抑える `tokens.css` の class です。パスワード変更の画面でも同じ形にします。

フォームクラスが無いので、`form.hidden_tag()` が使えません。代わりにファイルの 6 行目（`<input type="hidden" …>` の行）で CSRF の合言葉の入力欄を自分で書きます。`csrf_token()` は Day 12 の `CSRFProtect` がどのテンプレートでも使えるようにした関数で、合言葉の文字を返します。入力欄の `name` を `csrf_token` にすると、アプリは届いた合言葉を確かめられます。

入力欄の `name` 属性の `name` と `email` が、Step 1 の `request.form.get("name", "")` と `request.form.get("email", "")` の名前です。ここが合っていないと、ビュー関数には空の文字が届きます。

入力欄の `value`（最初から入っている文字）の書き方に注目してください。

```mermaid
flowchart LR
    A["edit_profile.html を描く"] --> B{"request.form に<br>name がある?"}
    B -->|"GET で開いた（無い）"| C["user.name<br>（表の今の名前）"]
    B -->|"POST で断られた（ある）"| D["送った名前<br>（打ち直さなくてよい）"]
```

GET で開いたときは `request.form` が空なので、2 つ目の引数の `user.name` が入ります。POST で送ってメールアドレスの重複で断られたときは、送った文字が `request.form` に残っています。だから打った文字がそのまま入力欄に戻ります。

#### 確認方法

hanako でログインしたまま、`http://127.0.0.1:5000/profile` の「プロフィールを編集」を押します。アドレス欄が `/profile/edit` になり、名前に `hanako`、メールアドレスに `hanako@example.com` が入った画面が出ます。

先に、4 つ目のブロックの長さの上限を確かめます。名前の欄の `hanako` を消し、次の 51 文字（`0123456789` を 5 回と、最後に `x`）を写して入れ、「保存」を押します。

```text
01234567890123456789012345678901234567890123456789x
```

赤い枠で `名前は50文字以内、メールアドレスは120文字以内で入力してください。` が出て、表は書き換わりません。名前の欄には送った 51 文字が残っています。名前の欄を `hanako` に戻してから次へ進みます。

メールアドレスを `taro@example.com` に書き換えて「保存」を押します。

![ほかの人のメールアドレスにすると断られ、入力した文字は残る](./screenshots/day13/edit-profile-error.png)

赤い枠で `このメールアドレスは既に使用されています。` が出ます。Day 12 に `flask shell` で入れた taro のアドレスなので、6 つ目のブロックの 7 行が断りました。メールアドレスの欄には、送った `taro@example.com` が残っています。

メールアドレスを `hanako@example.com` に戻し、今度は名前を `taro` にして「保存」を押します。赤い枠で `このユーザー名は既に使用されています。` が出ます。5 つ目のブロックが、taro という名前の別の人を見つけて断りました。

名前を `はなこ`、メールアドレスを `Hanako@Example.com` にして、もう一度「保存」を押します。

![保存するとプロフィール画面へ移り、新しい名前が出る](./screenshots/day13/edit-profile-done.png)

プロフィール画面へ移り、緑の枠で「プロフィールを更新しました。」が出ます。名前は `はなこ` に変わりました。メールアドレスは小文字の `hanako@example.com` で保存されています。`edit_profile` の `.lower()` が小文字に直しました。自分のアドレスのままでも断られないのは、6 つ目のブロックの `User.id != current_user.id` のおかげです。

#### 確認ポイント

- 名前を 51 文字にすると、文字数の上限を知らせる赤い枠が出て保存されない
- `taro@example.com` に変えると赤い枠で断られ、入力した文字が残る
- 名前を `taro` に変えると、その名前は使われているという赤い枠の知らせが出る
- 名前を変えて保存すると `/profile` に移り、新しい名前が出る

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| 「保存」を押すと `Bad Request` と `The CSRF token is missing.` の画面になる | ファイルの 6 行目の `name="csrf_token"` の綴りが違うか、行が無い | `<input type="hidden" …>` の行を上のコードと 1 文字ずつ見比べる |
| 保存すると「名前とメールアドレスを入力してください。」が出て、何度やっても通らない | 入力欄の `name="name"` か `name="email"` の綴りが違う | `<input>` の `name` 属性を Step 1 の `request.form.get` の名前とそろえる |
| `jinja2.exceptions.UndefinedError: 'csrf_token' is undefined` | Day 12 の `csrf.init_app(app)` の行が `create_app` に無い | `app/__init__.py` の `create_app` の中に `csrf.init_app(app)` の 1 行があるかを確かめる。無ければ Day 12 の Step 3 の教材のブロックのとおりに足す |

### Step 5: パスワード変更画面を書く（16分）

パスワードを変える画面を作ります。入力欄は Day 11 の `PasswordChangeForm` の 3 つです。登録画面と同じく、フォームクラスの欄を `for` で並べます。

```jinja
{# filepath: app/templates/user/password_change.html #}
{% extends "base.html" %} {% block title %}パスワード変更{% endblock %}
{% block content %}
<div class="page">
  <h1 class="page-title mb-4">パスワード変更</h1>
  <form method="POST" action="{{ url_for('user.change_password') }}" class="form-card">
    {{ form.hidden_tag() }}
    {% for field in [form.current_password, form.new_password, form.new_password_confirm] %}
    <div class="mb-3">
      {{ field.label(class="form-label") }}
      {{ field(class="form-control") }}
      {% for error in field.errors %}
      <div class="text-danger small">{{ error }}</div>
      {% endfor %}
    </div>
    {% endfor %}
    {{ form.submit(class="btn btn-primary") }}
  </form>
</div>
{% endblock %}
```

`app/templates/user/password_change.html` を作って書きます。1 行目の `{# filepath: … #}` の行は打ちません。ファイルの名前はビュー関数の名前（`change_password`）と語の順が逆です。Step 1 の `render_template("user/password_change.html", …)` と同じ名前にします。

登録画面との違いは 2 か所です。

1 つ目は入力欄に `required=True` が無いことです。それでも画面の 3 つの入力欄には `required` が付きます。Day 11 で見たとおり、`DataRequired()` を付けた欄は WTForms が自分で `required` を書き出すからです。`Length(min=8)` を付けた新しいパスワードの欄には `minlength="8"`（8 文字より短いと送らせない印）も付きます。

登録画面の `required=True` は同じ印をもう一度頼む書き方です。書くか書かないかで、出る HTML は変わりません。次に自分でフォームの画面を書くときは、`required=True` を書かずにフォームクラスの決まりに任せてかまいません。

ブラウザが空の欄を止めても、アプリの `DataRequired()` は要ります。`required` はブラウザへのお願いで、ブラウザを通さずに POST を送る人には効かないからです。

2 つ目はボタンを `{{ form.submit(…) }}` で出していることです。`PasswordChangeForm` の `submit = SubmitField("パスワードを変更")` が `<input type="submit" value="パスワードを変更">` の HTML になります。`RegistrationForm` にも `submit = SubmitField("登録")` があるので、登録画面も同じ書き方にできます。登録画面は昨日の `login.html` に形をそろえて `<button>` を書きました。どちらも押すとフォームを送るボタンになり、動きは同じです。

#### 確認方法

プロフィール画面の「パスワードを変更」を押します。現在のパスワード・新しいパスワード・新しいパスワード（確認）の 3 つの欄と「パスワードを変更」のボタンが出ます。

現在のパスワードにわざと違う `himitsu999` を入れ、新しいパスワードを 2 つとも `aikotoba456` にして送ります。

![現在のパスワードが違うと断られる](./screenshots/day13/password-wrong.png)

赤い枠で「現在のパスワードが正しくありません。」が出ます。3 つの欄は決まり（空でない・8 文字以上・一致）を満たしているので `validate_on_submit()` は `True` でした。そのあと `check_password_hash` の結果が `False` になりました。入力した現在のパスワードが、表のハッシュに合わなかったからです。

現在のパスワードを `himitsu123` にして、もう一度送ります。

![パスワードを変えるとプロフィール画面へ移る](./screenshots/day13/password-done.png)

プロフィール画面へ移り、緑の枠で「パスワードを変更しました。」が出ます。これから hanako のパスワードは `aikotoba456` です。Step 6 で、古いパスワードでは入れないことを確かめます。

#### 確認ポイント

- 現在のパスワードが違うと「現在のパスワードが正しくありません。」が出る
- 正しく送ると `/profile` に移り、「パスワードを変更しました。」が出る

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `jinja2.exceptions.TemplateNotFound: user/password_change.html` | ファイルの名前を `change_password.html` にした | `password_change.html` に名前を変える |
| 送ると「パスワードが一致しません」が出る | 新しいパスワードと確認の欄に違う文字を打った | 2 つの欄に同じ文字を打ち直す |
| 送れずに、新しいパスワードの欄に「8 文字以上で指定してください」のような吹き出しが出る（文はブラウザによって違う） | 新しいパスワードが 8 文字より短い。欄の `minlength="8"` を見たブラウザが送るのを止めた | 8 文字以上のパスワードにする |

### Step 6: flask run で画面を開いて確かめる（10分）

今日の 5 つの画面を、ログアウトから順に通して開きます。ターミナルの記録で、どのリクエストが止められ、どれが通ったかを見ます。`flask run --debug` が止まっていたら起動します。

Step 5 のあと、hanako でログインしたままの状態から始めます。

1. `http://127.0.0.1:5000/logout` を開く
2. `http://127.0.0.1:5000/register` を開く
3. `http://127.0.0.1:5000/profile` を開く
4. 出たログイン画面で、`hanako@example.com` と古いパスワード `himitsu123` を送る
5. 同じ画面で、新しいパスワード `aikotoba456` を送る
6. `/profile/edit`・`/change_password` を順に開く

1 の `/logout` を開くと、ログイン画面に移り、水色の枠で「ログアウトしました。」が出ます。水色は `flash` の `"info"` です。

![ログアウトするとログイン画面に移る](./screenshots/day13/logout.png)

2 から 6 で出る画面は次のとおりです。

| 番号 | 出る画面 |
|------|----------|
| 2 | 見出し「登録」の画面 |
| 3 | ログアウトした後なので、Step 1 と同じくログイン画面へ回される。アドレス欄は `/login?next=%2Fprofile` |
| 4 | 赤い枠で「メールアドレスまたはパスワードが正しくありません。Invalid credentials.」が出て断られる |
| 5 | Step 3 で見た `next` のとおり `/profile` へ移り、見出し「プロフィール」の画面に「おかえりなさい、はなこさん！」が出る |
| 6 | 見出し「プロフィールの編集」と「パスワード変更」の画面 |

4 の知らせの後ろの `Invalid credentials.` は、同じ意味の英語の 1 文です。Day 12 の `login` の `flash` に、日本語の文と続けて書いてあります。


ターミナルには次の記録が出ます。

```text
127.0.0.1 - - [31/Oct/2026 06:43:28] "GET /logout HTTP/1.1" 302 -
127.0.0.1 - - [31/Oct/2026 06:43:28] "GET /login HTTP/1.1" 200 -
127.0.0.1 - - [31/Oct/2026 06:43:28] "GET /register HTTP/1.1" 200 -
127.0.0.1 - - [31/Oct/2026 06:43:29] "GET /profile HTTP/1.1" 302 -
127.0.0.1 - - [31/Oct/2026 06:43:29] "GET /login?next=/profile HTTP/1.1" 200 -
127.0.0.1 - - [31/Oct/2026 06:43:29] "POST /login?next=/profile HTTP/1.1" 200 -
127.0.0.1 - - [31/Oct/2026 06:43:29] "POST /login?next=/profile HTTP/1.1" 302 -
127.0.0.1 - - [31/Oct/2026 06:43:29] "GET /profile HTTP/1.1" 200 -
127.0.0.1 - - [31/Oct/2026 06:43:29] "GET /profile/edit HTTP/1.1" 200 -
127.0.0.1 - - [31/Oct/2026 06:43:29] "GET /change_password HTTP/1.1" 200 -
```

![5 つの画面を通して開いたときのターミナルの記録](./screenshots/day13/flask-run.png)

同じ `GET /profile` が 2 回あり、1 回目は `302`、2 回目は `200` です。違いはログインしているかどうかだけです。`@login_required` は URL ではなく「今ログインしているか」で通すかを決めます。

`POST /login` も 2 回あります。どちらの URL にも `?next=/profile` が付いています。ログイン画面のフォームが、アドレス欄の `next` を送り先に付けたからです。

| 回 | 送ったパスワード | 返事 | 起きたこと |
|----|------------------|------|------------|
| 1 回目 | 古い `himitsu123` | `200` | 断りの知らせを付けてログイン画面を出し直した |
| 2 回目 | 新しい `aikotoba456` | `302` | `next` の `/profile` へ移った |

結果が分かれたのは、Step 5 で表のハッシュが新しいパスワードのものに書き換わったからです。

時刻はあなたの画面と違います。確かめたら Ctrl+C で止めます。

#### 確認ポイント

- `/logout` の後に `/profile` を開くと `302` でログイン画面へ回される
- 古いパスワード `himitsu123` では入れず、`aikotoba456` で入れる
- ログインすると、3 で開こうとした `/profile` に移る
- ログインした後の `/profile`・`/profile/edit`・`/change_password` が `200` になる

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `Address already in use` | 別のターミナルで `flask run` が動いたままになっている | そのターミナルで Ctrl+C を押して止める |
| `/logout` を開くと「このページにアクセスするにはログインが必要です。」が出る | もうログアウトしていた | そのまま 2 から進める。`@login_required` が付いているので、ログインしていない人の `/logout` はログイン画面へ回される |
| 5 で「メールアドレスまたはパスワードが正しくありません。Invalid credentials.」が出る | Step 5 のパスワード変更が終わっていない | 古いパスワード `himitsu123` でログインし、Step 5 の確認方法をやり直す |

### Step 7: git add と git commit でこの Day の終わりを残す（3分）

今日の変更を記録します。先に `git status` で変わったファイルを見ます。

```text
git status
```

```text
On branch main
Changes not staged for commit:
  (use "git add <file>..." to update what will be committed)
  (use "git restore <file>..." to discard changes in working directory)
	modified:   app/routes/user.py

Untracked files:
  (use "git add <file>..." to include in what will be committed)
	app/templates/user/edit_profile.html
	app/templates/user/password_change.html
	app/templates/user/profile.html
	app/templates/user/register.html

no changes added to commit (use "git add" and/or "git commit -a")
```

`modified:` は前の記録から書き換えたファイル、`Untracked files:` は今日作った新しいファイルです。`instance/site.db` に入れた hanako と taro は出ません。配布の `.gitignore` が `instance/` を記録から外しているからです。

```mermaid
flowchart LR
    A["user.py（書き換え）<br>テンプレート 4 つ（新しい）"] -->|git add .| B["次の記録に入れるもの"]
    B -->|git commit| C["今日の記録"]
```

```text
git add .
git commit -m "ユーザー登録・ログアウト・プロフィールの画面を作る"
git log --oneline -1
```

```text
[main 1ef0615] ユーザー登録・ログアウト・プロフィールの画面を作る
 5 files changed, 177 insertions(+)
 create mode 100644 app/templates/user/edit_profile.html
 create mode 100644 app/templates/user/password_change.html
 create mode 100644 app/templates/user/profile.html
 create mode 100644 app/templates/user/register.html
1ef0615 ユーザー登録・ログアウト・プロフィールの画面を作る
```

`177 insertions(+)` は今日書いた 177 行です。空行も 1 行に数えるので、上の「写すコードが 152 行」より多くなります。先頭の 7 文字はあなたの画面では違う文字になります。

![git status から git log までの結果](./screenshots/day13/git-commit.png)

#### 確認ポイント

- `git log --oneline -1` に `ユーザー登録・ログアウト・プロフィールの画面を作る` が出る
- `git status` を打ち直すと `nothing to commit, working tree clean` が出る

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `5 files changed` ではなく `1 file changed` になる | `git add .` を打たずに `git commit -a -m …` で記録した（`-a` は前から記録にあるファイルの変更しか入れないので、新しいテンプレート 4 つが入らない）。またはテンプレートを `redmine-clone` のフォルダの外に作った | `git status` で 4 つのテンプレートが `Untracked files:` に出るかを見る。出ていれば `git add .` と `git commit -m "…"` を打つ。出ていなければ、フォルダの外に作ったファイルを `app/templates/user/` へ移してから同じ 2 つを打つ |
| `git status` の一覧に `instance/` が出る | 配布の `.gitignore` を書き換えたか消した | 配布の ZIP から `.gitignore` を `redmine-clone` の直下へ戻す |

## 今日手に入れたもの

ブラウザから自分でアカウントを作り、ログインし、ログアウトできるようになりました。ログインした人は自分のプロフィールを見て、名前とメールアドレスとパスワードを変えられます。

`@login_required` を付けた 4 つの URL は、ログインしていない人をログイン画面へ回します。回すときに付く `?next=` のおかげで、ログインした後は元の画面へ戻れます。名前とメールアドレスは、ほかの人と同じ値に変えると断られます。Day 17 から作るプロジェクトの画面も、ログインの要る画面には同じ `@login_required` の 1 行を `@…route` と `def` の間に置きます。

## 今日学んだ用語

| 用語 | 意味 |
|------|------|
| `@login_required` | ログインしていない人のリクエストを止めて `login_view` の画面へ回すデコレーター。`@…route` と `def` の間に置く |
| `next` | `@login_required` が回すときに付ける、元の行き先の URL。ログインの後、Day 12 の `login` がこのサイトの中のパスのときだけそこへ送る |
| `len(…)` | 文字列の文字の数（リストなら中身の数）を返す関数。`edit_profile` で名前とメールアドレスの長さを確かめる |
| `flash` | 知らせの文を次のリクエストまでセッションに預ける関数。2 つ目の引数が知らせの種類（`success`・`info`・`warning`・`error`） |
| `request.method` | 届いたリクエストが `"GET"` か `"POST"` かを表す文字 |
| `csrf_token()` | CSRF の合言葉の文字を返す、テンプレートで使える関数。フォームクラスを使わない画面で `<input type="hidden">` に入れる |
| 条件式 | `A if 条件 else B` の形で 1 行に書く if。条件が `True` なら A、`False` なら B |
| フィルター | `値\|length` のように `\|` で値に手を加える Jinja の書き方 |
| `strftime` | 日時を `'%Y-%m-%d'` などの決まった形の文字にするメソッド |

## 理解チェック

今日書いたコードと出た結果を思い出しながら答えてみてください。答えは各問のすぐ下にあります。

**Q1. `@login_required` を `@user_bp.route("/profile")` の上の行に書くと、ログインしていない人が `/profile` を開いたときに何が起きますか。**

A. 見張りが効かず、`profile` がそのまま動きます。デコレーターは `def` に近い行から効くので、URL に登録されるのは見張りの無い `profile` です。ログインしていない人の `current_user` には `created_at` が無く、テンプレートでエラーになります。

**Q2. `edit_profile` の重複チェックで、`User.id != current_user.id` を消すと何が困りますか。**

A. メールアドレスを変えずに名前だけ保存しようとしても、自分が「同じメールアドレスの人」として見つかり、`このメールアドレスは既に使用されています。` で断られます。

**Q3. 登録に成功したとき、登録の画面をそのまま返さずに `redirect` でログイン画面へ移らせるのはなぜですか。**

A. POST の結果の画面で再読み込みを押すと、同じ POST がもう一度送られて、同じ人をもう一度登録しようとするからです。別の画面へ移らせると、再読み込みはその画面の GET になります。

## 次回予告

今日の画面は、どれもアドレス欄に URL を打って開きました。明日はナビに「登録」「ログアウト」とログインした人の名前のリンクを足して、クリックで行き来できるようにします。

ナビの中身はログインしているかどうかで変わります。Day 10 で作った `{% if current_user.is_authenticated %}` の枠に、今日の URL を入れていきます。

---

## 次に読むもの

- 前の日: [Day 12](./day12_ログインと本番のPostgreSQLのURL.md)
- 次の日: [Day 14](./day14_ナビの仕上げ・Projectモデル・gunicorn.md)
- 最初の日: [Day 1](./day01_ターミナルを開きPythonを入れて値と変数を試す.md)

<!-- textlint-disable ja-technical-writing/ja-no-mixed-period, ja-technical-writing/no-doubled-conjunction, ja-technical-writing/no-exclamation-question-mark -->

---

## 奥付

| | |
|---|---|
| タイトル | Day 13: ユーザー登録・ログアウト・プロフィール |
| 著者 | 磯貝光佑 |
| 版 | 第1版（2026年10月31日） |

© 2026 磯貝光佑

本書は購入者個人の利用に限ります。本書に掲載されたコードの写経、および自分のプロジェクトへの転用・改変は自由です。本書（PDF・Markdown）および付属コードの再配布・転売・第三者との共有は、形態を問わず禁止します。

<!-- textlint-enable ja-technical-writing/ja-no-mixed-period, ja-technical-writing/no-doubled-conjunction, ja-technical-writing/no-exclamation-question-mark -->
