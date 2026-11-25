# Day 10: パスワードのハッシュと LoginManager

Day 9 では `flask shell` からユーザーを表に入れました。そのとき `password_hash` の列には仮の値 `"dummy"` を入れました。このままではログインの画面を作っても役に立ちません。入力されたパスワードが正しいかを確かめる手段が無いからです。

今日はログインに要る下ごしらえを 2 つします。パスワードを元に戻せない文字（ハッシュ）に変えて保存すること。ログインした人を次の画面でも覚えておくこと。ログインの画面そのものは Day 12 で作ります。

## 今日のゴール

Day 10 を終えると `User` がパスワードをハッシュに変えて持てるようになります。`flask shell` で「taro としてログインした状態」を作り、ログイン中の人を `current_user` で取り出せるようにもなります。

![flask shell でログインした状態を作った結果](./screenshots/day10/goal-login.png)

- [ ] `User` に `set_password` と `check_password` を足し、`flask shell` でハッシュを見る
- [ ] `app/__init__.py` に `LoginManager` と `load_user` を足し、`flask shell` でログインとログアウトを試す
- [ ] `base.html` のナビに、ログイン中かどうかで中身を変える枠を足す
- [ ] `flask run --debug` で起動し、トップページとページのソースを確かめる
- [ ] 3 つのファイルを commit にする

## なぜこれをやるのか

ブラウザはページを開くたびにリクエストを 1 回送り、アプリはレスポンスを 1 回返します。Day 3 で見た流れです。アプリは前のリクエストを覚えていません。ログイン画面で相手が taro だと確かめた場合を考えます。アプリは次にタスクの一覧を開いたリクエストが誰から来たのかを知りません。

そこでアプリはログインに成功した人のブラウザに「この人は 1 番のユーザー」と書いた Cookie（ブラウザがサイトごとに預かる小さなデータ）を渡します。ブラウザは次から同じサイトへのリクエストに毎回その Cookie を付けて送ります。アプリは Cookie の番号を見て、表から 1 番のユーザーを取り出します。

```mermaid
sequenceDiagram
    participant B as ブラウザ
    participant A as アプリ
    participant D as user の表
    B->>A: ログイン画面で taro とパスワードを送る
    A->>D: taro の行を取り出し、パスワードを確かめる
    A-->>B: レスポンスと一緒に Cookie「ユーザー 1 番」を渡す
    B->>A: タスクの一覧を開く（Cookie を付けて送る）
    A->>D: Cookie の 1 番で行を取り出す
    A-->>B: taro のタスクの一覧を返す
```

パスワードの保存にも問題があります。`password_hash` の列にパスワードをそのまま入れたとします。`instance/site.db` のファイルを見た人は全員のパスワードを読めてしまいます。同じパスワードを別のサイトでも使う人は多くいます。そのため被害はこのアプリの外にも広がります。そこで表へ入れるのは元へ戻せない文字（ハッシュ）だけにします。

### 新しく学ぶ概念

| 概念 | 読み方 | 役割 | 例え |
|------|--------|------|------|
| Cookie とセッション | クッキー・セッション | セッションはリクエストをまたいで覚えておく値の入れ物。Flask はセッションを署名付きの Cookie に入れてブラウザに預ける | 先生の印鑑を押した外出許可証。生徒が持ち歩いて見せるたびに、先生は印鑑が本物かを確かめる |
| パスワードのハッシュ | ハッシュ | パスワードから作る、元に戻せない文字。照合は同じ作り方で作り直して比べる | ミキサーにかけたジュース。ジュースから果物には戻せない。毎回ちがう隠し味（ソルト）を混ぜる。隠し味の名前はラベルに書いておく。同じ果物とラベルの隠し味でかけ直せば同じ味になる |
| Flask-Login | フラスク・ログイン | Cookie の番号から `User` を取り出し、ログイン中の人を `current_user` として渡す部品 | 学校の受付。入館証の番号で名簿を引き、誰が来たかを教室に伝える |

Day 9 の `db.session` も「セッション」と呼びました。名前は同じでも別の物です。`db.session` は表への変更をためておくかごで、アプリの中だけにあります。今日のセッションはブラウザごとの覚え書きで、Cookie に入ってブラウザとアプリの間を行き来します。

## 実装ステップ一覧

| ステップ | 作業内容 | 所要時間 |
|---------|---------|---------|
| Step 1 | パスワードのメソッドを足す | 10分 |
| Step 2 | LoginManager を設定する | 16分 |
| Step 3 | ナビにログイン状態の枠を足す | 9分 |
| Step 4 | flask run で画面を開いて確かめる | 10分 |
| Step 5 | git add と git commit でこの Day の終わりを残す | 3分 |

**合計時間**: 約 48 分です。

表の分は手を動かす時間です。今日は Cookie とセッションの中身を `flask shell` で見る時間が長くなります。エラーを直す時間と合わせて 40 分ほどを足してください。全部で約 88 分です。

### Step 1: パスワードのメソッドを足す（10分）

