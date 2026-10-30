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

決定: **Python は `>=3.14,<3.15`**、**Poetry は 2.5.1**（lock を作った版。手元・CI・Render で同じ1版にする）。

| 対象 | 処置 | 理由 | Workdock との差 | 教材の Day | 量予算への影響 | 配布の区分 |
|---|---|---|---|---|---|---|
| `pyproject.toml` の `python` | `"3.11.11"` → `">=3.14,<3.15"` | python.org の Windows / macOS インストーラが今も出ているのは 3.14 と 3.15 だけ。3.11 は 3.11.9、3.12 は 3.12.10、3.13 は 3.13.17 でインストーラが止まり、3.11.11 はソースだけ。完全未経験者がインストーラで入れてパッチを上げていけるのは 3.14 | なし | Day1（インストール） | なし | 写経か配布かは Phase 3.7 |
| `pyproject.toml` の `sqlalchemy` | `^2.0.28` → `>=2.0.55,<2.1` | 今の lock の 2.0.40 は 3.14 で `create_app()` が TypeError（`sqlalchemy/util/typing.py` の make_union_type。survey-prod-env の s1）。2.0.41 から 3.14 対応。2.1 は `postgresql://` の既定ドライバが psycopg に変わるので、2.0 系に留めてドライバは URL で明示する | なし | — | なし | 同上 |
| `poetry.lock` | Poetry 2.5.1 で `poetry lock --regenerate` | `--regenerate` なしでは 2.0.40 と markupsafe 3.0.2（cp314 の wheel 無し）が残る。lock-version 2.1 は Render 既定の Poetry 2.1.3 でも `poetry check --lock` rc=0 | なし | — | なし | 配布 |
| `mypy.ini` の `python_version` | 3.11 → 3.14 | mypy 1.20.2 で ci-fast rc=0 | なし | — | なし | 除外（lint の設定は教材に載せない） |
| `.github/workflows/ci.yml` | matrix を `"3.14"`、Poetry を `--version 2.5.1` で固定 | 公式インストーラ（install.python-poetry.org）は `--version` か環境変数 `POETRY_VERSION` を読む（スクリプトの :876,:922 を確認） | なし | — | なし | 除外 |
| `.tool-versions` | `python 3.14.6` / `poetry 2.5.1` | 手元で検証した版。Render の `PYTHON_VERSION`（パッチまで必須）を決めたら同じ値に合わせる | なし | — | なし | 除外 |
| `render.yaml` の `PYTHON_VERSION`・`POETRY_VERSION` | **この書き手は触らない**（C-PROD の書き手3） | Render は `POETRY_VERSION` で版を変えられ、既定はサービスの作成日で 2.1.3 / 1.7.1 / 1.x と変わる。既存サービスの作成日は見えないので、2.5.1 を明示する | — | — | — | — |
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

- エラー文にはスキームだけを出し、URL のパスワードは出さない（テストあり）。
- URL を決める順: `config_object` の `SQLALCHEMY_DATABASE_URI` → 環境変数 `DATABASE_URL` → 既定の SQLite。config で渡した URL も同じ規則を通す（`config.Config` は `DATABASE_URL` をそのまま持つので、規則を1か所にするため）。修正前の `if app.testing:` 分岐は `config_object` を当てる前に評価されて常に偽だったので削除した。
- `instance/` の作成: `create_app(config_object=None, instance_path=None)` に引数を足し、`Flask(__name__, instance_path=...)` と `app.instance_path` に寄せた（テストは tmp_path を渡すので、作業ツリーの `instance/` に触れない）。`os.makedirs(app.instance_path, exist_ok=True)` は URL の種類にかかわらず毎回行う（Postgres のときも空の `instance/` ができるだけで害は無い）。`instance/` を作る経路はほかに2つある（`LogManager.setup_logging` の `instance/logs`。TESTING でも debug でもないとき。Flask-SQLAlchemy 自身の makedirs。相対パスの SQLite のときだけ）。そのためテストは debug=True（LogManager が動かない）でも `site.db` を作れることを見る。
- ドライバを psycopg 3 にした理由: (1) SQLAlchemy 2.0 は `postgresql://` の既定を psycopg2 とし、2.1 は psycopg に変えた。`+psycopg` を URL に明示すれば 2.0 でも 2.1 でも同じ挙動になる。(2) psycopg-binary 3.3.6 は cp314 の wheel が win_amd64・macOS arm64 / x86_64・manylinux x86_64 にそろっている（C コンパイラ無しで入る）。(3) SQLAlchemy の extras ではなく `psycopg = {extras = ["binary"], …}` と直接書くほうが、pyproject を読んだ学習者に何が入るかが見える。Render は `--only main` で入れるので dev group には置かない。

