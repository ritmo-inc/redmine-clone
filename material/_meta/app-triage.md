# app/ と設定の仕分け表

Phase 3.5（`app/` を完成品として確定する）で全体を埋める。Phase 3 では mypy の設定の一本化だけを行ったので、その節だけを先に置く。

## mypy の設定（Phase 3 で実施）

| 対象 | 処置 | 根拠 |
|---|---|---|
| `pyproject.toml` の `[tool.mypy]` | 削除 | mypy は `mypy.ini` を `pyproject.toml` より先に探し（`mypy/defaults.py` の CONFIG_NAMES）、見つかった時点で他を読まない。`poetry run mypy -v .` の出力は `LOG:  Config File: /home/user/redmine-clone/mypy.ini`。`[tool.mypy]`（disallow_untyped_defs=true ほか）は一度も効いていなかった。削除しても挙動は変わらない |
| `mypy.ini` の `[mypy]` | 残す。`exclude` を追加 | `^build/`（reader-tree の `app/` 複製で "Duplicate module named app" になるのを防ぐ）、`^\.claude/`・`^scripts/curriculum-qa/`・`^scripts/loop-runner/`（移植元・上流の原形を保つ道具）、`^migrations/versions/`（生成物）、`^node_modules/`・`^\.venv/` |
| `[mypy-app.*.model]` | 削除 | `app/` に `.model` で終わるモジュールが無い（`app/models/` は複数形のパッケージ）。`find app -name '*.py'` から作ったモジュール一覧に該当なし |
| `[mypy-app.*.route]` | 削除 | 同上（`app/routes/` は複数形）。`warn_unused_configs = True`・`--no-incremental` で unused と報告された |
| `[mypy-app.__init__]` | 削除 | `app/__init__.py` のモジュール名は `app` で、`app.__init__` ではない。unused と報告された。意図は `app/__init__.py` の attr-defined / name-defined の緩和だったが、一度も効いていない。効かせるか（`[mypy-app]` にするか、型を直すか）は Phase 3.5 で `# type: ignore` を解消するときに決める |
| `[mypy-app.user.model]` | 削除 | `app/user/` が無い。unused と報告された |
| `[mypy-app.api.*]` | 削除 | `app/api/` が無い。unused と報告された |
| 残した節 | `[mypy-sqlalchemy.*]`・`[mypy-flask_sqlalchemy.*]`・`[mypy-flask_login.*]`・`[mypy-flask_migrate.*]`・`[mypy-flask_wtf.*]`・`[mypy-wtforms.*]`・`[mypy-app.routes.*]` | unused と報告されなかった |
| `warn_unused_configs` | 確認のあいだだけ True にし、False に戻した | プランの手順どおり（一時的に True にして実在を確かめる） |

型を厳しくするか（`disallow_untyped_defs` など）は、Phase 3.5 で `# type: ignore` を解消した後に、教材で教えられる範囲かどうかで判断し、この表に足す。

## Python と Poetry の版（Phase 3.5 で実施）

決定: **Python は `>=3.14,<3.15`**、**Poetry は 2.5.3**（実行環境は手元・CI・Render で同じ1版にする。lock は 2.5.1 で作り、2.5.3 で `poetry check --lock` を通す）。

| 対象 | 処置 | 理由 | Workdock との差 | 教材の Day | 量予算への影響 | 配布の区分 |
|---|---|---|---|---|---|---|
| `pyproject.toml` の `python` | `"3.11.11"` → `">=3.14,<3.15"` | python.org の Windows / macOS インストーラが今も出ているのは 3.14 と 3.15 だけ。3.11 は 3.11.9、3.12 は 3.12.10、3.13 は 3.13.17 でインストーラが止まり、3.11.11 はソースだけ。完全未経験者がインストーラで入れてパッチを上げていけるのは 3.14 | なし | Day1（インストール） | なし | 配布（Phase 3.7。検証済みの pyproject・lock を配り Day3 で poetry install だけを実行する） |
| `pyproject.toml` の `sqlalchemy` | `^2.0.28` → `>=2.0.55,<2.1` | 今の lock の 2.0.40 は 3.14 で `create_app()` が TypeError（`sqlalchemy/util/typing.py` の make_union_type。survey-prod-env の s1）。2.0.41 から 3.14 対応。2.1 は `postgresql://` の既定ドライバが psycopg に変わるので、2.0 系に留めてドライバは URL で明示する | なし | — | なし | 配布（同上） |
| `poetry.lock` | Poetry 2.5.1 で `poetry lock --regenerate` | `--regenerate` なしでは 2.0.40 と markupsafe 3.0.2（cp314 の wheel 無し）が残る。lock-version 2.1 は Render 既定の Poetry 2.1.3 でも `poetry check --lock` rc=0 | なし | — | なし | 配布 |
| `mypy.ini` の `python_version` | 3.11 → 3.14 | mypy 1.20.2 で ci-fast rc=0 | なし | — | なし | 配布（lint の設定は教材に載せないが、学習者の環境でも使うので scaffold に入れる。Phase 3.7） |
| `.github/workflows/ci.yml` | matrix を `"3.14"`、Poetry を `--version 2.5.1` で固定 | 公式インストーラ（install.python-poetry.org）は `--version` か環境変数 `POETRY_VERSION` を読む（スクリプトの :876,:922 を確認） | なし | — | なし | 除外 |
| `.tool-versions` | `python 3.14.6` / `poetry 2.5.1` | 手元で検証した版。Render の `PYTHON_VERSION`（パッチまで必須）を決めたら同じ値に合わせる | なし | — | なし | 除外 |
| `render.yaml` の `PYTHON_VERSION`・`POETRY_VERSION` | `3.11.11` → `3.14.6`、`POETRY_VERSION=2.5.1` を追加（C-PROD） | Render は `POETRY_VERSION` で版を変えられ、既定はサービスの作成日で 2.1.3 / 1.7.1 / 1.x と変わる。既存サービスの作成日は見えないので 2.5.1 を明示する。`PYTHON_VERSION` はパッチ版まで必須で「any released version from 3.7.3 onward」を受け付ける。手元で同じ版を再現できる 3.14 の最新が uv の 3.14.6 なのでこれにした（詳細は下の「render.yaml」節） | — | — | — | 除外 |
| `pyproject.toml` の black `target-version` | `py311` のまま | black 24.10.0 は py313 までしか知らない。py314 にするには black を 25 系以降へ上げる判断（整形結果が変わる）が要る | — | — | — | — |

根拠（取得日はすべて 2026-10-30）:
- https://devguide.python.org/versions/ 、https://www.python.org/api/v2/downloads/release_file/?release=<id>（版ごとのファイル一覧）、https://www.python.org/downloads/release/python-31318/
- https://render.com/docs/python-version 、https://render.com/docs/poetry-version
- https://github.com/python-poetry/poetry/blob/main/CHANGELOG.md （2.0.0 で `--no-dev` と `installer.modern-installation` を削除）、https://pypi.org/pypi/poetry/json （最新 2.5.1）
- https://docs.sqlalchemy.org/en/20/changelog/changelog_20.html （2.0.41 で 3.14 対応、2.0.44・2.0.47・2.0.55 で 3.14 関連の修正）
- 詳細と実測: scratchpad の `p35-research.md`・`p35/survey-prod-env.md`

## `app/__init__.py` の DATABASE_URL の処理（Phase 3.5 で実施。C-PROD 候補 commit `[C-PROD]`）

決定: ドライバは **`psycopg[binary]` 3.3.6（psycopg 3）** を main 依存に直接書く。URL は `normalize_database_url()` で次の規則にそろえる。

| 入力 | 結果 |
|---|---|
| 未設定（config にも環境変数にも無い） | `sqlite:///<app.instance_path>/site.db`（既定の `instance_path` は `<リポジトリ>/instance`） |
| `sqlite:///:memory:`・`sqlite://` | そのまま |
| `sqlite:////絶対パス` | そのまま |
| `sqlite:///相対パス` | プロジェクト直下を起点にした絶対パス（`.env.example` の `sqlite:///instance/site.db` は `<リポジトリ>/instance/site.db`。修正前と同じ） |
| `postgres://…`・`postgresql://…` | `postgresql+psycopg://…` |
| `postgresql+psycopg://…` | そのまま |
| `postgresql+psycopg2://…` など別のドライバ | 起動時に `ValueError`（入れていないドライバなので、通しても create_engine で落ちる） |
| それ以外のスキーム（`mysql://`、スキーム無し） | 起動時に `ValueError`。修正前は黙って SQLite に戻していたので、本番に Postgres の URL を渡しても SQLite で動き、デプロイのたびにデータが消える形の失敗になっていた（`git archive b7e597d` のコピーで `DATABASE_URL=postgresql://…` を渡すと engine が `sqlite:///…/instance/site.db` になることを確認） |

- エラー文にはスキームだけを出し、URL のパスワードは出さない。`://` が無い URL（`postgres:/u:pw@h/db`・`u:pw@h/db` など）や、`://` の前がスキームとして読めない形（`u:pw@h://db`）では、スキームとして切り出した文字列に URL 全体やパスワードが入るので、スキームの形（英字で始まり英数字と `+-.`）のときだけ文面に入れ、それ以外は「スキームを読み取れない形」とだけ書く（`test_unsupported_url_error_hides_password` の5形。最初の版は `://` が無い形でパスワードを出していた。Phase 3.5 の独立検証の指摘で直した）。
- URL を決める順: `config_object` の `SQLALCHEMY_DATABASE_URI` → 環境変数 `DATABASE_URL` → 既定の SQLite。config で渡した URL も同じ規則を通す（`config.Config` は `DATABASE_URL` をそのまま持つので、規則を1か所にするため）。修正前の `if app.testing:` 分岐は `config_object` を当てる前に評価されて常に偽だったので削除した。
- `instance/` の作成: `create_app(config_object=None, instance_path=None)` に引数を足し、`Flask(__name__, instance_path=...)` と `app.instance_path` に寄せた（テストは tmp_path を渡すので、作業ツリーの `instance/` に触れない）。`os.makedirs(app.instance_path, exist_ok=True)` は URL の種類にかかわらず毎回行う（Postgres のときも空の `instance/` ができるだけで害は無い）。`instance/` を作る経路はほかに2つある（`LogManager.setup_logging` の `instance/logs`。TESTING でも debug でもないとき。Flask-SQLAlchemy 自身の makedirs。相対パスの SQLite のときだけ）。そのためテストは debug=True（LogManager が動かない）でも `site.db` を作れることを見る。
- ドライバを psycopg 3 にした理由: (1) SQLAlchemy 2.0 は `postgresql://` の既定を psycopg2 とし、2.1 は psycopg に変えた。`+psycopg` を URL に明示すれば 2.0 でも 2.1 でも同じ挙動になる。(2) psycopg-binary 3.3.6 は cp314 の wheel が win_amd64・macOS arm64 / x86_64・manylinux x86_64 にそろっている（C コンパイラ無しで入る）。(3) SQLAlchemy の extras ではなく `psycopg = {extras = ["binary"], …}` と直接書くほうが、pyproject を読んだ学習者に何が入るかが見える。Render は `--only main` で入れるので dev group には置かない。

| 対象 | 処置 | 理由 | Workdock との差 | 教材の Day | 量予算への影響 | 配布の区分 |
|---|---|---|---|---|---|---|
| `app/__init__.py` の DB 設定ブロック | 実装（上の規則） | 上記 | なし | 設定を教える Day（Phase 3.6 で確定） | `normalize_database_url` が約25行増える。教材で全部を写経させるか、Postgres の分岐を配布に回すかは Phase 3.6 で決める | 写経 |
| `init_db.py` | seed 専用に書き直し（bad6865）→ 削除（render.yaml を直した C-PROD） | テーブルは `flask db upgrade` だけが作る。中身は `flask seed` と同じ `seed_test_data()` で二重になっていた。呼び元の render.yaml の build 6行目を消したので削除した（下の「ルート直下」表） | なし | — | — | 削除 |

根拠（取得日はすべて 2026-10-30）:
- https://docs.sqlalchemy.org/en/20/core/engines.html （「The PostgreSQL dialect uses psycopg2 as the default DBAPI.」）
- https://docs.sqlalchemy.org/en/20/dialects/postgresql.html （psycopg2 は `postgresql+psycopg2://`、psycopg 3 は `postgresql+psycopg://`）
- https://docs.sqlalchemy.org/en/20/changelog/changelog_14.html （1.4.0b1「Remove support for deprecated engine URLs of the form postgres://」#4643）
- https://docs.sqlalchemy.org/en/21/changelog/migration_21.html （「Default PostgreSQL driver changed to psycopg (psycopg 3)」）
- https://pypi.org/pypi/psycopg-binary/json 、https://pypi.org/project/psycopg-binary/#files （3.3.6 の cp314 wheel 4種）
- https://render.com/docs/blueprint-spec 、https://render.com/docs/postgresql-creating-connecting （Render の接続文字列は `postgresql://` と書かれている。実際の値は未観測なので、`postgres://` も受ける）

## テスト基盤（Phase 3.5 で実施）