パスワードをハッシュにして保存するメソッドと、入力されたパスワードが正しいかを確かめるメソッドを `User` に足します。Flask と一緒に入っている Werkzeug（ヴェルクツォイク。Flask の土台になっている部品）にはハッシュを作る関数があります。自分で作らずにこれを使います。

#### import に 1 行足す

```python
# filepath: app/models/user.py
# ◆ import に追加
from sqlalchemy.orm import Mapped, mapped_column, relationship
from werkzeug.security import check_password_hash, generate_password_hash

from app import Base, db
```

`# ◆ import に追加` は Day 5 から使っている印です。`from sqlalchemy.orm` の行と `from app import Base, db` の行は今あるファイルの行で、足す場所の目印です。`from sqlalchemy.orm` の行のすぐ下に `from werkzeug.security` の 1 行を足します。その下の空行は今のまま残します。

`werkzeug.security` から 2 つの関数を読み込みます。`generate_password_hash` はパスワードからハッシュを作る関数です。`check_password_hash` はハッシュとパスワードが合うかを確かめる関数です。

#### User に 2 つのメソッドを足す

```python
# filepath: app/models/user.py
# ◆ User.updated_at の後に追加
    def set_password(self, password: str) -> None:
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)
```

`# ◆ User.updated_at の後に追加` は今日初めて出る印です。「`User` クラスの中の `updated_at` の行の下に足す」という意味です。`updated_at` の列は 3 行に分けて書いてあります。その最後の `)` の行の下に足します。足す 2 つのメソッドの上と下は空行を 1 行ずつにします。下にある `def __repr__` との間も空行 1 行です。

足し終わると `User` の中は次の順に並びます。

```mermaid
flowchart TB
    A["列の行（id から updated_at まで）"] --> B["def set_password（今足した）"]
    B --> C["def check_password（今足した）"]
    C --> D["def __repr__（Day 8 から）"]
```

`set_password` はパスワードを受け取り、ハッシュに変えて `password_hash` の列に入れます。`-> None` は「何も返さない」という型ヒントです。`check_password` は入力されたパスワードを受け取り、合っていれば `True`、違えば `False` を返します。

`check_password_hash(self.password_hash, password)` の引数の順番に気をつけてください。1 つ目が表に入っているハッシュ、2 つ目が入力されたパスワードです。逆にするとエラーは出ず、正しいパスワードでも `False` が返ります。

パスワードの照合は「ハッシュを元に戻して比べる」のではありません。入力されたパスワードから同じ作り方でハッシュを作り直し、表のハッシュと比べます。だからハッシュは元に戻せなくても照合に使えます。

#### flask shell でハッシュを見る

`redmine-clone` の中で `poetry run flask shell` を打ち、`>>>` の後ろを 1 行ずつ打ちます。この Step では表へ書き込まずに試します。だから `add` と `commit` は打ちません。

```text
>>> taro = User(name="taro", email="taro@example.com")
>>> taro.set_password("himitsu123")
>>> taro.password_hash
'scrypt:32768:8:1$RxI6Q3kzzNlkODrv$b303a2a983f7cc7091923ca28cdab0f35e50e9ec889e7e02cdeca7900278242abdf1412c9a30d06708256a9882980742ec5236e9c93bbd3960f20f06f7b4622b'
>>> taro.check_password("himitsu123")
True
>>> taro.check_password("himitsu124")
False
>>> hanako = User(name="hanako", email="hanako@example.com")
>>> hanako.set_password("himitsu123")
>>> hanako.password_hash
'scrypt:32768:8:1$5XLjntXGccHd7nci$91c03cce72ba4de5fa58427d929d0a69b59e0b15e41c469b8bd24c681ed941b60b305acb43f736818b09dc13c9b4ff91ca3351bfe4a3fb949e34bc7b4cae189e'
>>> taro.password_hash == hanako.password_hash
False
>>> hanako.check_password("himitsu123")
True
```

![flask shell でパスワードのハッシュを作って確かめた結果](./screenshots/day10/shell-password.png)

`taro.password_hash` には `himitsu123` の文字がどこにもありません。長さは 162 文字で、Day 8 でこの列を 255 文字までにしたのはこの長さのためです。`$` で 3 つに区切られています。

| 区切り | 中身 |
|--------|------|
| `scrypt:32768:8:1` | ハッシュの作り方の名前（scrypt）と計算の重さの設定 |
| `RxI6Q3kzzNlkODrv` | ソルト（ハッシュを作るたびに混ぜる、でたらめな文字） |
| 残りの長い文字 | パスワードとソルトから計算した結果 |

taro と hanako は同じ `himitsu123` なのに、ハッシュは違う文字になりました。混ぜたソルトが違うからです。表を盗み見た人は 2 人が同じパスワードだということにも気づけません。`check_password` はハッシュの中のソルトを取り出し、同じソルトで作り直して比べます。だから hanako も `True` になります。

ハッシュとソルトの文字は打つたびに変わります。あなたの画面と違っていて構いません。確かめたら `exit()` で閉じます。

#### 確認ポイント