| 対象 | 処置 | 理由 | Workdock との差 | 教材の Day | 量予算への影響 | 配布の区分 |
|---|---|---|---|---|---|---|
| `app/__init__.py` の DB 設定ブロック | 実装（上の規則） | 上記 | なし | 設定を教える Day（Phase 3.6 で確定） | `normalize_database_url` が約25行増える。教材で全部を写経させるか、Postgres の分岐を配布に回すかは Phase 3.6 で決める | 写経 |
| `init_db.py` | seed 専用に書き直し（create_all・SQLite の強制・空ファイル作成を削除） | テーブルは `flask db upgrade` だけが作る。中身は `flask seed` と同じ `seed_test_data()` で二重になっている。ルート直下の仕分け（survey-root-files）は削除を提案しており、render.yaml の build 6行目の置き換えと一緒に、残すか消すかをルート直下の表で決める | なし | — | — | ルート直下の表で決める |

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
| `pytest.ini` | `[tool:pytest]` → `[pytest]`、`python_paths` → `pythonpath`、`--strict-markers` と `day(n)` マーカーを登録、DeprecationWarning を隠す filterwarnings を削除 | `[pytest]` 節が無いと pytest は pytest.ini を「空の設定」として採用し、中身も pyproject の設定も全部無効になっていた | なし | — | — | 未決（Phase 3.7） |
| `pyproject.toml` の `[tool.pytest.ini_options]` | 削除 | pytest.ini が優先されて読まれない死に設定 | なし | — | — | — |
| `tests/test_database_config.py` | 追加（12件） | 上の正規化規則と `instance/` の作成を、設定の文字列ではなく engine・dialect・`create_engine` まで確かめる。変異（ドライバ名を psycopg2 に、makedirs を削除、修正前の `app/__init__.py`）でそれぞれ赤になることを確認 | なし | 設定を教える Day（`@pytest.mark.day` は Phase 3.6 で付ける） | — | 除外 |

## DB の作り方（Phase 3.5 で実施）

| 対象 | 処置 | 理由 | Workdock との差 | 教材の Day | 量予算への影響 | 配布の区分 |
|---|---|---|---|---|---|---|
| `Migrate()` | `Migrate(render_as_batch=True)` | SQLite は ALTER TABLE でできることが少ないので、列の変更を「作り直してコピー」の形で生成させる（`migrations/env.py` の configure_args 経由で効く） | なし | モデルを初めて作る Day | 1行 | 写経 |
| `.gitignore` の `migrations/*` | `!migrations/versions/` を足す | versions/ が除外され、migration が1本も commit されていなかった | なし | — | — | — |
| `migrations/versions/a746d6870e5f_…` | 作業用の初回 migration を追加（Phase 4 で Day ごとの連鎖に置き換える） | autogenerate のままだと、モデルの `ForeignKey(use_alter=True)` を `op.create_table` が作らず、PostgreSQL で外部キーが6本抜けた（`flask db check` rc=1、psql で4本）。参照先を先に作る順に並べ、user ↔ task の輪の `user.run_task_id` だけ後から `batch_alter_table` で足した（10本） | なし | — | Day ごとの連鎖にするとき、use_alter をモデルから外すか（輪は user ↔ task の1か所だけ）を決める | 写経（Day ごとの連鎖になった後） |