| 対象 | 処置 | 理由 | Workdock との差 | 教材の Day | 量予算への影響 | 配布の区分 |
|---|---|---|---|---|---|---|
| `tests/conftest.py` | テスト用設定（memory DB）と `instance_path=tmp_path` を `create_app()` に渡し、`db.create_all()` の前に `assert str(db.engine.url) == "sqlite:///:memory:"`。`clean_database`（例外を握りつぶす DELETE）を削除 | Flask-SQLAlchemy 3.1 は init_app で engine を作るので、修正前の「create_app 後に config を書き換える」形では create_all / drop_all が `instance/site.db` に走っていた | なし | — | — | 除外（テストは教材に載せない） |
| `pytest.ini` | `[tool:pytest]` → `[pytest]`、`python_paths` → `pythonpath`、`--strict-markers` と `day(n)` マーカーを登録、DeprecationWarning を隠す filterwarnings を削除 | `[pytest]` 節が無いと pytest は pytest.ini を「空の設定」として採用し、中身も pyproject の設定も全部無効になっていた | なし | — | — | 除外（Phase 3.7。テストは読者に配らない） |
| `pyproject.toml` の `[tool.pytest.ini_options]` | 削除 | pytest.ini が優先されて読まれない死に設定 | なし | — | — | — |
| `tests/test_database_config.py` | 追加（12件） | 上の正規化規則と `instance/` の作成を、設定の文字列ではなく engine・dialect・`create_engine` まで確かめる。変異（ドライバ名を psycopg2 に、makedirs を削除、修正前の `app/__init__.py`）でそれぞれ赤になることを確認 | なし | 設定を教える Day（`@pytest.mark.day` は Phase 3.6 で付ける） | — | 除外 |

## DB の作り方（Phase 3.5 で実施）

| 対象 | 処置 | 理由 | Workdock との差 | 教材の Day | 量予算への影響 | 配布の区分 |
|---|---|---|---|---|---|---|
| `Migrate()` | `Migrate(render_as_batch=True)` | SQLite は ALTER TABLE でできることが少ないので、列の変更を「作り直してコピー」の形で生成させる（`migrations/env.py` の configure_args 経由で効く） | なし | モデルを初めて作る Day | 1行 | 写経 |
| `.gitignore` の `migrations/*` | `!migrations/versions/` を足す | versions/ が除外され、migration が1本も commit されていなかった | なし | — | — | — |
| `migrations/versions/a746d6870e5f_…` | 作業用の初回 migration を追加（Phase 4 で Day ごとの連鎖に置き換える） | autogenerate のままだと、モデルの `ForeignKey(use_alter=True)` を `op.create_table` が作らず、PostgreSQL で外部キーが6本抜けた（`flask db check` rc=1、psql で4本）。参照先を先に作る順に並べ、user ↔ task の輪の `user.run_task_id` だけ後から `batch_alter_table` で足した（10本） | なし | — | Day ごとの連鎖にするとき、use_alter をモデルから外すか（輪は user ↔ task の1か所だけ）を決める | 写経（Day ごとの連鎖になった後） |
| `migrations/versions/day09〜day23_*.py`（2026-11-01） | a746d6870e5f を消し、reader-tree の day-30-end と同じ5本（revision day09・day14・day15・day16・day23）に置き換えた | 完了の定義 §2 の6（migrations を Day ごとの連鎖にする）。S3 で user ↔ task の輪が消えたので use_alter が要らず、autogenerate のままで外部キーが揃う。SQLite と PostgreSQL 16 の空の DB で `flask db upgrade` → `flask db check`「No new upgrade operations detected」→ `flask seed` が通り、PostgreSQL の外部キーはモデルの `ForeignKey` 8本と同じ8本 | 本番 DB に a746d6870e5f が当たっていれば、revision の名前が変わるので `flask db stamp` か作り直しが要る（develop には `migrations/versions` が無いので、まだ当たっていない見込み） | — | — | — |

## 壊れの仕分け（U3、Phase 3.5 で実施）

調べ方: url_for と route の突き合わせ（ast）、render_template と templates/ の突き合わせ、全 GET ルートを3人の立場で開く
（`tests/test_pages.py`。Jinja の未定義の変数・属性も記録して0件を見る）。調査の記録は scratchpad の `p35/survey-app-breakage.md`。

列の約束:
- **Workdock との差**: Workdock のリポジトリは 403 で読めないので、どの行も「不明」。仕様の根拠には使わない（AGENTS.md「正本と歴史的経緯」）。
  以下の表ではこの列を省き、ここにまとめて書く。
- **教材の Day**: 21日の下書きのときの暫定値で、今は使わない。30日の Day は `material/_meta/day-budget.json` の days が正本（テストの `@pytest.mark.day(N)` もそちらに合わせた。Phase 3.6b）。
- **量予算への影響**: 写経の候補になる行数の増減。§4 の数え方（使用中テンプレ＋Python）で、修正前 40ddd31 は Python 4,202行・テンプレ 58本 10,398行（うち使用中 27本 4,799行）、
  修正後 a5b73f2 は Python 3,779行・テンプレ 26本 3,330行（すべて使用中）。
- **配布の区分**: 写経（教材で読者が書く）・配布（scaffold に最初から入れる）・除外（ZIP にも scaffold にも入れない）・削除。Phase 3.7 の scaffold-manifest.json はこの列から作る。

### 未定義のエンドポイントと欠落テンプレ

| 対象 | 実装 or 削除 | 理由 | 教材の Day | 量予算への影響 | 配布の区分 |
|---|---|---|---|---|---|
| `user.admin_edit_user`（user/list.html） | 付け替え（詳細→`user.view_user`、編集→`user.edit_user`） | 管理者のユーザー一覧が BuildError で一度も表示されていなかった | 4 | ±0 | 写経 |
| `user.add_user`・`user.admin_delete_user`（一覧のボタンと削除モーダル）・`admin.delete_user`（詳細） | 削除 | 新規作成は `user.register` で足りる。ユーザー削除は `Task.created_by` の CASCADE でタスクごと消えるか整合性エラーになる。無効化は `is_active` で教えられる | — | 一覧の JS と モーダル 約50行減 | — |
| `task.start_task` / `task.stop_task` | 実装（POST 2本、`Task.start_timer` / `stop_timer`） | 自分のタスクの詳細画面が必ず 500 だった。モデルは既にタイマーの列とメソッドを持っていた。`start_timer` は他人の実行中タイマーまで記録せずに消していたので、同じ担当者の実行中タスクを `stop_timer` で止めて記録する形に直した | 14 | +約35行 | 写経 |
| `project.list`（task/time_tracking.html） | 付け替え（`project.list_projects`） | 作業時間の画面が 500 | 14 | ±0 | 写経 |
| `main.dashboard`（search/quick_results.html） | 付け替え（`dashboard.index`） | クイック検索の結果画面のリンク切れ | 11 | ±0 | 写経 |
| `task.index`（comment.py） | 付け替え（`task.list_tasks`）。あわせて `task_id` を int で受け、`request.referrer` を task_id に使うのをやめた | 異常系で BuildError | 13 | ±0 | 写経 |
| `task.download_attachment`（添付ブロック2か所とファイル欄） | 削除 | 添付のモデルも保存処理も無い。フォームも multipart ではなかった | — | 約80行減 | — |
| `/about`・`/help` | 削除（ルート2本） | テンプレが無く 500。リンク元は未使用テンプレだけ | — | 12行減 | — |
| `/profile`・`/profile/edit` | 実装（`user/profile.html`・`user/edit_profile.html` を新規） | ナビから全員が踏む。POST の処理はできていた | 4 | +約50行 | 写経 |
| 直書き URL の fetch（task/list.html の `/task/<id>/start` ほか4種、detail.html の `/task/<id>/quick-time`） | task/list.html を書き直し、quick-time は POST フォームにした | どれも 404。AGENTS.md「技術の範囲」で AJAX・Fetch API は使わない | 12・14 | list.html 1,154行→約120行、timer_modal.html 147行を削除、detail.html の JS 60行を削除 | 写経 |

### 実行時の壊れと動作の誤り

| 対象 | 実装 or 削除 | 理由 | 教材の Day | 量予算への影響 | 配布の区分 |
|---|---|---|---|---|---|
| `/search/`・`/search/quick` | 直す（`Project.title`→`name`、`User.username`→`name`、`Task.due_at`（プロパティ）→`due_date`、選択肢の空文字を 0 に） | 引数なしでも 500 | 11 | ±0 | 写経 |
| `/projects/<id>/members/` | 直す（`.all()`・`.count()`・`.filter_by()` を list 用に、テンプレ末尾の壊れた endblock を削除） | `members` は `lazy="subquery"` の list。テンプレも構文エラーだった | 9 | 約12行減 | 写経 |
| `/tasks/my_tasks/` | 直す（`list_tasks` と同じ `_render_task_list` で担当者を自分に固定） | `filters` 未定義で 500 | 12 | ±0 | 写経 |
| タスク一覧の絞り込み | 実装（keyword・project・assignee・status・priority をサーバー側で SQL に足す） | フォームはあったが、どの条件も効いていなかった（テンプレのキー名もずれていた） | 12 | +約25行 | 写経 |
| 一括完了（`task.bulk_complete`） | 生かす（一覧のフォームを向ける。id を int で受ける） | UI から呼ばれていなかった。PostgreSQL では文字列の id で `integer = varchar` になって必ず失敗した（手元の PostgreSQL 16 で再現、078b346） | 12 | +約10行 | 写経 |
| `/comments/api/recent` | 削除 | `Task.project.has(lambda …)` で必ず例外。呼び出し元0件 | — | 38行減 | — |
| コメント投稿の権限 | 直す（管理者も可） | タスク詳細は管理者に見せるのに、コメントはメンバーだけだった | 13 | ±0 | 写経 |
| 二重エスケープ（`sanitize_input`） | 削除（保存時の `html.escape` をやめ、表示時の自動エスケープだけ） | `A&B` が画面に `A&amp;B` と出ていた。XSS 対策は出力時と教えられる | 4・8 | 約20行減 | 写経 |
| `nl2br` フィルター | 直す（escape してから `<br>` を足す） | escape せずに `Markup` にしていたので、コメントとタスク説明の `<script>` がそのまま出た（`|safe` も外した） | 13 | +2行 | 写経 |
| 作業時間の単位 | 分にそろえる（時間入力は ×60 して保存、表示は `format_time`） | タイマーは分、時間入力とクイック記録は時間を足し、表示は「時間」と書いていた | 14 | ±0 | 写経 |
| 週次レポートの「今週作成」 | 直す（`created_by` で数える） | 作成時に `user_id` は入らないので常に0件 | 15 | ±0 | 写経 |
| `user/edit_user.html` の csrf_token | 足す | CSRFProtect が有効なので、本番の設定では POST が 400 になっていた（テストは CSRF を切っているので見えなかった） | 4 | +1行 | 写経 |
| ユーザー一覧の絞り込み | 実装（keyword・role・status） | フォームはあったが一覧が絞られていなかった | 4 | +約12行 | 写経 |
| タスク詳細のボタンの出し分け | 直す（編集・タイマー・作業時間は `_can_edit_task`、削除は `_can_delete_task` をルートから渡す） | 作成時に入らない `task.user_id` で判定していたので、作成者にも出なかった | 12 | +4行 | 写経 |
| ナビ | タスク・検索・レポート・（管理者）ユーザーを足す | 入口が無く、一覧・検索・レポートにナビから行けなかった | 3 | +14行 | 写経 |
| フッターの「by Yuki Uchida」 | 削除 | AI 人格名。教材に実在の個人名・人格名を書かない（AGENTS.md「表現」） | 3 | ±0 | 写経 |
| ErrorHandler と `create_app` の 404/500 の二重登録 | ErrorHandler に寄せ、`create_app` 側と `errors/404.html`・`500.html` を削除 | 後から登録した `create_app` 側が上書きし、ErrorHandler の 404/500 は到達しなかった | 18 | 約20行減 | 写経 |
| 429 ハンドラ・`errors/429.html` | 削除 | flask-limiter が入っていない（依存も削除）ので発生しない | — | 24行減 | — |
| `Project` の `add_member` ほか3メソッドの `except Exception: pass` | 直す（try を外す） | エラーの握りつぶし（AGENTS.md の禁止事項） | 9 | 約10行減 | 写経 |

### 未使用のテンプレ・コード

| 対象 | 実装 or 削除 | 理由 | 教材の Day | 量予算への影響 | 配布の区分 |
|---|---|---|---|---|---|
| 未使用テンプレ31本（admin/ 3、errors/400・401・403・429、main/dashboard・hello_world、notification/、profile/ 2、progress/ 2、project/analytics・confirm_delete、report/ 7、stats/ 2、task/statistics、timelog/new、user/account・create・edit・tasks） | 削除 | render_template の参照先から extends/include でたどって届かない。動いている機能を失うものは無い。調査表は survey-app-breakage.md §4 | — | 5,600行減（§4 の 9,000行には入っていない。ZIP と scaffold から消える） | — |
| `app/core/security_simple.py`（0バイト）・`app/core/types.py`（import 元0件） | 削除 | 中身が無い・使われていない | — | 18行減 | — |
| `LogManager` の未使用メソッド・`safe_execute`・`validate_and_sanitize`・`DatabaseErrorHandler`・`clean_html_simple` | 削除 | 呼び出し元0件 | — | 約120行減 | — |
| `comment.quick_comment`・`task.add_comment`・`user.user_list`・`project.archive`・`create_app` の `root` | 削除 | 呼び出し元0件、または `main.index` と同じ rule で到達しない。コメント投稿は `comment.add_comment` が現役 | — | 約110行減 | — |
| `Task.start_work`/`stop_work`・`get_tasks_by_status`、`Project.get_by_status` ほかの classmethod・`update_status` ほか | 削除 | 呼び出し元0件。`start_timer`/`stop_timer` と役割が重複 | — | 約80行減 | — |
| `format_hours` フィルターと `format_time`・`format_hours` のグローバル登録 | 削除 | テンプレの書き直し後は使う所が無い（`format_time` はフィルターとして残す） | — | 約25行減 | — |
| `app/routes/__init__.py`（5つの Blueprint の re-export） | 残す（変更なし）→ Phase 3.6 の S4 で削除 | どこからも import されていないが、壊れてはいない。消すかは日割りで決める（提案） | — | — | 削除 |
| モデルの未使用プロパティ（`User.avatar_color`・`total_hours_logged`、`Task.to_dict`・`is_assignee` ほか） | 残す（変更なし）→ Phase 3.6 の S2 で削除 | 壊れてはいない。教材に写すかは Phase 3.6 の日割りで決める | — | — | 削除 |

