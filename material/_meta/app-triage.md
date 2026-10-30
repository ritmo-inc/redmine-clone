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