- `taro.password_hash` が `scrypt:` で始まる長い文字を返し、`himitsu123` を含まない
- `taro.check_password("himitsu123")` が `True`、`taro.check_password("himitsu124")` が `False` を返す

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `ImportError: cannot import name '…' from 'werkzeug.security'` で始まる文。`'…'` の所には打った名前が出る（例: `'generate_pasword_hash'`） | 関数の名前の綴りが違う | `from werkzeug.security` の行を上のコードと 1 文字ずつ見比べる |
| `IndentationError: unindent does not match any outer indentation level` | `def set_password` と `def check_password` の行だけを行頭に寄せ、中の行は空白 8 つのまま残した。エラーはその下の `def __repr__` の行で報告される | `def` の 2 行を空白 4 つ下げ、中の行を空白 8 つにそろえる |
| `AttributeError: 'User' object has no attribute 'set_password'` | 2 つのメソッドをまるごと行頭に寄せて `User` の外に書いた | `def set_password` と `def check_password` の行を空白 4 つ下げ、中の行を空白 8 つにする |
| `NameError: name 'generate_password_hash' is not defined` | `from werkzeug.security` の行を足していない | import のブロックのとおりに 1 行足し、`flask shell` を開き直す |
| エラーは出ないのに正しいパスワードでも `False` になる | `check_password_hash` の引数の順番が逆 | `check_password_hash(self.password_hash, password)` の順に直す |

### Step 2: LoginManager を設定する（16分）

Flask-Login の `LoginManager`（ログインの設定とログイン中の人を探す手順をまとめて持つクラス）からオブジェクトを作ってアプリにつなぎ、Cookie の番号から `User` を取り出す関数を登録します。Flask-Login は Day 3 の `poetry install` で入っています。

`app/__init__.py` に足すコードは 4 つのブロックに分けて載せます。上から順に足してください。

#### import と login_manager を書く

```python
# filepath: app/__init__.py
# ◆ import に追加
from flask import Flask, current_app
from flask_login import LoginManager
from flask_migrate import Migrate
```

`from flask import` の行と `from flask_migrate` の行の間に `from flask_login import LoginManager` の 1 行を足します。次のブロックでこの `LoginManager` から `login_manager` を作るために読み込みます。

```python
# filepath: app/__init__.py
# ◆ db の後に追加
login_manager: LoginManager = LoginManager()
login_manager.login_view = "user.login"
login_manager.login_message = "このページにアクセスするにはログインが必要です。"
login_manager.login_message_category = "warning"
```

`# ◆ db の後に追加` は Day 8 で使った印です。`db: SQLAlchemy = …` の行のすぐ下、`# render_as_batch:` のコメントの上に 4 行を足します。空行は入れません。Day 8 で読んだコメント「データベースとログインマネージャーの初期化」の、ログインマネージャーがこの 4 行です。

`login_manager` を `create_app` の外に置く理由は `db` と同じです。`login_manager` のオブジェクトを先に作っておき、アプリとは `create_app` の中でつなぎます。

残りの 3 行はログインしていない人がログインの要るページを開いたときの動きを決めます。

| 行 | 決めること |
|----|-----------|
| `login_view = "user.login"` | 移動させる先のログイン画面。`"Blueprint の名前.関数の名前"` のエンドポイントで書く |
| `login_message = "…"` | ログイン画面の上に 1 回だけ出す知らせの文 |
| `login_message_category = "warning"` | 知らせの種類。`base.html` は `alert-warning`（黄色の枠）で表示する |

`user.login` のエンドポイントはまだありません。ログイン画面は Day 12 で、ログインの要るページは Day 13 で作ります。それまでこの 3 行が使われる場面は来ません。だから今はエラーになりません。知らせを出す場所は Day 7 で読んだ `base.html` の `get_flashed_messages` の行です。

#### create_app でアプリにつなぐ

```python
# filepath: app/__init__.py
# ◆ create_app を置き換え
    # ...
    db.init_app(app)
    login_manager.init_app(app)
    migrate.init_app(app, db)
    # ...
```

`db.init_app(app)` の行と `migrate.init_app(app, db)` の行の間に `login_manager.init_app(app)` の 1 行を足します。前後の `# ...` はそれより上と下の行を今のまま残すという意味です。

`login_manager.init_app(app)` はアプリと `login_manager` をつなぐ行です。アプリに `app.login_manager` という名前で `login_manager` を持たせます。テンプレートの中で `current_user` という名前を使えるようにもします。Step 3 の `base.html` はこれが無いと表示できません。セッションの番号を読むのはこの行ではありません。Flask-Login がセッションを読むのはビュー関数やテンプレートが初めて `current_user` を使ったときです。

#### load_user を書く

```python
# filepath: app/__init__.py
# ◆ create_app の後に追加
# ユーザーローダーの設定
@login_manager.user_loader
def load_user(user_id):
    from app.models.user import User

    try:
        return db.session.get(User, int(user_id))
    except (ValueError, TypeError) as e:
        # ユーザーIDが不正な形式の場合
        current_app.logger.warning(f"Invalid user_id format: {user_id}, error: {e}")
        return None
    except Exception as e:
        # その他のデータベースエラーなど
        current_app.logger.error(f"Error loading user {user_id}: {e}")
        return None
```