### `/health`（C-PROD、366686f）

| 対象 | 実装 or 削除 | 理由 | 教材の Day | 量予算への影響 | 配布の区分 |
|---|---|---|---|---|---|
| `main.health`（`/health`） | 実装（ログイン不要、`SELECT 1` が通れば 200、例外なら 503） | `render.yaml` の healthCheckPath が 404 を返していた。Render は 4xx・5xx を異常とし、新しいデプロイは全インスタンスが正常を返すまで切り替えず、15分で取り消す（https://render.com/docs/health-checks 、2026-10-30 取得）。手元の PostgreSQL 16 で 200 を確認 | 19 | +15行 | 写経 |

### `# type: ignore`（9か所）

| 対象 | 実装 or 削除 | 理由 | 教材の Day | 量予算への影響 | 配布の区分 |
|---|---|---|---|---|---|
| モデル4本の `class X(db.Model)  # type: ignore` | 根本から直す: `class Base(DeclarativeBase)` を `app/__init__.py` に置き、`SQLAlchemy(model_class=Base)`、モデルは `Base` を継承 | `db.Model` は実行時に作られるクラスで、mypy は「変数を親クラスにしている」と name-defined を出す。`Base` を直接継承すると mypy が通り、`create_all`・Flask-Migrate は同じ `Base.metadata` を使う（mypy・pytest・PostgreSQL の flask db upgrade で確認）。mypy.ini で name-defined を止める案はエラー隠蔽なので採らない | モデルを初めて作る Day | `Base` の約10行が増える | 写経 |
| `Model.query`（35か所） | `db.select` / `db.session.execute` / `db.session.scalar` / `db.get_or_404` に書き換え | `Base` を直接継承すると `.query` が無くなる。Flask-SQLAlchemy 自身が query は legacy と書いており、問い合わせの書き方が1通りになる | 各機能の Day | ±約30行 | 写経 |
| `app/__init__.py:20,220,221`・`forms/task.py:79,84` | 削除 | `--warn-unused-ignores` で不要と出た5か所 | — | ±0 | 写経 |

確認: `git grep "type: ignore" -- app tests config.py init_db.py` 0件、`bash script/ci-fast.sh` rc=0（mypy 43ファイル）。

### 未使用の依存（C-PROD、a5b73f2）

| 対象 | 実装 or 削除 | 理由 | 教材の Day | 量予算への影響 | 配布の区分 |
|---|---|---|---|---|---|
| main: pytz・bleach・flask-caching・flask-limiter・psutil | 削除 | import 0件（app・tests・config・init_db・gunicorn.conf・script・scripts）。設定・CLI・プラグインとしての使われ方も無い（flask-caching の CACHE_* と 429 ハンドラは 294379f で削除） | — | — | — |
| dev: pytest-cov・selenium・pre-commit・pytest-flask・factory-boy・types-bleach | 削除 | 同上。pytest-flask は自動で読み込まれるプラグインなので、外した venv で pytest 94 passed を確かめてから外した | — | — | — |
| email-validator・gunicorn・werkzeug | 残す | WTForms の `Email()` が実行時に import する・startCommand が使う・直接 import している | 4・19 | — | 配布 |

## テストの追加（Phase 3.5 で実施）

| ファイル | 見ていること | `@pytest.mark.day`（暫定） |
|---|---|---|
| `tests/test_pages.py` | 全 GET ルートを admin・member・outsider で開き、500 とテンプレの未定義参照が0件 | 20 |
| `tests/test_comments.py` | 投稿（メンバー・管理者・部外者）、空のコメント、task_id 無し、表示のエスケープと改行、編集・削除の権限 | 13 |
| `tests/test_search.py` | 条件なしの画面、キーワード（タスク・プロジェクト）、ステータス、部外者に見えないこと、クイック検索 | 11 |
| `tests/test_time_tracking.py` | タイマーの開始・停止で分が足されること、別の実行中タイマーを止めて記録すること、部外者は操作できないこと、クイック記録、時間入力の分換算 | 14 |
| `tests/test_bulk.py` | 一覧の一括完了フォーム、一括完了（自分のタスクだけ）、絞り込み、マイタスク | 12 |
| `tests/test_users.py` | 管理者のユーザー一覧と絞り込み、一般ユーザーの締め出し、詳細、プロフィールの表示と編集、メールの重複、保存時に二重エスケープしないこと | 4 |
| `tests/test_health.py` | 200 と、DB が落ちたときの 503 | 19 |

修正前の app（40ddd31 の git archive）に health 以外の新しいテストを当てると 41件中25件が失敗する（scratchpad の `p35/w2/head-tests.log`）。

## render.yaml と poetry.toml（Phase 3.5 で実施。C-PROD）

決定: **Poetry の版は envVars の `POETRY_VERSION=2.5.1` の1か所で決める。** buildCommand の `pip install --upgrade pip` と `pip install poetry` は消し、1行目の `poetry --version` で実際に動いた版をビルドログに出す。
依存の入れ先は envVars の `POETRY_VIRTUALENVS_CREATE=false` で決め、buildCommand の `poetry config virtualenvs.create false` は消す。テーブルの作成は startCommand の前段の `flask db upgrade` に置き、build では DB に触れない。

| 対象 | 修正前 | 修正後 | 理由 |
|---|---|---|---|
| buildCommand の `pip install --upgrade pip`・`pip install poetry` | あり（版の指定なし） | 削除 | Render の Python ランタイムには Poetry が入っていて、`POETRY_VERSION` で版を選べる（render.com/docs/poetry-version）。`pip install poetry` を残すと、版を決める場所が2か所になり、PATH の順番（docs に記載なし）でどちらが動くかが変わる |
| buildCommand の1行目 | — | `poetry --version` | PATH の順番は一次ドキュメントで確かめられないので、Render のビルドログで実際の版を読めるようにする |
| `poetry config virtualenvs.create false` | buildCommand の3行目 | 削除し、envVars に `POETRY_VIRTUALENVS_CREATE="false"` | `poetry config`（`--local` なし）はグローバル設定に書くが、tracked の poetry.toml（create = true、in-project = true）のほうが優先されて効かない。環境変数はファイルより優先される（python-poetry.org/docs/configuration/ の Configuration sources: 「1. Environment variables … 2. The local poetry.toml file 3. The global config.toml file」）。`poetry config` を実行しないので、設定ファイルへの書き込みも起きない |
| `poetry install --no-dev` | buildCommand の4行目 | `poetry install --only main --no-interaction` | `--no-dev` は Poetry 2.0.0 で削除され、2.1.3（Render の既定）でも 2.5.1 でも「The option "--no-dev" does not exist」で失敗する。`--only main` は dev group を入れない |
| `python init_db.py` | buildCommand の6行目 | 削除（init_db.py も削除） | build で DB に触れない。テーブルは `flask db upgrade` だけが作る |
| `flask db upgrade` | 無し | startCommand の前段（`flask db upgrade && gunicorn …`） | preDeployCommand は「available for paid web services」だけ（render.com/docs/deploys）。web service の plan は render.yaml に無く、ダッシュボードの plan は見えないので、どの plan でも動く形にした。upgrade が失敗すると gunicorn は起動せず、ヘルスチェックが通らないので新しいデプロイに切り替わらない（render.com/docs/health-checks）。有料 plan と確かめられたら preDeployCommand へ移す。インスタンスを2つ以上にすると upgrade が並んで走る（今は既定の1つ） |
| seed | build の `python init_db.py` で毎回 | 自動では行わない | seed の管理者は README に既定パスワード（Admin123!）が載っている。修正前は本番が SQLite（デプロイのたびに消える）で動いていたが、修正後は消えない Postgres に入るので、公開された既定パスワードの管理者が残り続ける。デモ用の利用者が要るかは磯貝さんの判断に残す。要るなら、有料 plan は Render の Shell で `flask seed`、Free の web service は Shell が無い（render.com/docs/ssh の表で「Free web service ❌」）ので、DB の External URL を `DATABASE_URL` に入れて手元から `flask seed` |
| `PYTHON_VERSION` | `3.11.11` | `3.14.6` | `pyproject.toml` の `>=3.14,<3.15` に合わせる。Render は「fully qualified」なパッチ版が必須で、3.7.3 以降の「any released version」を受け付ける（render.com/docs/python-version）。手元のスモークで同じ版を再現できるのが uv の 3.14.6 までなので、この版にした。`.tool-versions`・README も同じ値 |
| `mkdir -p instance logs uploads` | あり | 残す | DB に触れない。`instance/` は `create_app` も作る。`logs`・`uploads` を app が使うかは今回は確かめていない（範囲外） |
| `FLASK_ENV` | `production` | 変更しない | Flask 2.3 で廃止された変数で、何も効かない見込み（確かめていない。範囲外） |
| `.github/workflows/deploy.yml` | python 3.11・版なしの `pip install poetry`・`--no-dev` | python 3.14・`poetry==2.5.1`・`--only main` | 同じ種類の誤り。トリガーは存在しない main への push なので今は動かない |

根拠（取得日はすべて 2026-10-30）:
- https://render.com/docs/poetry-version （「It's automatically included in Render's native Python runtime. To specify a Poetry version, set your service's POETRY_VERSION environment variable」、既定 2.1.3）
- https://render.com/docs/python-version （「You must specify a fully qualified version」「You can specify any released version from 3.7.3 onward」）
- https://render.com/docs/deploys （「The pre-deploy command is available for paid web services, private services, and background workers.」）
- https://render.com/docs/health-checks （「If this condition is not met within 15 minutes, Render cancels the deploy and continues routing traffic to your service's existing instances.」）
- https://render.com/docs/ssh 、https://render.com/docs/free （Free の web service は Shell と one-off job が使えない）
- https://python-poetry.org/docs/configuration/ （Configuration sources、`installer.no-binary` の型 `string | boolean`）
- https://github.com/python-poetry/poetry/blob/main/CHANGELOG.md （2.0.0 で非推奨の CLI オプションと `installer.modern-installation = false` を削除）

## ルート直下の tracked ファイル（Phase 3.5 で実施）

`git ls-files | grep -v /` の全件と、削除したファイルを1行ずつ載せる。表と実物の突き合わせは `scripts/check-root-triage.sh`（検証5）で行い、
ログは `material/_meta/root-triage-check.txt` に残す。件数は固定値として書かない（実行のたびに数える）。

