# 全検査の記録（2026-11-01、HEAD fae83c5）

draft PR #145（`claude/redmine-clone-teaching-material-ewgl8o`）の審査依頼の前に、作業ツリーに未 commit の変更が無い状態で回した。
環境は `scripts/loop-runner/env314.sh`（Python 3.14.6・Poetry 2.5.1）。reader-tree はこのコンテナで作り直した物（roadmap.md の手順）。

| 検査 | コマンド | 結果 |
|---|---|---|
| テスト | `poetry run pytest -q` | 154 passed（rc=0） |
| 速い検査 | `bash script/ci-fast.sh` | rc=0（black・isort・flake8・mypy） |
| 文章の lint | `npx textlint "material/30days-curriculum/**/*.md"` | rc=0 |
| 教材の品質（全体） | `bash scripts/curriculum-qa/check_quality.sh material/30days-curriculum/` | rc=0 |
| writing-lint | `python3 scripts/curriculum-qa/run_writing_lint.py material/30days-curriculum/` | rc=0（FATAL 0 / 未処置 0 / stale 0） |
| 日割り | `python3 scripts/curriculum-qa/check_day_budget.py` | rc=0（了承済みの超過 14 件を除いて上限内） |
| 写経の照合 | `python3 scripts/loop-runner/loop_runner.py replay --all` | rc=0（Day01〜30 と付録で問題 0） |
| Day ごとの起動 | `loop_runner.py --python <reader-tree の python> verify N`（N=4〜29） | 26 本とも問題 0 |
| 古い記述 | `bash scripts/check-stale-refs.sh` | rc=0 |
| ルート直下の仕分け | `bash scripts/check-root-triage.sh` | rc=0 |
| AI 向けの写し | `bash scripts/sync-ai-rules.sh --check` | rc=0 |
| 販売 ZIP | `make zip-export` を2回 | rc=0。どちらも Day0 のツリー（13 ファイル）と1バイトも違わない |

ほかに、この日に確かめたこと:

- day-30-end の `app/` と作業ツリーの差は 0（`tests/` は読者に配らないので reader-tree に無い）
- migrations（day09〜day23）は SQLite と PostgreSQL 16 の空の DB で `flask db upgrade` → `flask db check`（No new upgrade operations detected）→ `flask seed` が通る。PostgreSQL の外部キーはモデルの8本と一致
- テストを PostgreSQL 16 に向けた写しで回し、全件通った（151 件の時点）
- 予備知識の無い読み手による通し読みを2回（Day1〜8・9〜15・16〜23・24〜30＋付録）。1回目 BLOCKER 5件、2回目 BLOCKER 1件。どれも直した

まだ確かめていないこと: Render・Windows・macOS の実物での手順（アカウントと機械が要る）。直した後の3回目の通し読み。