`# ◆ create_app の後に追加` は「`create_app` の最後の `return app` の下に足す」という印です。`return app` と `# ユーザーローダーの設定` の間は空行を 2 行にします。`load_user` は `create_app` の外の関数です。だから `def` の行は行頭から書きます。

`@login_manager.user_loader` はデコレーター（Day 6 の `@main_bp.route("/")` と同じ、関数に役目を付け足す行）です。「Cookie に入っていた番号から `User` を取り出すときには下の `load_user` を呼ぶ」と `login_manager` に書き留めます。

```mermaid
sequenceDiagram
    participant B as ブラウザ
    participant L as Flask-Login
    participant U as load_user
    participant D as user の表
    B->>L: Cookie「_user_id は '1'」を付けてリクエスト
    L->>U: load_user("1") を呼ぶ
    U->>D: db.session.get(User, 1)
    D-->>U: taro の行
    U-->>L: User('taro', …)
    Note over L: これが current_user になる
```

`load_user` の中身を上から読みます。

| 行 | 理由 |
|----|------|
| `from app.models.user import User` を関数の中に書く | `user.py` は `from app import Base, db` で `app/__init__.py` を読む。先頭の import の並びに書けば Day 9 の `from app import models` と同じく読み込みの順番でエラーになる |
| `int(user_id)` | Cookie の中の番号は `'1'` のような文字で届く。表の `id` は整数なので `int` で直す |
| `except (ValueError, TypeError)` | `'abc'` のように整数に直せない文字が届くと `int` は `ValueError` を起こす。`int(None)` のように文字でも数でもない値が届くと `TypeError` を起こす。どちらも受け止めてログに残し `None` を返す |
| `except Exception` | データベースが読めないときのような別の例外をまとめて受け止める。Python は `except` を上から順に調べて最初に合った 1 つだけを動かす。`Exception` はほぼ全部の例外に合うので最後に置く。先に置くと上の `except` まで届かない |

`except Exception` の上のコメントは、この `except` がどんなエラーを受け取るかを書いた説明です。コメントなので動きには関係しません。

`None` を返すと Flask-Login は「ログインしていない人」として扱います。書き換えられた Cookie やデータベースの不調でアプリが 500 の画面を出すより、ログイン画面へ回すほうが利用者は困りません。記録を残す `current_app.logger` は、今動いているアプリの記録係です。Day 7 で見た `app.logger` と同じ物です。何が起きたかを記録してから `None` を返します。

#### flask shell でログインとログアウトを試す

ログイン画面はまだありません。そこで `flask shell` の中で「ブラウザから `/` を開いたときと同じ状態」を作って試します。作るのは `app.test_request_context("/")` で、`push()` でその状態に入り、`pop()` で出ます。

今度は Step 1 と違って taro を `add` と `commit` で表に入れます。`login_user` は taro の `get_id()` の番号をセッションに入れます。その番号は `commit` で表へ書き込んだときに `id` の列へ付くものです。後で試す `load_user` も表から taro を読みます。表に無い taro ではどちらも試せません。

`flask shell` を開き直し、1 行ずつ打ちます。

```text
>>> from flask import session
>>> from flask_login import current_user, login_user, logout_user
>>> taro = User(name="taro", email="taro@example.com")
>>> taro.set_password("himitsu123")
>>> db.session.add(taro)
>>> db.session.commit()
>>> ctx = app.test_request_context("/")
>>> ctx.push()
>>> current_user
<flask_login.mixins.AnonymousUserMixin object at 0x7ff8547d6a50>
>>> current_user.is_authenticated
False
>>> login_user(taro)
True
>>> session["_user_id"]
'1'
>>> current_user
User('taro', 'taro@example.com')
>>> current_user.is_authenticated
True
>>> logout_user()
True
>>> current_user.is_authenticated
False
>>> ctx.pop()
```

| 打った行 | 起きたこと |
|---------|-----------|
| 最初の `current_user` | まだ誰もログインしていない。`AnonymousUserMixin`（ログインしていない人を表す値）が入っている |
| `login_user(taro)` | taro をログインさせる。`True` は成功の印 |
| `session["_user_id"]` | セッションに taro の番号 `'1'` が文字で入った。これが Cookie に入る値 |
| 2 回目の `current_user` | taro になった |
| `logout_user()` | セッションから番号を消す。`current_user` はログインしていない人に戻る |

`0x7ff8547d6a50` の部分はあなたの画面と違っていて構いません。taro の番号は `'1'` になります。Day 9 の終わりで表は空になっています。空の表へ入れた行の番号を SQLite は 1 から振ります。`'1'` 以外が出たときは下の `load_user("1")` の `1` をその番号に変えて打ちます。

taro の値もログインしていない人の値も `is_authenticated`（ログイン済みか）を持っています。taro の `is_authenticated` は `User` の親の `UserMixin` から受け継ぎました。`UserMixin` は Day 8 で `class User(UserMixin, Base):` と書いた親クラスです。Flask-Login が `User` に求める 4 つを用意します。