<!-- root-triage:begin -->
| 対象 | 処置 | 理由 | 教材の Day | 量予算への影響 | 配布の区分 |
|---|---|---|---|---|---|
| `.editorconfig` | 残す | エディタが暗黙に読む。害なし | — | — | 配布 |
| `.env.example` | 書き直した | アプリが読む環境変数は SECRET_KEY と DATABASE_URL だけ。`FLASK_APP=app.py`（実在しない名前）を `app` に、読まれない FLASK_ENV・LOG_LEVEL・ITEMS_PER_PAGE を削除。Makefile の `-x@.gitignore` で ZIP に入らなかった問題は、Phase 3.7 で ZIP を scaffold から作る形にして解消した（ZIP に入ることは test_build_zip が見る） | 5 | 7行 | 配布 |
| `.flake8` | 残す | ci-fast.sh が使う | — | — | 配布 |
| `.gitignore` | 残す | Day4 の最初の commit で .venv・instance/・.env を Git に入れないために最初から要る。Phase 3.7 で Makefile の `-x@.gitignore` を外した（.gitignore の書式は zip の一致規則と違い、`*.env*` が `.env.example` を ZIP から落としていた） | — | — | 配布 |
| `.markdownlint.json` | 残す | package.json の lint:markdown が読む教材道具 | — | — | 除外 |
| `.node-version` | 残す | textlint 用の Node 22。学習者は使わない | — | — | 除外 |
| `.textlintrc.json` | 残す | 教材道具 | — | — | 除外 |
| `.tool-versions` | 書き直した（1562e41） | python 3.14.6・poetry 2.5.1。render.yaml の `PYTHON_VERSION`・`POETRY_VERSION` と同じ値（手元で検証できる 3.14 の最新が uv の 3.14.6 なので、Render もこの版にそろえた） | — | — | 除外 |
| `AGENTS.md` | 残す | 指示の正本 | — | — | 除外 |
| `Makefile` | 書き直した | Taskfile.yml を消したので `-x "Taskfile.yml"` を削除。Phase 3.7 で zip-export を「build-scaffold.sh で Day0 の scaffold を作り、その中身を固める」形に作り直し、`-x` を manifest の除外と同じ集合にした（check_scaffold_zip_sync.py が突き合わせる） | — | — | 除外 |
| `README.md` | 一部を直した | seed のコマンド（`python -m app.seed` は何もしない→`flask seed`）、既定パスワード（Admin123!）、Python・Poetry の版、pre-commit の案内（依存ごと削除）、Render の環境変数（`PYTHON_VERSION` 3.14.6・`POETRY_VERSION` 2.5.1・`POETRY_VIRTUALENVS_CREATE` false。render.yaml と同じ値）。Phase 3.7 で scaffold から外した: 完成したアプリの説明で、git clone・`flask db upgrade` など Day0 のツリーでは動かない手順が書いてある。読者の最初の手順は Day3 の本文（LICENSE のリンク切れ・clone URL は本体リポジトリの README として残る課題） | — | — | 除外 |
| `config.py` | 書き直した | `create_app("testing")` を呼ぶ所が無く、一度も効いていなかった。`create_app` が最初に `config.Config` を読む形にし、変わらない設定値（Cookie・セッション・上限）だけを置く。DB の URL と SECRET_KEY は環境で決まるので `create_app` 側（`.env` を読んだ後）。死んでいた CACHE_*・init_app・UPLOAD_FOLDER・TestConfig は削除 | 5 | 約20行 | 写経 |
| `gunicorn.conf.py` | 残す（変更しない） | render.yaml の startCommand が使う。`worker_connections` は sync では効かない。`workers = cpu*2+1` が 512MB の plan でメモリ不足になるかは未検証（今回の範囲外として記録だけ） | 14 | 約20行 | 写経 |
| `init_db.py` | 削除（render.yaml を直した C-PROD） | 中身は `flask seed` と同じ `seed_test_data()` で、呼んでいたのは render.yaml の build 6行目だけだった。build で DB に触れないようにしたので呼び元が無くなった。本番の seed は自動では行わない（既定パスワードが README に載った管理者を、消えない Postgres に入れないため）。教材では `flask seed` を教える | — | — | 削除 |
| `mypy.ini` | 書き直した（1562e41） | python_version 3.14 | — | — | 配布 |
| `package-lock.json` | 残す | 教材道具 | — | — | 除外 |
| `package.json` | 残す | 教材道具 | — | — | 除外 |
| `poetry.lock` | 作り直した（bad6865・a5b73f2） | Python 3.14・psycopg、未使用の依存の削除 | — | — | 配布 |
| `poetry.toml` | 書き直した（C-PROD） | pyproject と重複し poetry.toml の設定項目でもない `[build-system]`、2.0.0 で廃止された `installer.modern-installation`、型が違う（docs は string か boolean、ここは配列）`installer.no-binary = []` を削除。`[virtualenvs]` の in-project は Day1 で `.venv` をフォルダの中に見せるため残す。Render では envVars の `POETRY_VIRTUALENVS_CREATE=false` がこれより優先される。`[repositories.pypi]` は publish 先の設定で install には効かない（`poetry source show` は「No sources configured」）が、今回の範囲外として残した | 1 | — | 配布 |
| `pyproject.toml` | 書き直した | Python・SQLAlchemy・psycopg（bad6865）、未使用の依存の削除（a5b73f2）、pytest の死に設定の削除（441471a）。Phase 3.7 で配布に決めた: poetry add を Day ごとに打たせると版の解決が読者の日付で変わり lock と一致しないので、検証済みの pyproject・lock を配って Day3 で poetry install だけを実行する（day-budget の distributed）。`readme = "README.md"` は外した（package-mode = false で使わず、README.md を入れない scaffold で `poetry check --lock` が「Declared README file does not exist」で rc=1 になったため。lock は 2.5.1・2.1.3 とも `poetry check --lock` rc=0 のまま） | 3 | — | 配布 |
| `pytest.ini` | 書き直した（441471a） | `[pytest]`・pythonpath・day マーカー | — | — | 除外 |
| `render.yaml` | 書き直した（C-PROD） | 下の「render.yaml」節。Phase 3.7 で写経に決めた: Day24 で読者が打つ。読者の版は 14 行目を `branch: main` にした版（day-budget の learner_lines、`python3 scripts/curriculum-qa/scaffold_manifest.py learner-file render.yaml`）。本体の版（develop）は scaffold にも ZIP にも入れない | 24 | — | 写経 |
| `renovate.json` | 残す（変更しない） | 今は動いていない見込み。有効にすると minor/patch の automerge が develop→Render の autoDeploy になる（PR 本文に書く） | — | — | 除外 |
| `skills-lock.json` | 残す | AI の skill の取得元と版（`npx skills add` が `.claude/skills` の中身と対で書く。#214 で入った） | — | — | 除外 |
| `setup.py` | 削除（294379f） | setuptools のビルド定義の慣習名なのに、中身は空の instance/site.db と .env を作るだけ。DB は `flask db upgrade`、`instance/` は `create_app` が作る（tests/test_database_config.py で固定）。labeler.yml・dependency-review.yml の paths からも外した | — | — | 削除 |
| `Taskfile.yml` | 削除（294379f） | go-task を別に入れる必要があり、完全未経験者の道具が1つ増える。中身は setup.py と何もしない `python -m app.seed` を呼んでいた。教材では `poetry run flask …` を直接教える。Makefile の `-x` と、script/test-ci-fast.sh（ci-fast.sh を直接叩く形に書き直した）も直した | — | — | 削除 |
| `TUTORIAL_SYSTEM.md` | 削除（294379f） | 「30日間」、削除済みの scripts/check_*.py・.claude/instructions.md・旧教材を前提にしていた。品質ゲートのコマンドは AGENTS.md「品質ゲート」にある。stale-allowlist の4件も削除 | — | — | 削除 |
| `wsgi.py` | 削除（294379f） | startCommand は `app:create_app()` を直接指し、参照は Taskfile.yml だけだった。SECRET_KEY が無いと固定値を入れる・`app.run(debug=True)` と、教材に写したくない中身だった | — | — | 削除 |
| `START_HERE.txt` | 新規 | ZIP を受け取った人に「Day 1 から読む」を伝える案内（#185）。購入後の画面は教材の外なので ZIP の中に置く。Day 3 の展開後の一覧と中身を合わせた。日本語の名前は ZIP で文字化けするので ASCII にする | — | — | 配布 |
<!-- root-triage:end -->

`scripts/curriculum-qa/curriculum_blocks.py` の REAL_ROOT_FILES は、Phase 3.7 から `material/_meta/scaffold-manifest.json` のルート直下の写経（`config.py`・`gunicorn.conf.py`・`render.yaml`）を読んで作る。
上の表の配布の区分と manifest の区分の一致は `scripts/curriculum-qa/scaffold_manifest.py` が検査する（`scripts/build-scaffold.sh` と check_quality.sh の check_scaffold_zip_sync が呼ぶ）。
`fence_roles.SAFE_ROOT_FILES` はこれに `.env.example` を足したものを自動で使う。

決めた（Phase 3.6b・3.7）: `gunicorn.conf.py` は写経（Day14）、`pyproject.toml` は配布（day-budget の distributed）。
未決: 「material/sample の形式を踏襲」（旧 TUTORIAL_SYSTEM.md 由来、AGENTS.md に無い）を残すか、dependency-review の paths に
`poetry.lock` が元から無いこと（足すなら別の変更として提案）。

## 検証（壊れの仕分け、2026-10-30）

Python 3.14.6・Poetry 2.5.1 の隔離 venv（scratchpad の `p35/env314.sh`）で、a5b73f2 以降の作業ツリーに対して実行した。作業ツリーに `instance/` は作られていない（ls）。

| コマンド | 結果 |
|---|---|
| `poetry run pytest` | 94 passed（修正前 51） |
| `bash script/ci-fast.sh` | rc=0（black・isort・flake8・mypy 43ファイル） |
| `bash script/test-ci-fast.sh` | rc=0（ci-fast.sh が4つの道具の失敗をそれぞれ伝えること） |
| `bash scripts/curriculum-qa/check_quality.sh material/21days-curriculum/` | rc=0 |
| `bash scripts/check-stale-refs.sh` | 古い記述・参照切れ 0件（許可はすべて使用中） |
| `bash scripts/check-root-triage.sh` | 検証5。差集合 0・削除したファイルへの参照 0件（ログ: `root-triage-check.txt`） |
| `bash scripts/sync-ai-rules.sh --check` | rc=0 |
| `git grep "type: ignore" -- app tests config.py init_db.py` | 0件 |
| PostgreSQL 16 での確認 | `smoke/p35-triage-postgres.md` |
| 本番と同じ build・envVars・起動（修正前 b7e597d と修正後 36bbc90、`postgres://` と `postgresql://`）と Playwright の DOM | `smoke/render-poetry.md`（証跡は `smoke/render-build/`） |

まだ確かめていないこと:
- 見た目（レイアウト・色）。DOM（ステータス・要素・seed のテキスト）は主要 24 URL を本番と同じ起動（gunicorn + Postgres）で確かめた（`smoke/render-poetry.md`）
- CSRF を有効にした設定での POST は、ログインの1件だけ（本番設定の起動で urllib と Playwright の両方が成功）。ほかの POST はテスト（`WTF_CSRF_ENABLED=False`）と、全 POST フォームに csrf_token があることのテンプレの静的な走査だけ

## 本番に影響する commit と `[C-PROD]` の範囲（PR 本文の下書き。Phase 3.5 で実施）

`[C-PROD]` は、プラン §7 が列挙した本番の設定と DB の向き先（render.yaml・poetry.toml・init_db.py・`app/__init__.py` の URL の正規化・Postgres ドライバの依存と lock・`/health`）を変えた commit に付けた印で、**本番に影響する commit の全部ではない**。
この PR を develop へマージすると、`[C-PROD]` が付いていない commit も本番で動く。`[C-PROD]` の commit だけを cherry-pick しても本番の変更はそろわない（下の表の「単体で取り込むと」）。

| commit | 印 | 本番で何が変わるか | 単体で取り込むと |
|---|---|---|---|
| `bad6865` | `[C-PROD]` | DATABASE_URL を `postgresql+psycopg://` に正規化。pyproject の Python を `>=3.14,<3.15`、psycopg[binary] を足して lock を作り直す。init_db.py を seed 専用に | build が壊れる。render.yaml の `PYTHON_VERSION` は 3.11.11 のまま（pyproject と食い違う）、`python init_db.py` はテーブルの無い DB に seed しようとする。`36bbc90` と組で取り込む |
| `a16b7e2` | なし | `Migrate(render_as_batch=True)` と初回 migration `a746d6870e5f`。`36bbc90` の startCommand `flask db upgrade` が本番 DB に当てる（テーブルを作るのはこれだけ） | — |
| `366686f` | `[C-PROD]` | `/health`（render.yaml の healthCheckPath） | — |
| `a5b73f2` | `[C-PROD]` | 未使用の依存を外して lock を作り直す | — |
| `36bbc90` | `[C-PROD]` | render.yaml（Poetry の版・`--only main`・build で DB に触れない・startCommand の前段に `flask db upgrade`・`PYTHON_VERSION` 3.14.6）、poetry.toml、init_db.py の削除、deploy.yml | `a16b7e2` が無いと upgrade でテーブルができない。`bad6865` が無いと Python 3.14 の lock・psycopg が無い |
| `ad71de0` | `[C-PROD]` | DATABASE_URL が不正なときのエラー文にパスワードを出さない | — |
| `294379f` | なし | `create_app` の設定を `config.Config` から読む形に変えた（Cookie・セッションの値を含む）。壊れた画面の修正、wsgi.py などルート直下の残骸の削除 | — |
| `441471a` | なし | `create_app` に引数 `instance_path` を足す（既定の挙動は同じ） | — |
| `078b346` | なし | 一括完了のタスク id を int にする（Postgres で `integer = varchar` になって失敗していた） | — |

- 決めた扱い: 印は付け直さない。付け直すには commit の書き換え（`rebase -i` は使えず、`reset` は禁止）が要るため。代わりに、本番に影響するものをこの表で全部挙げ、**取り込む単位は PR 全体**とする（PR 全体のマージは禁止で、判断は磯貝さん。§10）。`[C-PROD]` は、レビューで本番の設定を読む入口として使う。
- `app/` の修正の commit（`294379f`・`078b346` など）は、本番で動くアプリのコードそのものを変える。表に挙げたのは、DB・起動・設定の経路に効くものと、本番の Postgres で初めて出る不具合を直したもの。
- マージ後に本番で確かめること: Render のビルドログの1行目（`poetry --version` が 2.5.1 か）と install の出力（入れ先の venv）、startCommand の `flask db upgrade` が `a746d6870e5f` を当てたこと、`/health` 200。build のときに venv が有効になっているかは Render の docs で確かめられていない（`material/_meta/smoke/render-poetry.md` の置き方 B。B では修正後も build の2行目が rc=1 になる）。

## 簡素化 S1〜S21（Phase 3.6 で実施。ユーザー了承 2026-10-30）

`material/_meta/day-budget.json` の `simplify` を1つずつ app/・tests/ に入れた記録。了承の範囲は「S1〜S21 を全部入れる。S3・S9・S18 の振る舞いの変化も含む」。
行は空行を除いた行（`app/` の .py・.html と `gunicorn.conf.py`）。開始時点 c49c494 で 6,278 行。見積もりは `simplify[].saved`。
振る舞いが変わるもの（S3・S9・S18）は、テストを先に直して赤を確かめてから app/ を変えた。それ以外はテストを変えずに pytest が緑のまま通ることを見た。

