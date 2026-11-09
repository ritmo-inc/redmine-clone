# day-budget の数え直しの道具（まとめ役だけが使う）

`material/_meta/day-budget.json`（30日の日割り）を、作業ツリーの実ファイルから数え直す道具。Phase 3.6b で作り、
前のセッションの scratchpad にしか無かったものを原形のまま移した（整形しない。black・isort・flake8・mypy は scripts/loop-runner を外している）。

| ファイル | 中身 |
|---|---|
| `plan30.py` | 各 Day のファイルと書く場所（unit = 関数・クラス名、range = 行の範囲）、テストの Day（`TEST_DAY`） |
| `gen30.py` | plan30 と作業ツリーから day-budget.json の形を組み立てる。`python3 gen30.py <repo> <出力.json>` |
| `remark.py` | tests の `@pytest.mark.day(N)` を `TEST_DAY` に合わせて書き換える。`python3 remark.py <repo>` |

**gen30.py の出力を day-budget.json へ丸ごと写さない。** 出力には Day ごとの `checks` が無く、`over` の `approved` が
false に戻る（2026-10-31 のユーザー了承「2時間になってもいいから30日に収めよう」が消える）。今の day-budget.json と出力を
比べ、行数・range・`meta.totals` の差だけを手で写す。2026-10-31 に移した直後に回すと、差は `checks` の欠落・
`approved`/`approval`・`meta.repo_head` だけだった（app/ を変えていなければ他の差は出ない）。

使う場面: `app/` を直して行数や関数の位置が変わったとき（parallel-protocol.md §2 の fix-step の前）。
写した後は `python3 scripts/curriculum-qa/check_day_budget.py` が rc=0 になることを確かめる。