| UserMixin が用意するもの | 意味 |
|--------------------------|------|
| `is_authenticated` | ログイン済みか。`is_active` が `True` なら `True` |
| `is_active` | 使える人か。`User` は同じ名前の列を持つ。だから表の `is_active` の列の値が使われる |
| `is_anonymous` | ログインしていない人か。`User` では常に `False` |
| `get_id()` | セッションに入れる番号を返す。`id` の列の値を文字にしたもの |

表の `is_active` を `False` にした人は `login_user` が `False` を返し、ログインできません。管理者が利用者を止める機能はこの列を書き換えれば作れます。

同じ `flask shell` で続けて `load_user` を直接呼びます。最後に taro を消して、表を空に戻します。

```text
>>> from app import load_user
>>> load_user("1")
User('taro', 'taro@example.com')
>>> print(load_user("99"))
None
>>> print(load_user("abc"))
[2026-10-31 06:25:27,821] WARNING in __init__: Invalid user_id format: abc, error: invalid literal for int() with base 10: 'abc'
None
>>> db.session.delete(taro)
>>> db.session.commit()
```

![flask shell で login_user と load_user を試した結果](./screenshots/day10/shell-login.png)

`"99"` は表に無い番号なので `db.session.get` が `None` を返しました。`"abc"` は `int` で例外になり、`except (ValueError, TypeError)` に入りました。`WARNING` の行がログの記録です。どちらの場合も、アプリは止まらずに「ログインしていない人」として先へ進めます。

#### Cookie の中身と署名を見る

セッションは Cookie に入ってブラウザに預けられます。ブラウザに預けた物は持ち主が書き換えられます。`_user_id` を `'1'` から `'2'` に書き換えれば別の人になれそうです。Flask がそれをどう防ぐかを、同じ `flask shell` で見ます。

```text
>>> signer = app.session_interface.get_signing_serializer(app)
>>> cookie = signer.dumps({"_user_id": "1"})
>>> cookie
'eyJfdXNlcl9pZCI6IjEifQ.auWKWg.wLpyId-D2CFhPoqNVfOwMeI9fuM'
>>> import base64
>>> base64.urlsafe_b64decode(cookie.split(".")[0] + "==")
b'{"_user_id":"1"}'
>>> signer.loads(cookie)
{'_user_id': '1'}
```

`signer` は Flask が Cookie を作るときと読むときに使う道具です。`dumps` はセッションの中身から Cookie の文字を作り、`loads` は Cookie の文字から中身を取り出します。

Cookie の文字は `.` で 3 つに区切られています。1 つ目は中身を Base64（文字を英数字と一部の記号だけの形に置き換える決まった変換）にしたもの、2 つ目は作った時刻、3 つ目が署名です。`base64.urlsafe_b64decode` で 1 つ目を戻すと `{"_user_id":"1"}` が読めました。中身は誰でも読めます。だからセッションにパスワードのような秘密は入れません。

`urlsafe_b64decode` へ渡す前に、1 つ目の区切りの後ろへ `==` を足しました。Base64 の文字は 4 文字ずつで 1 組になる決まりで、足りない分は `=` で埋めます。Cookie の 1 つ目の区切りは 22 文字で、Cookie を短くするために `=` を省いてあります。`==` を足さずに戻そうとすると `binascii.Error: Incorrect padding`（埋める文字が合わない）のエラーになります。

続けて、1 つ目の区切りの `"1"` に当たる部分を `"2"` に書き換えた Cookie を作り、読ませます。Base64 は元の 3 文字を 4 文字に置き換えます。`{"_user_id":` はちょうど 12 文字（3 文字の組が 4 つ）なので、その次の `"1"` の 3 文字が 4 文字の `IjEi` になります。`"2"` の 3 文字は `IjIi` です。`IjEi` を `IjIi` に変えれば、中身の `"1"` が `"2"` に変わります。対応は `base64.urlsafe_b64encode(b'"1"')` を打てば `b'IjEi'` が出ることでも確かめられます。


```text
>>> forged = cookie.replace("IjEi", "IjIi")
>>> forged
'eyJfdXNlcl9pZCI6IjIifQ.auWKWg.wLpyId-D2CFhPoqNVfOwMeI9fuM'
>>> signer.loads(forged)
Traceback (most recent call last):
  File "<console>", line 1, in <module>
  File "/Users/taro/projects/redmine-clone/.venv/lib/python3.14/site-packages/itsdangerous/timed.py", line 220, in loads
    raise t.cast(BadSignature, last_exception)
  File "/Users/taro/projects/redmine-clone/.venv/lib/python3.14/site-packages/itsdangerous/timed.py", line 204, in loads
    base64d, timestamp = signer.unsign(
                         ~~~~~~~~~~~~~^
        s, max_age=max_age, return_timestamp=True
        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    )
    ^
  File "/Users/taro/projects/redmine-clone/.venv/lib/python3.14/site-packages/itsdangerous/timed.py", line 130, in unsign
    raise BadTimeSignature(str(sig_error), payload=value, date_signed=ts_dt)
itsdangerous.exc.BadTimeSignature: Signature b'wLpyId-D2CFhPoqNVfOwMeI9fuM' does not match
```