| S | 対象 | したこと | 振る舞い | 行（見積もり → 実測） | 配布の区分 |
|---|---|---|---|---|---|
| S1 | 写経する .py の docstring | 写経する .py（app/ の22本と config.py。配布の seed.py・logging_config.py は除く）のモジュール・クラス・関数の docstring 123個を ast で探して消した（scratchpad `p36b/strip_docstrings.py`）。中身が docstring だけだった `class Base` は `pass` にした。docstring に「なぜ」が書いてあった6か所（`Base` を使う理由・`normalize_database_url` の起点・`_postgres_url` の書き換えの理由・`/health` を Render が叩くこと・`start_timer` のタイマーは1人1つ・`stop_timer` の単位は分・config.py の上書きの順）は1〜2行のコメントにした。docstring 以外のコメントは変えていない。テストは変えずに緑 | 変わらない | -355 → -297（app/。config.py は別に -4） | 写経 |
| S2 | 未使用のモデルのメンバーとフォーム | 削除: `User.avatar_color`・`active_tasks`・`total_hours_logged`・`to_dict`・`update_login_info`、`Task.to_dict`・`status_id`（プロパティ）・`due_at`・`is_assignee`・`is_creator`・`complete`・`is_done`・`status_display`・`get_priority_display`・`time_spent_format`・`total_logged_hours`、`Project.to_dict`・`is_active`、`Comment.content_preview`・`is_recent`、`UserForm`・`QuickCommentForm`。`load_user` は中身が `pass` の `update_login_info()` と毎リクエストの `commit` をやめて `db.session.get` を返すだけにした。`due_at` は別名だったので、使っていたテンプレ3本（search/index・search/quick_results・task/detail）を `due_date` に直し、`tests/test_models.py` の期限超過のテストも代入先を `due_date` にした（アサーションは同じ） | 変わらない | -146 → -179 | 写経 |
| S3 | user と task の外部キーの輪 | `User.run_task_id`・`running_task`・`tasks`、`Task.user_id`・`user` を削除し、モデルの `use_alter=True`（Task 4本・project_members 2本）も外した。`bulk_complete` の対象を「`Task.user_id` か担当者」から「作成者か担当者」にした（`user_id` はどこでも入らないので、今までは担当者だけだった）。seed.py は `user_id` に入れていた人を `assignee_id` に入れる。初回 migration `a746d6870e5f`（この PR で足した作業用。develop には無い）から2列と `fk_user_run_task_id_task` を消した。テストを先に足して赤を確かめた（`test_bulk_complete_by_creator_of_unassigned_task`・`test_user_and_task_tables_do_not_reference_each_other`・`test_task_creation` の `user_id` → 作成者。scratchpad `p36b/s3-red.log` で 3 failed）。同じプロジェクトの別メンバーは完了にできないことも足した（変更前から緑）。SQLite と PostgreSQL 16 で `flask db upgrade`・`db check`（差分なし）・`downgrade base`・`seed` を確認（`p36b/s3-db.log`、Postgres は停止して消滅を確認） | 一括完了の権限（作成者も可） | -7 → -13 | 写経 |
| S4 | `app/core`・`app/forms`・`app/routes` の `__init__.py` | 削除。3つとも再エクスポートだけで、import する所が無かった（`git grep` 0件）。名前空間パッケージとして `app.core.error_handler` などは今までどおり import でき、mypy も同じモジュール名で見つける（`mypy -v` の BuildSource で確認） | 変わらない | -25 → -25 | 削除 |
| S5 | エラー処理 | `core/error_handler.py` を `register_error_handlers(app)` と `ERROR_PAGES`（403・404・500 の題と文）だけにした（`ErrorHandler` の6ハンドラ・`request.is_json` の JSON 分岐・`log_error`・`LogManager` を削除）。`core/error_helpers.py`・`core/security.py` を削除。ユーザー登録の形式・長さの検証は S11 で WTForms に移っていたので、残りの呼び出し元（プロフィール編集・ユーザー編集・パスワード変更）は必須の確認を1行の `if` にし、`handle_database_error` の try/except を外した。errors/error.html の `error_message | safe` をやめた（文に `<br>` を入れない）。テストはコメント2か所（LogManager と ErrorHandler に触れていた）だけ直し、`tests/test_errors.py` を足した（404・403・500 のページ。変更前の app でも 3 passed で、表示が同じことを固定）。変わる所: 400（CSRF の失敗など）は Flask 既定の 400 ページになる。DB の commit が失敗したときは、フラッシュ付きのリダイレクトではなく 500 のページになる。本番のログは `instance/logs/app.log` のファイルではなく、Flask 既定の標準エラー（Render のログ画面に出る）だけになる。TESTING では例外が 500 のページにならずにテストへそのまま上がる | 403・404・500 は同じ（400 と DB 失敗時は上のとおり） | -245 → -284 | 写経 |
| S6 | テンプレのインライン JS/CSS | `<script>`（project/detail・task/edit・task/time_tracking）と `<style>`（search/index・project/members）を削除。JS に頼っていた部品も消した: project/detail のステータス絞り込みボタン（タスク一覧の絞り込みで足りる）、task/edit の送信中スピナー、time_tracking のクイック入力ボタン（同じ画面のクイック記録フォームが残る）、エラーページの「前のページに戻る」（`history.back()`）。search/index の CSS は base.html に無い `extra_css` ブロックに入っていて、もともと出力されていなかった。確認が要る所は form の `onsubmit="return confirm(...)"` 1行（task/detail のタスク削除も button の onclick から form に移した）。ついでに直した不具合: project/list の削除が GET のリンクで、POST だけのルートに 405 になっていた → confirm 付きの POST フォーム | 変わらない（絞り込みボタン等の JS の部品は無くなる） | -145 → -170 | 写経 |
| S7 | テンプレの装飾 | 全テンプレを書き直した。カードとグリッドの入れ子・統計のカード・アイコン（`<i class="fas|bi ...">`）・属性だけの折り返し行を外し、見出し＋表（`table`）＋フォームの形にした。base.html は Font Awesome の読み込み（アイコンを外したので不要。`bi-*` は読み込んでいないので元から出ていなかった）とユーザー名のドロップダウン（プロフィールとログアウトの2リンクにした）を外し、フラッシュの `error` を Bootstrap の `danger` の色で出す。search/index・dashboard・password_change は欄や数字をリストで回す。search の結果のタスクは `task/_table.html` を使う。消した情報は無い（表示していた値はどれも残した）。あわせて: project/detail にメンバー画面へのリンクを足した（今まで入口が無かった）。`TimeTrackingForm.description`（「作業内容」）は保存されていなかったので欄ごと消した。テストは変えずに緑（test_pages の未定義参照0件を含む）。見積もりは「装飾の行を半分」だったが、ほぼ全部を外したので減りが大きい | 見た目だけ（アイコン・カードが無くなり素朴になる） | -581 → -1,434 | 写経 |
| S8 | テンプレのコメント | `<!-- -->` と `{# #}` を全テンプレから削除（13本） | 変わらない | -71 → -71 | 写経 |
| S9 | クイック検索 | `search.quick_search`（`/search/quick`）・`search/quick_results.html`・`QuickSearchForm` を削除。ナビ（base.html）の「検索」リンクを、`search.index` に `keyword` を GET で送る検索欄に置き換えた（ログイン中だけ表示）。テストを先に直して赤を確かめた（`test_quick_search` → `test_nav_search_box_sends_keyword_to_search_page`、`..._without_keyword_redirects_to_search_page` → `test_quick_search_page_is_removed`（404）、test_pages の URL から `/search/quick` を外した。scratchpad `p36b/s9-red.log` で 2 failed）。day-budget.json の test_markers も名前を付け替えた | 結果画面が詳細検索になる。`/search/quick` は 404 | -229 → -229 | 写経 |
| S10 | 検索の補助関数 | `get_user_projects`・`get_user_projects_with_keyword`・`get_project_members` を削除し、`task._accessible_projects()` を import して使う。プロジェクトのキーワード検索は SQL の `IN`＋`LIKE` で新しい順に10件（今までと同じ件数）。担当者の選択肢は見られるプロジェクトのメンバー（作成者は作成時にメンバーに入る）。テストは変えずに緑 | 一般ユーザーは同じ。管理者は、選択肢とプロジェクトの検索結果が全プロジェクトになる（今までは作成したかメンバーのものだけ。管理者はどのプロジェクトも開けるので、一覧・タスク一覧と同じ範囲にそろう）。タスクの検索結果は今までどおり担当か作成のものだけ | -59 → -66 | 写経 |
| S11 | register・login・task.create の `request.form` 直読み | `RegistrationForm`・`LoginForm`・`TaskForm` の `validate_on_submit` に寄せ、ビューの手書きの検証（必須・メール形式・パスワード長と一致・プロジェクトの存在とアクセス・担当者・期限の解析）を消した。テンプレ register・login はフォームの部品で描く（エラーは欄の下に出す）。`TaskForm` は選択肢を `__init__` で全件から作るのをやめ、`task._task_form()` が見られるプロジェクトと有効なユーザーで作る（作成と編集で共通）。`RegistrationForm.is_admin`（登録画面で管理者を選べる欄。テンプレには無かった）と、`Length` と同じことをする `validate_password` を削除。`status_id` に既定値 TODO を付けた（作成画面から送られない場合）。直した不具合2つ: (1) `due_date` が `DateTimeLocalField` なのにテンプレは `type="date"` で、編集で期限を入れると必ず検証で落ちた → `DateField`（`%Y-%m-%d`）。(2) 作成の検証エラーの分岐が `form` を渡さずに `task/new.html` を描いて 500 になった。足したテスト5件（`test_create_and_edit_task_with_due_date`・`test_create_task_rejects_project_outside_membership` は変更前の app で 2 failed＝上の不具合。`test_register_rejects_invalid_input` ×3・`..._mismatched_password_confirm`・`test_login_with_malformed_email_does_not_log_in` は変更前も後も緑で、振る舞いが同じことを固定）。細かい差: パスワードの前後の空白を `strip` しなくなった。作成でも過去の期限を弾く（編集と同じ規則）。登録で名前の重複と長さ（2〜50）を検証で見る（今までは DB の一意制約で失敗していた） | 変わらない（上の不具合2つを直した） | -70 → -204（register・login のテンプレの書き直し -64 を含む） | 写経 |
| S12 | 作成・編集のフォームとタスクの表 | `task/_form.html`・`project/_form.html`（欄をリストで回し、エラーを欄の下に出す）と `task/_table.html`（`selectable` のときだけチェックボックスの列）を足し、task/new・task/edit・project/new・project/edit・task/list・project/detail から `{% include %}` する。new と edit は include とボタンだけになったので、装飾（カード・グリッド）もここで外した（S7 と重なる分を含む）。`TaskForm.time`（「作業時間（時間）」）は作成でも編集でも保存されていなかったので、欄ごと削除した（作業時間は time_tracking の画面で記録する）。変わる所: project/detail の表の各行にあった完了・再開のボタン（`task.toggle_task_complete`）が無くなった。このボタンは `status=completed`（存在しない値）を送っていて、押すと「進行中」になる不具合があった。ルートは残したが、テンプレからの入口は0件になった。→ 機能は全部残す決定なので、`80f3703` でタスク詳細に完了・再開のボタンを戻した（下の「Phase 3.6b の追加の変更」） | 変わらない（project/detail の完了ボタンは無くなる） | -139 → -403（new・edit の装飾の分を含む） | 写経 |
| S13 | プロジェクト削除のモーダル | project/detail.html の削除モーダル（と JS 用の `<meta name="csrf-token">`）を消し、ヘッダーの削除ボタンを confirm 付きの POST フォームにした。確認の文は「タスクがあるプロジェクトは削除できません」を残した（`Project.tasks` に cascade が無く、タスクがあると NOT NULL で失敗して「削除に失敗しました」になる。今までと同じ）。`test_project_delete_is_post_form_with_confirm` を足した（変更前の app では一覧の削除が GET のリンクなので 1 failed） | 変わらない | -30 → -85 | 写経 |
| S14 | `core/dashboard_service.py` | `DashboardService`（`@staticmethod` だけのクラス）を関数3つ（`get_user_dashboard_data`・`_get_general_stats`・`_get_project_progress`）にした。呼び出し元は `routes/dashboard.py` の1か所。減ったのは `class` 行・docstring・`@staticmethod` 3行で、見積もりより少ない | 変わらない | -15 → -5 | 写経 |
| S15 | `gunicorn.conf.py` | `bind`・`workers`・`timeout`・`accesslog` の4項目にし、`workers` を `cpu_count()*2+1` から固定の 2 にした（Render の 512MB で足りるかを確かめていない式だったため。2 で足りるかも未計測）。消した `forwarded_allow_ips = "*"` は、Render が Python のサービスに既定で `FORWARDED_ALLOW_IPS=*` を入れるので本番では同じ（https://render.com/docs/environment-variables 、2026-10-30 取得。`GUNICORN_CMD_ARGS` の既定 `--preload --access-logfile - --bind=0.0.0.0:10000` も入り、bind はそちらが優先）。`gunicorn --check-config` rc=0 | 本番の worker 数が 2 になる | -21 → -20 | 写経 |
| S16 | `main.index` | `dashboard.index`・`user.login` への redirect をやめ、静的な案内ページ `main/index.html`（新規、6行）を返す。案内ページは後の Day のエンドポイントを url_for で指さない（ログイン・登録の入口はナビ）。テストを先に直した: `tests/test_main.py`（新規。トップが 200 で案内を返す・エラーページの戻り先）と、`/` をダッシュボードとして開いていた `test_routes.py::TestDashboardRoutes` の2件を `/dashboard/` に向けた（この2件は変更前の app でも緑） | トップが案内ページ（今までは未ログインでログイン画面、ログイン済みでダッシュボードへ redirect） | +12 → +4 | 写経 |
| S17 | `task.create` の重複した route | 入れる物が無かった。c49c494 の `app/routes/task.py` に `@task_bp.route("/create/"` は1行だけで、40ddd31・294379f・b7e597d でも1行（`git show <commit>:app/routes/task.py \| grep -c`）。見積もり（F12）の誤り | 変わらない | -1 → 0 | 写経 |
| S18 | 後の Day の Blueprint を指す url_for | `dashboard.index` を指していた5か所（`user.login` のログイン後・`user.list_users` の権限なし・errors/error.html の「ホームに戻る」・project/detail.html と task/detail.html のパンくず）を `main.index` にした。ナビ（base.html）と report の画面のダッシュボードへのリンクは、ダッシュボードと同じ Day 以降に書くので残した。テストを先に直して赤を確かめた（`test_non_admin_is_redirected_from_user_list` の行き先を `/` に、`test_login_redirects_to_top_page` を新規。scratchpad `p36b/s16-s18-red.log` で S16 と合わせて 5 failed）。`check_day_budget` の endpoint は 6件→0件 | ログイン後と権限なしの戻り先がトップ | 0 → 0 | 写経 |
| S19 | tests/ の先頭の import とマーカー | テストファイルの先頭の `from app.models... import` を、使うテスト関数・補助関数の中へ移した（使う名前だけを import。scratchpad `p36b/s19.py`）。conftest.py は型注釈用に `if TYPE_CHECKING:` で読み、`TestDataFactory` の各メソッドの中で import する（`create_task` の既定値 `TaskStatus.TODO` は関数の中で入れる）。ファイル単位の `pytestmark` をやめ、全テスト関数 100 個（パラメータ込みで 116 件）に `@pytest.mark.day(N)` を付けた。N は今の day-budget.json（21日の下書き）の test_markers。`check_day_budget` の marker は 81件→0件、test-import は 6件→0件、tests は 0件。30日への組み直しで Day の番号が変わったら、test_markers とこのマーカーを一緒に直す（ずれは marker が出す） | 変わらない | 0 → 0（tests/ は写経しない） | 配らない |
| S20 | `normalize_database_url` の Postgres 分岐 | `postgres://`・`postgresql://` の書き換えと、対応しないスキームのエラー（パスワードを文面に出さない処理を含む）を `_postgres_url()` に分けた。`normalize_database_url` は SQLite の2分岐と `return _postgres_url(database_url)` になった。テスト（`test_database_config.py` 13件）は変えずに緑。残る点: Day6 で SQLite だけの `normalize_database_url` を書くと、最後の行（今は `return _postgres_url(...)`）を Day19 で書き換えることになる。Day6 の時点の最後の行をどう書くか（エラーにするか）は Phase 3.8 の差し込みの決まりで決める | 変わらない | +2 → +5 | 写経 |
| S21 | `create_app` のモデルの import | `try/except ImportError` を外し、`from app.models import project, task, user` の1行にした。except の中でも同じ import をしていたので、失敗はどちらでも同じ例外になっていた。→ `ed8b674` で `from app import models` の1行にし、`app/models/__init__.py` をモデルごとの import にした（下の「Phase 3.6b の追加の変更」） | 変わらない | -7 → -7 | 写経 |