![flask shell で Cookie の署名を確かめた結果](./screenshots/day10/shell-cookie.png)

途中の行の `itsdangerous` は、Flask が Cookie の署名で使っている部品の名前です。Day 3 の `poetry install` で Flask と一緒に入りました。最後の行は「署名が合わない」という例外です。署名は中身と `SECRET_KEY` から計算した文字です。中身を書き換えると計算し直した署名が 3 つ目の文字と合わなくなり、`loads` は中身を渡しません。正しい署名を作り直すには `SECRET_KEY` が要ります。Day 5 で `SECRET_KEY` を `.env` に書いて Git の記録から外したのは、この鍵を誰にも渡さないためです。

本物のアプリは署名の合わない Cookie で例外を出しません。セッションを空として扱います。書き換えた人はログインしていない人になります。

Cookie の文字の 2 つ目と 3 つ目は作るたびに変わります。traceback の `File` の行のパスは macOS で採ったものです。Windows では `C:\Users\taro\projects\redmine-clone\.venv\Lib\site-packages\itsdangerous\timed.py` のような形になります。どちらもあなたの画面と違っていて構いません。確かめたら `exit()` で閉じます。

#### 確認ポイント

- `login_user(taro)` が `True` を返し、その後の `current_user` が `User('taro', 'taro@example.com')` になる
- `logout_user()` の後の `current_user.is_authenticated` が `False` になる
- 書き換えた Cookie の `signer.loads(forged)` が `BadTimeSignature` で止まる

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `NameError: name 'LoginManager' is not defined` | `from flask_login import LoginManager` の行が無い | 1 つ目のブロックのとおりに import の行を足す |
| `AttributeError: 'Flask' object has no attribute 'login_manager'` | `login_manager.init_app(app)` の行が無い | 3 つ目のブロックのとおりに `create_app` の中に足す |
| `Exception: Missing user_loader or request_loader.` で始まる文 | `@login_manager.user_loader` の行が無いか、`load_user` を `create_app` の中に書いた | `load_user` の `def` を行頭に戻し、すぐ上に `@login_manager.user_loader` を書く |
| `AttributeError: 'NoneType' object has no attribute 'is_authenticated'` | `ctx.push()` を打つ前に `current_user.is_authenticated` を打った。その前の `current_user` も何も表示しない | `ctx = app.test_request_context("/")` と `ctx.push()` を打ってからやり直す |
| `RuntimeError: Working outside of request context.` で始まる文 | `ctx.push()` を打つ前か `ctx.pop()` の後に `login_user` を打った | `ctx.push()` を打ってから `login_user(taro)` を打ち直す |
| `sqlalchemy.exc.IntegrityError:` で始まり `UNIQUE constraint failed: user.name` を含む文 | 前に入れた taro が表に残っている | `db.session.rollback()` を打ち、`taro = db.session.execute(db.select(User).filter_by(name="taro")).scalar_one()` で取り出して続ける。`scalar_one()` は 1 件ならその `User` を返し、0 件ならエラーにする（`scalar_one_or_none()` は 0 件で `None`） |

### Step 3: ナビにログイン状態の枠を足す（9分）

`base.html` のナビの右側に、ログインしているかどうかで中身を切り替える枠を作ります。ログイン中ならログアウトのリンク、ログインしていなければログインのリンクを置く場所です。リンクはログイン画面を作る Day に入れます。今日は枠だけを作ります。

```jinja
{# filepath: app/templates/base.html #}
{# ◆ ファイルを書き換え（... の行は残す） #}
          {# ... #}
          <ul class="navbar-nav">
            {% if current_user.is_authenticated %}
            {% else %}
            {% endif %}
          </ul>
          {# ... #}
```

`{# ◆ ファイルを書き換え（... の行は残す） #}` は Day 7 の `# ◆ ファイルを書き換え（... の行は残す）` と同じ印です。`{# ... #}` も Day 7 の省略記号 `# ...` と同じ意味です。テンプレートの中では `#` で始まる行が画面にそのまま出てしまいます。そこで Jinja のコメント（`{#` と `#}` で囲んだ、画面に出ない書き込み）の形で書きます。どちらも打ちません。

`<ul class="navbar-nav">` の行とそのすぐ下の `</ul>` の行の間に 3 行を足します。足す 3 行の先頭の空白は `<ul` より 2 つ多い 12 個にします。上の `<ul class="navbar-nav me-auto">` には何も足しません。

`{% if %}`・`{% else %}`・`{% endif %}` は Day 7 で読んだ Jinja の書き方です。`current_user` は Step 2 の `login_manager.init_app(app)` がテンプレートに渡す名前で、ビュー関数から `render_template` に渡さなくても使えます。

```mermaid
flowchart TB
    A["base.html を表示する"] --> B{"current_user.is_authenticated"}
    B -->|True| C["if と else の間（後の Day でログアウトのリンク）"]
    B -->|False| D["else と endif の間（後の Day でログインのリンク）"]
```