合計: `app/` の .py・.html と `gunicorn.conf.py` は 6,278 行 → 2,795 行（-3,483。見積もり -2,213 の合計より 1,270 多く減った。主な差は S7 の -1,434 と S12 の -403。どちらも「半分」「共有」の見積もりより書き直しが深い）。行の数え直しと day-budget.json の `lines`（sync 87件）への反映は次の段（数え直し）で行う。

確かめたこと（scratchpad `p36b/final/`・`p36b/ui/`）:
- pytest 116 passed（Python 3.14.6 の隔離 venv）、`bash script/ci-fast.sh` rc=0、`script/test-ci-fast.sh` rc=0、`scripts/check-stale-refs.sh` rc=0、`check_quality.sh material/21days-curriculum/` rc=0、`sync-ai-rules.sh --check` rc=0
- `check_day_budget`（ゲート）: endpoint・marker・test-import・tests・assign は 0件。残りは over 34・sync 87・totals-now 2（21日の下書きの数のままなので、30日への組み直しと数え直しで直す）
- SQLite と PostgreSQL 16 で `flask db upgrade`・`db check`（差分なし）・`downgrade base`・`seed`（`p36b/final/db_check.log`。Postgres は停止して消滅を確認）
- 本番と同じ gunicorn（CSRF 有効・Secure Cookie）を scratch の写しで起動し、Playwright で 30項目（ログイン → トップ、15画面の GET、プロジェクト作成、期限つきタスク作成、コメントのエスケープ、タイマー開始・停止、一括完了、ナビの検索欄、タスクのあるプロジェクトの削除が失敗のフラッシュになる、404、ログアウト、5xx 0件）が全部通った（`p36b/ui/ui-result.json`・スクリーンショット3枚）。起動したプロセスグループは0件になったことを確認
- `scripts/check-root-triage.sh` は rc=1。原因は c49c494 で足された `scripts/curriculum-qa/test_check_day_budget.py:873` の `with_file("wsgi.py", ...)`（削除したファイル名への参照として数えられる）。この段の変更とは関係なく、直していない

## Phase 3.6b の追加の変更（検証指摘の対応、2026-10-31）

30日の日割りを検証役3人（ゲート・初心者・振る舞い）が確かめた指摘のうち、`app/` を直したもの。S1〜S21 の了承の外なので、ここに分けて書く。
どれもテストを先に足して赤を確かめてから直した。

| commit | 対象 | したこと | 振る舞い | 理由 |
|---|---|---|---|---|
| `fd8dcf5` | `task.bulk_complete` | 対象を `_accessible_projects()` のプロジェクトのタスクに絞った（作成者か担当者、の条件はそのまま） | プロジェクトから外れたユーザーは、自分が作ったタスクでも一括完了できない | S3 で「作成者か担当者」にしたとき、メンバーかどうかを見ていなかった。タスクの編集・完了の切り替えはメンバーかどうかを先に見ている |
| `fd8dcf5` | `project/members.html` | 外すボタンの `confirm` の文を固定にした（名前を埋め込まない） | 確認の文に名前が出なくなる | `onsubmit` の中では `&#39;` が `'` に戻ってから JavaScript として動くので、名前に `'` を含めるとスクリプトを書けた（`068dee0` から） |
| `80f3703` | `task/detail.html`・`task.toggle_task_complete` | タスク詳細に完了・再開のボタンを足し、切り替えの後はタスク詳細に戻す | 完了の切り替えが画面から使える | S12 で入口が0件になっていた。機能は全部残す決定 |
| `ed8b674` | `app/models/__init__.py`・`app/forms/time_tracking.py` | モデルの import を1行ずつにし `Comment` も足した。`create_app` は `from app import models`。作業時間の2つのフォームを `forms/task.py` から分けた | 変わらない | Day ごとのツリーで、前の Day のファイルが後の Day の名前を import して起動しなかった。Day23 の `flask db migrate` が comment の表を作らなかった |
| `406905b` | `task.create`・`task.detail`・`task.delete` | 作成先のプロジェクトが無いとき・見られないタスクを開いたときはプロジェクト一覧へ、削除の後はそのプロジェクトの詳細へ | 行き先だけが変わる（今まではタスク一覧） | タスク一覧はこれらより後の Day に書く。S18 と同じ理由 |

## 30日の日割り（Phase 3.6b、2026-10-30 のユーザー決定）

- 日割りの正本は `material/_meta/day-budget.json`。Day1〜3 は写経なし（Python 入門・Poetry・HTTP と HTML）、Day4〜29 で機能、Day30 は祝賀。
  行数は scratchpad の `p36b/replan/gen30.py` が作業ツリーの実ファイルから数え、全部のアンカーと2つ以上の Day に出るファイルの項目に unit か range が入っている。
- 行・概念・ファイルの上限は全 Day で守れた。前の Day の行が後の Day のビュー・テンプレート・名前を指す所は 0 件（`check_day_budget` の forward）。
  `check_day_trees.py` で Day4〜29 のツリーを組み、どの Day も起動・GET の全画面（未ログインと3人）・その Day までのテストが通る。
- 見積もり分（120 分）だけは14日が超える（Day12・13・15〜21・24〜28、合計 268 分、最大 153 分）。写経のある Day4〜29 の合計 3,169 分が枠 3,120 分を超えるので、
  並べ替えでは消せない。2026-10-31 にユーザーが了承した（原文「2時間になってもいいから30日に収めよう」）。over の accepted は `approved: true` で、日数は30のまま。
- 学習者向けの `render.yaml` は `branch: main`。Day24 で写経し、読者が打つ14行目は day-budget の `learner_lines` で `branch: main` に差し替える（ゲートの learner が見る）。
  Day4 は `git init -b main`、Day18 は `git push -u origin main`。redmine-clone 本体の `render.yaml` は `develop` のまま（2026-10-30 のユーザー決定）。

## 配布物（scaffold）と販売 ZIP（Phase 3.7、2026-10-31）

- 区分の正本は `material/_meta/scaffold-manifest.json`。tracked ファイル全部（実行時に `git ls-files` で数える）を配布・写経・除外のどれか1つに入れる。
  この文書の「配布の区分」欄、day-budget の distributed、days（どれかの Day が書くファイルは写経）と食い違えば `scripts/curriculum-qa/scaffold_manifest.py` が exit 1。
- Day0 のツリー（`bash scripts/build-scaffold.sh`、既定 `build/scaffold/`）は配布 12 本と、ナビの項目を抜いた `app/templates/base.html`（stub）だけ。
  `app/__init__.py` など写経のファイルは入らない（Day4 が whole で書く）。`.git` も無い（Day4 で `git init -b main`）。Day1〜3 は写経が無く、Day3 は
  この中で `poetry install` と base.html を読むだけなので、Day0 = Day3 の終わりのツリー（`check_day_trees.build_tree` の Day3 の app/ と1バイトも違わない）。
- 販売 ZIP（`make zip-export`）は Day0 のツリーだけを固める。完成品の `app/`・`tests/`、README.md（Day0 で動かない手順）、作者の道具は入らない。
  Day ごとの完成コード（付録）は入れない（manifest の appendix に理由と見直す条件）。
- 読者の `render.yaml` は写経（Day24）。本体の版（`branch: develop`）は配らず、`python3 scripts/curriculum-qa/scaffold_manifest.py learner-file render.yaml`
  が day-budget の learner_lines を当てた版（`branch: main`）を出す。Phase 3.8 の reader-tree と本文はこの版を使う。
- Makefile の `-x` は manifest の除外と untracked と同じ集合で、`check_scaffold_zip_sync.py`（check_quality.sh が毎回呼ぶ）が両方向で突き合わせる。
- `pyproject.toml` の `readme = "README.md"` を外した。README.md を入れない scaffold で `poetry check --lock` が rc=1 になったため。
- 配布のファイルは、本体の版から manifest の `learner_edits`（行の中身で当てる置き換え）を当てた読者の版で入る。外すのは作者の個人情報
  （`pyproject.toml` の authors）と、読者の手元に無い作者の道具を指す行（`.gitignore` の `.claude`・`.serena`・`logs/.gitkeep`・Node、`.flake8`・`mypy.ini`・
  `pyproject.toml` の除外にある `.claude`・`scripts/curriculum-qa`・`scripts/loop-runner`・`build`）。本体の版は作者の CI（black・isort・flake8・mypy を `.` に当てる）に要るので変えない。
  Day0 のツリーの全行に manifest の `forbidden_in_day0` の語が残っていれば exit 1。black の `target-version` は 3.14 に合わせて、black 24.10 が知る一番新しい py313 にした。
- `make zip-export` は最後に `scaffold_manifest.py verify-zip` で、できた ZIP を Day0 のツリーと1バイトずつ比べ、違えば ZIP を消す。build は commit していない変更があれば止まる。
- `app/seed.py` を Day0 から配る副作用（Day8〜23 で書くモデルのフィールドが先に見える、Day23 まで import 先が無い）は manifest の seed.py の `tradeoff` に書いた。
- ZIP はフォルダで包まない（manifest の `zip_layout`。GUI の展開は ZIP の名前のフォルダを作るため）。Day3 の本文ではコマンドの場合 `unzip redmine-clone.zip -d redmine-clone` と書く。
- 確かめたこと（証跡は scratchpad の `p37/`）: `unzip -l` の両方向（除外 653 件と写経 53 件が無く、配布 12 件と stub が在る）、展開したツリーで
  Poetry 2.5.1・Python 3.14.6 の `poetry install` rc=0 と `poetry check --lock` rc=0、2回作った ZIP の sha256 が同じ、実物のコピーで区分の無いファイル・
  古い行・`-x` のずれ・区分の食い違いがそれぞれ exit 1。

## Phase 4 の執筆中に直した `app/`（2026-10-31）

- `config.py` の `class Config:` の直後の空行を消した。S1 で docstring を消したときの残りで、Python でも black でも意味が無い。
  Day 5 の本文が「消しても動くが残してください」と、何もしない行を説明する羽目になっていた（Day 5 の verifier の指摘）。
  `poetry run pytest` 122 passed、black・flake8 は config.py で rc=0。reader-tree は `loop_runner.py fix-step 5 2` で Day 5 Step 2 の commit を書き換えた。
  day-budget の `lines`（空でない行を数える）は 11 のまま。