`base.html` はどの画面も外枠に使います。ここの 1 か所の書き込みで全部の画面のナビがログイン状態で切り替わります。

#### 確認ポイント

- `<ul class="navbar-nav">` と `</ul>` の間に `{% if current_user.is_authenticated %}`・`{% else %}`・`{% endif %}` の 3 行が並んでいる
- `<ul class="navbar-nav me-auto">` の中は空のまま

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `jinja2.exceptions.UndefinedError: 'current_user' is undefined` | Step 2 の `login_manager.init_app(app)` が無い | Step 2 の 3 つ目のブロックを見直す |
| `jinja2.exceptions.TemplateSyntaxError: Unexpected end of template.` で始まる文 | `{% endif %}` の行が無い | `{% else %}` の下に `{% endif %}` を足す |
| `jinja2.exceptions.TemplateSyntaxError: unexpected '}'` | `%}` の `%` が抜けた | 3 行の最後がどれも `%}` になっているか見比べる |

### Step 4: flask run で画面を開いて確かめる（10分）

アプリを起動し、今日足した `current_user` を使う `base.html` でトップページが出ることを確かめます。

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
 * Debugger PIN: 140-812-069
```

Chrome か Edge で `http://127.0.0.1:5000/` を開きます。見出し `Redmine Clone` のトップページが出ます。ナビの右側は空で、見た目は昨日と同じです。

![今日の変更の後のトップページ](./screenshots/day10/top.png)

ターミナルには次の行が増えます。

```text
127.0.0.1 - - [31/Oct/2026 06:26:13] "GET / HTTP/1.1" 200 -
127.0.0.1 - - [31/Oct/2026 06:26:13] "GET /favicon.ico HTTP/1.1" 404 -
```

![flask run でトップページを開いた記録](./screenshots/day10/flask-run.png)

`favicon.ico` はブラウザのタブに出す小さな絵です。ブラウザが自分で取りに来ます。このアプリには無いので `404` になります。出ないこともあり、出ても困りません。

#### ページのソースを見る

見た目は変わりません。そこでブラウザが受け取った HTML を見て枠を確かめます。ページの上で右クリックし、「ページのソースを表示」を選びます。Windows は Ctrl+U、macOS は Option+Command+U でも開けます。

```text
        <div class="collapse navbar-collapse" id="navbarNav">
          <ul class="navbar-nav me-auto">
          </ul>
          <ul class="navbar-nav">
            
            
          </ul>
        </div>
```

![ページのソースのナビの部分](./screenshots/day10/source.png)

`<ul class="navbar-nav` で始まる行が 2 つあります。2 つ目の中には `{% if %}` の行がありません。空の行が 2 行あるだけです。

Jinja はアプリの中で `{% if %}` を実行し、選んだ側の中身だけを HTML にしてブラウザに送ります。今はログインしていないので `{% else %}` の側が選ばれました。その中身はまだ何も無いので空の行だけが残りました。ブラウザには `current_user` も `{% if %}` も届きません。

```mermaid
sequenceDiagram
    participant B as ブラウザ
    participant F as Flask
    participant L as Flask-Login
    participant J as Jinja
    B->>F: GET /（Cookie にセッションは無い）
    F->>L: ログイン中の人は？
    L-->>F: ログインしていない人
    F->>J: base.html を表示する
    J->>J: is_authenticated は False なので else の側を選ぶ
    J-->>B: 空の ul を含む HTML
```

確かめたら Ctrl+C でアプリを止めます。

#### 確認ポイント

- `http://127.0.0.1:5000/` で見出し `Redmine Clone` のトップページが出る
- ページのソースに `<ul class="navbar-nav` で始まる行が 2 つあり、2 つ目の中に `{%` の文字が無い

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| ブラウザに `UndefinedError` の画面が出る | Step 2 の `login_manager.init_app(app)` が無い | Step 3 のよくあるエラーの表の 1 行目のとおりに直す |
| ページのソースに `{% if current_user.is_authenticated %}` がそのまま出る | `base.html` ではなく別のファイルに書いた | VS Code で `app/templates/base.html` を開き、Step 3 の 3 行がそこにあるか見る |
| `Address already in use` | 別のターミナルで `flask run` が動いたままになっている | そのターミナルで Ctrl+C を押して止める |

### Step 5: git add と git commit でこの Day の終わりを残す（3分）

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
	modified:   app/models/user.py
	modified:   app/templates/base.html

no changes added to commit (use "git add" and/or "git commit -a")
```

今日は新しいファイルを作っていません。だから 3 つとも `modified:` に並びます。

```mermaid
flowchart LR
    A["app/models/user.py<br>app/__init__.py<br>app/templates/base.html"] -->|git add .| B["次の記録に入れるもの"]
    B -->|git commit| C["今日の記録"]
```

```text
git add .
git commit -m "パスワードのハッシュと LoginManager を足す"
git log --oneline -1
```

```text
[main 13d46bb] パスワードのハッシュと LoginManager を足す
 3 files changed, 33 insertions(+)