- F1（ログイン後の `next`）: `user/login.html` のフォームが `url_for('user.login')` へ POST していて `?next=` を落としていたので、
  `user.login` の「next へ戻す」分岐が画面からは一度も動かなかった（`@login_required` で `/login?next=%2Fprofile` へ送られた人が、
  ログイン後に `/` へ行く）。action に `next=request.args.get('next')` を付けた（next が無ければ `url_for` は `?next=` を付けない）。
  あわせて `redirect(next_page)` が外のサイトの URL も通していた（オープンリダイレクト）ので、`/` で始まり・`urlsplit` の netloc が空で・
  `\` を含まないときだけ使い、それ以外はトップへ戻す。`urlsplit` はブラウザと同じくタブと改行を捨てて読むので `/\t/evil` も外と判定する。
  テストを先に足して赤を確かめた（`test_login_form_posts_next_back`・`test_login_ignores_external_next` ×7 で 8 failed）。`test_login_redirects_to_next` は
  直接 POST すれば変更前も緑（壊れていたのはフォームと検査の側）。3件とも Day 12。`poetry run pytest` 131 passed・ci-fast rc=0。
  reader-tree は `fix-step 12 1`（user.py）と `fix-step 12 2`（login.html）。Day 12 Step 1 の写経が 9 行増え、見積もりは 128→132 分（了承済みの超過の内）。
- F2（プロフィール編集の名前の重複）: `user.edit_profile` はメールの重複だけを見て、名前の重複を見ていなかった。`user.name` は一意制約なので、
  別の人の名前（例: taro）に変えると `sqlite3.IntegrityError: UNIQUE constraint failed: user.name` で 500 になった。メールの検査と同じ形
  （自分以外に同じ名前の人がいれば flash して編集画面を描き直す）で名前の検査を先に足した。文言は登録の `RegistrationForm.validate_name` と同じ
  「このユーザー名は既に使用されています。」。テストを先に足して赤を確かめた（`test_edit_profile_rejects_duplicate_name` が IntegrityError で 1 failed）。
  scenario を使わず /register で2人作るので Day 13 に置ける。`pytest` 132 passed。reader-tree は `fix-step 13 1`。Day 13 Step 1 の写経が 7 行増え、
  見積もりは 129→132 分（了承済みの超過の内）。管理者のユーザー編集 `user.edit_user`（Day 25）にも同じ欠けがあるが、この修正の範囲外として残した。
- F3（タスク作成の 500・時刻のずれ・例外の文面）: `task.create` はモデルの `validates("description")` が投げる `ValidationError` を受けず、
  説明が 1001 文字だと 500 になった（edit は `except Exception` で rollback して flash する）。create も edit と同じ形（try の中で値を入れて保存し、
  失敗したら rollback して「タスクの作成に失敗しました。」を flash し、フォームを描き直す）にした。`edit` の `updated_at` は `datetime.now()`、
  `toggle_task_complete` などは `datetime.utcnow()` で、Task・User・Project の created_at/updated_at の既定値も `utcnow` なので、`edit` を `utcnow` にそろえた
  （日本時間の機械では edit だけ9時間先の時刻が入っていた）。`toggle_task_complete` は例外の文面を flash に出していたので、「タスクの状態を変更できませんでした。」を
  flash し、文面は `current_app.logger.error` に回した（bulk_complete と同じ形）。テストを先に足して赤を確かめた（3 failed: ValidationError・
  TZ=Asia/Tokyo で updated_at が9時間先・画面に例外の文面）。create は Day 19、edit と toggle は Day 20。説明の上限の validates は Day 20 で入るので、
  create の 500 は Day 20 から起きる。3件のテストはどれも Day 20 に置いた（Day 19 に置くと validates が無く 302 になり verify 19 が落ちた）。`pytest` 135 passed。
  reader-tree は `fix-step 19 2`（create）と `fix-step 20 1`（edit・toggle）。Day 19 Step 2 の写経が 4 行増え、見積もりは 135→137 分（了承済みの超過の内）。
  Day 20 Step 1 は 1 行増え、見積もりの分は変わらない。
- F4（コメントのあるタスク・タスクのあるプロジェクトを消すと失敗する）: `Task.comments` にも `Project.tasks` にも cascade が無く、親を `db.session.delete` すると
  SQLAlchemy は子を消さずに外部キーを NULL にする `UPDATE` を出していた。`comments.task_id` も `task.project_id` も NOT NULL なので IntegrityError になり、
  delete の `except` が rollback して「削除に失敗しました。」を出していた（タスクは Day 23 でコメントが入ってから、プロジェクトは Day 18 の削除のビューからずっと）。
  どちらの関係にも `cascade="all, delete-orphan"` を付けた（プロジェクトを消すとタスクが、タスクを消すとコメントが一緒に消える）。ORM の設定だけで表の定義は変わらないので
  migration は要らない（`task.project_id` の `ondelete="CASCADE"` は SQLite が外部キーを見ないので効いていなかった。DB 側に寄せると reader の migration の鎖を
  書き換えることになるので ORM 側で直した）。他の子も調べた: `project_members` は secondary なので SQLAlchemy が行を消す。時間の記録は表ではなく `task.time_spent` の列。
  ユーザーを消す画面は無いので `User.comments`・`created_tasks` 等は今回触らない。テストを先に足して赤を確かめた（3 failed: 失敗の redirect）。
  `test_delete_project_with_tasks_deletes_its_tasks` は Day 18、コメントの2件は Day 23。`pytest` 138 passed・ci-fast rc=0・verify 16/18/20/23/24 問題 0・
  day-30-end の app/ と app/ は一致。reader-tree は `fix-step 16 3`（project.py）と `fix-step 23 2`（task.py）。どちらも写経が 2 行増え、Day 23 の見積もりは 105→106 分。
  Day 16・23 の教材は新しい day-NN-end から写し直しが要る（replay で落ちる）。

## F1〜F7 の敵対検証で見つけて直した `app/`（2026-11-01）

F1〜F7 を、直した本人と別のエージェントが壊す側から試した（scratchpad の使い捨てテスト、SQLite と PostgreSQL 16）。
F2・F3・F4・F7・F5（読者の render.yaml）は、試した形では壊れなかった。壊れた物と、近くで見つかった 500 を直した。
新しいテストは、直す前のコードの写し（`git archive HEAD`）で 7 件が赤になることを確かめてから入れた。

- F8（F1 の残り・オープンリダイレクト）: `next=////evil.com` は `urlsplit` が netloc を空と読むので検査を通り、ブラウザは `http://evil.com/` へ行った。
  改行を含む `next` は Location の組み立てで `ValueError` になり 500 だった。判定を「`/` で始まる・`//` で始まらない・`\` を含まない・
  `str.isprintable()`（タブ・改行など表示できない文字を含まない）」にして、`urlsplit` の import を消した。初心者に「なぜ断るか」を1行ずつ説明できる形にした。
  テストは `test_login_ignores_external_next` に2つの形を足した（Day 12）。reader-tree は `fix-step 12 1`。
- F9（名前とメールの長さ）: `user.name`・`user.email` は 120 文字の列で、登録の名前だけが `Length(max=50)` を見ていた。プロフィール編集・管理者の編集で
  長い名前を、登録で長いメールを送ると、PostgreSQL が保存で `StringDataRightTruncation` を出して 500 になった（SQLite は長さを見ないのでテストでは見えなかった）。
  edit_profile・edit_user に「名前は50文字以内、メールアドレスは120文字以内」の検査を、`RegistrationForm.email` に `Length(max=120)` を足した。
  テストは `test_edit_profile_rejects_too_long_name`・`test_register_rejects_too_long_email`（Day 13）。reader-tree は `fix-step 11 1`（forms/user.py）・`fix-step 13 1`・`fix-step 25 1`。
- F10（F2 で残した管理者の編集の名前の重複）: `user.edit_user` に edit_profile と同じ名前の重複検査を足した（`test_admin_edit_user_rejects_duplicate_name`、Day 25。F9 と同じ `fix-step 25 1`）。
- F11（F6 の退行と検索の 500）: `date_to=9999-12-31` は「翌日の 0 時」を作るときに `OverflowError` で 500 になった（F6 で入った退行）。
  `datetime.combine(終了日, time.max)` 以下で比べる形にした。URL を手で書き換えた `priority=abc` は `int()` で、`status=xyz` は PostgreSQL の enum で 500 になったので、
  検索の前に `form.validate()` を通す（選択肢に無い値・読めない日付は検索しない）。GET で何も保存しないので `meta={"csrf": False}` にした。
  Day 27 の写経は 200 行の上限ちょうど（コメントを詰めた）。テストは2本（Day 27）。reader-tree は `fix-step 27 2`。Day 27 はまだ教材が無いので、写し直しは無い。
- テスト `test_keyword_ignores_case_with_ilike` は SQL に `lower(` があることを見ていたが、PostgreSQL では `ILIKE` がそのまま出るので落ちた。どちらも受けるようにした。
  リポジトリの全テストを PostgreSQL 16 に向けた写しで回し、151 passed。

残した物（直していない。局長確認に載せる）:

- `datetime.utcnow()` は Python 3.12 から非推奨で、pytest で 1,229 件の警告が出る。`Comment` だけ `datetime.now`（その機械の時刻）で、他は UTC。
  直すと Day 8〜29 の多くの写経が変わる。
- 検索のキーワードの `%`・`_` はそのまま LIKE の記号として効く（全件に当たる）。500 にはならない。
- 名前の重複検査と保存の間に別の人が同じ名前を取ると、一意制約で 500 になる余地がある（同時に操作したときだけ）。

## 旧教材の削除（2026-11-01）

完了の定義 §2 の5。`material/` 直下の旧形式の教材 32 本（21日版の各 Day・入門ガイド・FAQ・改善メモなど）を削除した。
どれも今の `app/` と合わず、新しい教材の材料にもしていない（AGENTS.md の決まり）。`material/sample/` の PDF と md は prompt が参照するので残した。
参照の後始末: AGENTS.md の該当行（と写しの .gemini・.github の2本）、`stale-allowlist.txt` の4項目、`generate_pdf.sh`・`generate_html.sh` の使い方の例。
`check-stale-refs.sh`・`check-root-triage.sh`・`sync-ai-rules.sh --check` は緑。

## 通し読み（Gate 3）で見つけた `app/` の残り（2026-11-01）

- `CommentEditForm.cancel`（`SubmitField`）を消した。編集画面は「キャンセル」をリンク（タスク詳細へ戻る）で出していて、この欄はどこにも描かれず、
  `edit_comment` も読んでいなかった。Day 23 の本文は「cancel が届いたら保存せずに戻る」と、実装の無い動きを約束していた（通し読みの指摘）。
  使っていない欄なので消した（決定「残骸は消す」）。pytest 151 passed・ci-fast rc=0・check_day_budget 緑。reader-tree は Day 23 の forms/comment.py の Step を fix-step で直した。
- プロジェクト詳細の削除の確認の文（`project/detail.html`）が「タスクがあるプロジェクトは削除できません。」のままだった。F4 で `Project.tasks` に
  cascade を付けてからは、タスクとコメントも一緒に消える。押した人が「消えない」と思って押すと、タスクが消える。文を
  「このプロジェクトを、中のタスクも一緒に削除します。取り消せません。」にした（通し読みの指摘）。コメントを書かないのは、Day 22 の時点ではまだコメントの表が無いため（2回目の通し読みの指摘。タスクを消せばコメントも Day 23 の cascade で消える）。行数は変わらない。reader-tree は Day 22 Step 3 を fix-step で直した。

## 自己レビュー（敵対レビュー）で見つけて、直さずに残した物（2026-11-01）

- PostgreSQL で `flask db downgrade` すると、day16 の migration は `task` の表を消すが、`taskstatus` の型（enum）は消さない。
  そのあと upgrade し直すと型が既にあって止まる見込み（SQL の出力で確かめた。実際の PostgreSQL での再 upgrade は未確認）。
  migration は読者が `flask db migrate` で作る物と同じにしておく（day-30-end と差 0）ため、手で書き足していない。downgrade は教材で教えず、`.claude/settings.json` でも止めている。
- 検索で URL を手で書き換えた値（選択肢に無い値・読めない日付・101 文字以上のキーワード）は、検索せずに「検索結果が見つかりませんでした」を出す。
  入力の誤りだとは表示しない。表示を足すと Day 27 の写経が 200 行の上限を超えるので、足していない。普通の画面操作では起きない。
- `test_value_outside_the_choices_shows_form_without_search` の `status=xyz` は、SQLite では `validate()` が無くても通る
  （SQLite は 'xyz' を文字列として比べて 0 件になる）。500 になるのは PostgreSQL だけ。`priority=abc`・`date_from=abc` は `validate()` を外すと落ちることを確かめた。
- `user.edit_user` のメールの重複検査のコメントが「（自分以外）」のままで、すぐ上の名前の検査の「（編集される人以外）」と食い違っていた。
  管理者が他の人を編集する画面なので「編集される人以外」が正しい。コメントだけを直した（code-review の指摘 #2、P2）。
  同じ指摘の #1（名前50文字・メール120文字の検査が edit_profile と edit_user の2か所にある）は直していない。写経する読者が追いやすい形を保ち、
  抽象にするのは編集画面が3つ目になったとき（code-design の §0）。
- プロジェクト一覧の削除（`project/list.html`）の確認の文も「本当に削除しますか？」のままで、タスクも一緒に消えることを知らせていなかった
  （注釈つきの証拠を撮ったときに見つけた）。詳細画面と同じ「このプロジェクトを、中のタスクも一緒に削除します。取り消せません。」にそろえた。reader-tree は fix-step 18 6。

## 監査役の指摘で足したテストと、直したコメント（2026-11-01）

- `tests/test_boundaries.py` を足した（hm-test-auditor の指摘）。名前50文字・メール120文字の両側（ちょうどなら保存・1つ越えたら断る）を
  プロフィール編集・管理者の編集・登録で押さえ、`status=xyz` などは task の表を読む SQL が流れないことで確かめる（SQLite では件数で区別できないため）。
  削除の確認の文（一覧・詳細）、`CommentEditForm` に cancel が無いこと、migrations の連鎖とモデルの差が無いこと（空の SQLite に upgrade して compare_metadata）も押さえた。
  直す前のコード（origin/ccr-2d4474a7-dcepn3）では 22 件中 15 件が落ち、境目を1つずらした6通りの書き換えでもそれぞれ1〜3件が落ちることを確かめた。
- 長さの検査のコメントが「名前の列は50文字」と読めた（名前の列は String(120)。50文字は登録画面に合わせた上限）。
  「名前は登録画面と同じ50文字まで。メールは列の長さの120文字まで。列より長い値は PostgreSQL が保存のときに断って 500 になる」に直した（Critic の指摘）。
- F12（hm-breaker の指摘、2026-11-01）: 登録画面で、名前の最後に空白を付けると重複の検査をすり抜け、保存のときに空白が落ちて
  表の「同じ名前は1人だけ」に当たり 500 になった。メールの `İ` のように小文字にすると長くなる文字は、長さの検査を通ってから
  121 文字以上になり、PostgreSQL で 500 になった。`RegistrationForm` の name・email に WTForms の `filters` を付け、
  保存と同じ値（空白を落とした名前・小文字のメール）で長さと重複を見るようにした。テストは Day 13 の2本
  （`test_register_refuses_name_that_matches_after_strip`・`test_register_counts_email_length_after_lower`。直す前のコードではどちらも落ちる）。reader-tree は fix-step 11 1。
- 同じ hm-breaker の指摘のうち、NUL 文字（`\x00`）で PostgreSQL が 500 になる件（前からある）と、PostgreSQL で day16 より前へ
  downgrade してから upgrade し直すと Enum の型が残っていて止まる件は、この PR では直さず PR #144 の「局長確認:」の 16・17 に載せた。

## 不具合16（NUL・制御文字で画面が落ちる）を入口で断る（2026-11-04、fix/16-reject-nul-at-entry）

issue #147 の決定どおり「入口で拒否」にした。SQLite は `\x00` をそのまま保存・検索するのでテストでは見えないが、
PostgreSQL は文字列の値に `\x00` を受け付けず、登録・プロジェクト作成・コメント・検索の問い合わせが 500 になった
（`\x00` 入りの名前で登録すると SQLite では 302 で保存されることを写経ツリーではなく実 `app/` で確かめた）。

- 直し方: `app/forms/validators.py`（新規・配布）に `AppForm(FlaskForm)` を置き、`validate()` の末尾で
  文字の欄（`data` が `str` の欄）の制御文字（Unicode の `Cc`。タブ・改行・復帰は複数行の欄の普通の入力なので通す）を
  「使えない文字が入っています。」で断る共通の仕組みにした。`app/forms/` の 8 クラス全部が `FlaskForm` ではなく `AppForm` を継承する。
  欄ごとの validators に1つずつ付ける形にしなかったのは、欄を足すたびに付け忘れられるため（欄単位ではなくフォーム単位の共通機構）。
  既存の欄の決まり（`DataRequired`・`Length`・`Email` など）・`validate_欄の名前`・CSRF・SelectField の choices 検査は `super().validate()` が先に動くので変わらない。
  写経の行数は1行も増えていない（読み込み行とクラスの継承行の置き換えだけ。Day 27 の写経は上限の 200 行ちょうどのまま）。
- 教材: `AppForm` を読み込み・継承する形に Day 11・15・16・23・26・27 のコードブロックを写し直し、
  Day 11 は「`forms` フォルダを自分で作る」→「`validators.py` が最初から入っている」に手順を変えた。
  Day 19・24 の「よくあるエラー」表・Day 12・21 の言及・用語集（appendix_02）の `FlaskForm` 表記も `AppForm` にそろえた。
- 日割り: `app/forms/validators.py` は distributed（配布・used_from_day=11）。scaffold-manifest にも「配布」で足した
  （glob の `app/**` は写経なので path のエントリで上書き）。test_markers に5本（Day 13・18・18・24・27）。plan30 の TEST_DAY も同じ Day に足した。
- テスト: `test_boundaries.py` に5本。登録（Day 13）・プロジェクト作成（Day 18。断る方と、説明欄の改行・タブは通す方）・
  コメント（Day 24）・検索フォーム（Day 27）。直す前のコードでは登録の5件・プロジェクト・コメント・検索のフォーム単位が落ちる。
- reader-tree: フォームの継承行が変わったので、Day 11（user.py の import と LoginForm・RegistrationForm・PasswordChangeForm）・
  Day 15（project.py）・Day 16（task.py）・Day 23（comment.py）・Day 26（time_tracking.py）・Day 27（search.py）の
  fix-step が要る。scaffold（Day0）には `app/forms/validators.py` を配る。

残した物（この PR では直していない。局長確認に載せる）:

- フォームを通らない経路は今回の仕組みでは断れない。`edit_profile`（Day 13）と `edit_user`（Day 25）は `request.form.get(...)` を
  直接読んで保存し、タスク一覧（Day 21）とユーザー一覧（Day 25）の `keyword` は `request.args.get("keyword")` を LIKE の
  パターンに入れる。`\x00` を入れると PostgreSQL ではまだ 500 になる。フォームの検証層とは別の層なので、入口で断る共通の
  仕組み（例: 値を見る小さな関数）を組織決定してから足す。
- `PasswordField` の値も制御文字で断る。`generate_password_hash` は `\x00` を通すので、SQLite では制御文字入りの
  パスワードが保存できていた。PostgreSQL でもハッシュ後は平文が DB に行かないため落ちないが、入口でそろえた。

## v0.2 権限・画面の不整合の修正（2026-11-08・R1 で発見。計画承認後に実施）

R1（画面マトリクス `docs/design/screen-matrix.md`）で見つかった権限と画面の不整合 F-1〜F-5 を直した。
S1〜S21 の外で振る舞いが変わるので記録する。

- **register に is_authenticated ガードが無い**（F-1）: ログイン中でも登録画面が出た。`login` と同じ 2 行を先頭に足し、ログイン中は `main.index` へ送る。
- **list_projects が管理者にも自分のプロジェクトしか出さない**（F-2）: 管理者は詳細・編集・削除ができるのに一覧からたどれなかった。`_accessible_projects`（task.py）と同じく、`is_admin` では絞り込みを飛ばす形にした。
- **project/detail・list が編集・削除ボタンを無条件に出していた**（F-3）: 非作成者メンバーは押すと拒否されるだけのボタンが見えた。`{% if current_user.is_admin or project.created_by == current_user.id %}` で囲み、サーバーの `edit`・`delete` と同じ条件で出す。
- **task/detail のコメント削除ボタンが can_delete とずれていた**（F-4）: テンプレは「作者・管理者」、サーバは「作者・タスク作成者・管理者」。`comment.can_edit(current_user)`・`comment.can_delete(current_user)` をテンプレから直接呼ぶ形にして、見せる側と止める側を同一条件にした。
- **非メンバーを担当者にできる**（F-5）: `_task_form` は全アクティブユーザーを choices に入れ、非メンバーはタスクを開けない。`create`・`edit` で `validate_on_submit` 後に `project.is_member(assignee) or is_admin` を確かめ、違えばフラッシュしてフォームに戻す。project_id=0 が create で DB に入る道もこれで閉じた。
- **F-6（権限なしの UX が abort(403) と flash+redirect で不統一）は未修正**: 統一方向は教材設計の判断（v0.2 デザイン工程で決める）。screen-matrix.md に記録。
- 教材: day13（register ブロックと説明）・day17（list_projects ブロックと説明2節）・day18（list.html ボタン 10 行・足し方表・説明）・day19（create ブロック 24 行・説明）・day20（edit ブロック・説明）・day22（detail.html ボタン 9 行・説明）・day24（コメントの if ブロック・表・説明）を写し直した。
- テスト: 8 本追加。register 送り返し・管理者/メンバーの一覧・非作成者メンバーのボタン非表示・タスク作成者の他人コメント削除ボタン・非メンバー担当者の拒否（create/edit）・メンバー/管理者担当者の受理。195 passed。
- reader-tree: 上記 Day の fix-step が要る（build/ はこの機械に未構築。roadmap の手順で再構築した後に verify N で確かめる）。

## v0.2 デザインの実装 R3a（2026-11-08・Claude Design のリデザインを app/ に入れた）

ユーザーの指示で Claude Design（`docs/design/claude-design/`）で描いた画面に合わせ、見た目を変えた。決め方の理由は `docs/design/design-spec.md` の §10・§11。

- **配布物を足した**: `app/static/tokens.css`（色・角丸・影の変数、Bootstrap の上書き、意味のある class。scaffold-manifest で配布、day-budget の distributed に used_from_day 6）。
- **base.html（配布の骨組み）**: 読み込みを2行（Bootstrap Icons 1.11.3・`url_for('static', filename='tokens.css')`）足し、ナビを白（`navbar-light rc-navbar`）、ロゴの ` Clone` を `brand-mark`、中身の器を `<main>`、flash を `flash-area`、フッターを `rc-footer` にした。学習者が打つナビの項目の行は中身を変えていない。行が2つ増えたので Day10・12・14・21・25・29 の range を2ずつずらした（plan30.py・day-budget.json）。
- **errors/error.html（配布）**: `error-page` の形。h1 の文字（`404 ページが見つかりません`）は Day7・8 の確認ポイントのため変えていない。
- **学習者が書くテンプレート29本**: 行の並びを保ったまま class を付け替えた（`container mt-4`→`page`、見出し→`page-title`、表→`table-card`・`detail-table`、フォーム→`form-card`、`badge bg-*`→`status-badge status-*` など）。行が変わったのは dashboard/index.html（統計カードをアイコン付きに。+6行）と project/members.html（空行を h1「メンバー」に。+1行）だけ。
- **表示が変わった所（振る舞いは変えていない）**:
  - プロジェクト詳細の状態のバッジが `project.status` の生の値（`active`）から「進行中／完了」になった（一覧と同じ表記）。
  - 期限切れの行の色を Bootstrap の `table-danger` から `row-overdue`（薄い赤）に、作業中の印を黄色の badge から `doing-mark` の文字にした。
  - 名前の頭文字の丸（`user-avatar`）をメンバー・ユーザー一覧・コメント・ユーザー詳細に出す（`name[0]`）。
- テスト: `test_routes.py` のダッシュボードの見出しの文字列を新しい class に合わせた。195 passed。
- 教材: 各 Day のテンプレートのブロックを写し直し（replay で照合）、Day03（配布の base.html を読む節）・Day06・Day13〜29 の class の説明、Day01 の完成品ツアー、Day30 の着せ替えの Step を書いた。画像はアプリの画面を新しいデザインで撮り直した。
- 入れていない物: HTMX（Day29 の案A）、F-6、配布の Jinja マクロ（`docs/design/components/` は設計物として残す）。

### デザインの詰め直し（2026-11-08。design-spec §12）

- tokens.css を詰め直した版に置き換えた（赤は操作・現在地・ブランドの印だけ、点付きの状態の札と縁取りの属性の札、AA のコントラスト、スマートフォン幅の組み替え、全画面の審査の44件）。
- base.html: `<body>` を `<body data-endpoint="{{ request.endpoint or '' }}">` にした（配布の行。ナビの現在地の印に使う）。
- テンプレートは同じ行の中の付け替え（編集ボタンを `btn-outline-secondary`、役割の札を `status-info`、操作の列の `td` に `text-end`、レポートの表を `stat-table`、タスク詳細の表に `detail-aside`、プロジェクト詳細の帯に `progress-labeled` など）。
  行が変わったのは dashboard/index.html だけ（完了率のカード +7、浮いていたリンクの行を見出しの右へ移して −2。合計 57 行）。
- 表示の変更: ダッシュボードの「あなたのタスク」の右端にプロジェクト名と状態の札を並べる。作業時間の「クイック記録」のボタンを緑から灰色の枠にした。
- テスト: 195 passed。reader-tree を組み直して replay --all は全 Day・付録で問題 0。

### F-6 権限なしの UX の統一（2026-11-09。design-spec §6）

- 画面を開く拒否は `abort(403)` の 403 ページ、処理（POST）の拒否は flash＋redirect にそろえた。
- 403 にした所: `project.detail`・`project.edit`・`project.members`・`task.detail`・`task.edit`・`task.time_tracking`・`comment.edit_comment`・`user.list_users`。
  `user.edit_user` は flash と 403 が同時に出ていたので flash を外した（403 ページの文だけにする）。
- flash のまま: プロジェクトとタスクの削除、完了の切り替え、メンバーの追加・削除、コメントの投稿・削除、クイック記録、タイマー。
- `abort` の import を project.py・task.py・comment.py に足した（project.py と comment.py は同じ行の中、task.py は括弧の中に1行）。
- テスト: `tests/test_permission_ux.py`（GET の 403 を Day ごとに7本と、POST の拒否が flash＋302 の1本）。古い2本（task.detail と /users の redirect）を 403 に書き換えた。202 passed。
- 教材: Day07（403 を最初に使う Day を 25 から 17 へ）・17・18・19・20・22・24・25・26・30 のブロックと説明、画像の撮り直し。

## v0.2.1 動作確認で見つかったコメント・絵文字・日時の直し（2026-11-22、#182・#188）

読み手に写させる `app/` の中に、作者の編集メモ・英語のコメント・画面に出る絵文字・基準のずれる日時が残っていた。
実機の動作確認（v0.2.1）で見つかった分を直した。どれも振る舞いを変えないか、変わっても読み手の見える表示だけの変更。

- `app/__init__.py`（Day 10 で読者が書く `load_user`）: `（重複除去）` の編集メモを外した。
- `app/routes/user.py`（Day 13）: `# テスト用エイリアス` は誤り（テストはこの URL を使っていない）。`# 別名の URL` に直した。
- `app/models/task.py`（Day 15）: 英語のコメントを日本語に直した。
- `app/forms/task.py`（Day 16）: 期限のエラーの文は「現在日付より後」だったが、実際は今日の期限は通る。文を「今日以降の日付」に合わせた。
- `app/models/comment.py`（Day 23）: `datetime.now` を他のモデルと同じ `datetime.utcnow` にそろえた。DB の列の既定は Python 側の default で、migration（`day23_day_23.py`）は `sa.DateTime()` だけなので移行ファイルは要らない。
- `app/forms/comment.py`（Day 23）・`app/forms/search.py`（Day 27）・`app/routes/comment.py`（Day 24）: ボタン「✅ 更新」・選択肢「✅ 完了」・通知「✅ コメントを更新しました！」から「✅ 」を外した。ほかの絵文字（📋・🔄・❌ など）はこの範囲に含めない。
- テスト: `poetry run pytest` 202 passed（文面の変化を見るテストへの影響なし）。