13d46bb パスワードのハッシュと LoginManager を足す
```

`3 files changed` は 3 つのファイルを記録したという意味です。`33 insertions(+)` は足した行の数で、空行も数えます。先頭の 7 文字はあなたの画面では違う文字になります。

![git status から git log までの結果](./screenshots/day10/git-commit.png)

#### 確認ポイント

- `git log --oneline -1` に `パスワードのハッシュと LoginManager を足す` が出る
- `git status` を打ち直すと `nothing to commit, working tree clean` が出る

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `git log --oneline -1` に昨日のメッセージが出る | `git commit` の前に `git add .` を打たなかった | `git add .` を打ってから `git commit` を打ち直す |
| `3 files changed` ではなく `2 files changed` になる | どれか 1 つのファイルを保存していなかった | VS Code のタブに白い丸が付いたファイルを Ctrl+S（macOS は Command+S）で保存し、`git add .` と `git commit` を打ち直す |

## 今日手に入れたもの

`User` はパスワードをハッシュで持つようになりました。`set_password` で保存し、`check_password` で照合します。表を見られてもパスワードは読めません。

`login_manager` がアプリにつながり、セッションの番号から `load_user` で `User` を取り出せるようになりました。`login_user` と `logout_user` でログインの状態が切り替わり、`current_user` に今の人が入ることも確かめました。セッションを入れた Cookie は、`SECRET_KEY` から作った署名によって書き換えを見破ります。

## 今日学んだ用語

| 用語 | 意味 |
|------|------|
| ハッシュ | パスワードから作る元に戻せない文字。照合は作り直して比べる |
| ソルト | ハッシュを作るたびに混ぜるでたらめな文字。同じパスワードでも違うハッシュになる |
| Cookie | ブラウザがサイトごとに預かる小さなデータ。同じサイトへのリクエストに毎回付けて送られる |
| セッション | リクエストをまたいで覚えておく値の入れ物。Flask は署名付きの Cookie に入れる。`db.session` とは別の物 |
| 署名 | 中身と `SECRET_KEY` から計算した文字。中身を書き換えると合わなくなる |
| `LoginManager` | Flask-Login の本体。`init_app` でアプリにつなぐ |
| `user_loader` | セッションの番号から `User` を取り出す関数を登録するデコレーター |
| `current_user` | 今のリクエストのユーザー。ログインしていなければ `AnonymousUserMixin` |
| `UserMixin` | `is_authenticated`・`is_active`・`is_anonymous`・`get_id` を `User` に用意する親クラス |

## 理解チェック

今日書いたコードと出た結果を思い出しながら答えてみてください。答えは各問のすぐ下にあります。

**Q1. taro と hanako が同じパスワードなのに、`password_hash` が違う文字になったのはなぜですか。**

A. ハッシュを作るたびに違うソルトを混ぜるからです。`check_password` はハッシュの中に書かれたソルトで作り直して比べます。だから照合はできます。

**Q2. Cookie の中身は Base64 で戻せば誰でも読めました。それでも `_user_id` を書き換えて別の人になれないのはなぜですか。**

A. 3 つ目の署名が中身と `SECRET_KEY` から計算されているからです。中身を書き換えると署名が合わなくなり、アプリはそのセッションを使いません。`SECRET_KEY` を知らない人は正しい署名を作り直せません。

**Q3. アプリは `load_user` が `None` を返した人をどう扱いますか。**

A. ログインしていない人として扱います。`current_user.is_authenticated` は `False` になり、`base.html` は `{% else %}` の側を表示します。

## 次回予告

明日はログイン・ユーザー登録・パスワード変更の 3 つの画面で使うフォームを作ります。入力欄の決まりをクラスに書き、空の欄や短すぎるパスワードを断る仕組みを `flask shell` で試します。

今日の `login_user` と `check_password` は Day 12 のログイン画面でフォームとつながります。

---

## 次に読むもの

- 前の日: [Day 9](./day09_マイグレーションで表を作りユーザーを入れて取り出す.md)
- 次の日: [Day 11](./day11_ログイン・登録・パスワード変更のフォームクラスを作る.md)
- 最初の日: [Day 1](./day01_ターミナルを開きPythonを入れて値と変数を試す.md)

<!-- textlint-disable ja-technical-writing/ja-no-mixed-period, ja-technical-writing/no-doubled-conjunction, ja-technical-writing/no-exclamation-question-mark -->

---

## 奥付

| | |
|---|---|
| タイトル | Day 10: パスワードのハッシュと LoginManager |
| 著者 | 磯貝光佑 |
| 版 | 第1版（2026年10月31日） |

© 2026 磯貝光佑

本書は購入者個人の利用に限ります。本書に掲載されたコードの写経、および自分のプロジェクトへの転用・改変は自由です。本書（PDF・Markdown）および付属コードの再配布・転売・第三者との共有は、形態を問わず禁止します。

<!-- textlint-enable ja-technical-writing/ja-no-mixed-period, ja-technical-writing/no-doubled-conjunction, ja-technical-writing/no-exclamation-question-mark -->
