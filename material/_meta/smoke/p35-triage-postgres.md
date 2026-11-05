# Phase 3.5 壊れの仕分け: PostgreSQL 16 での確認（2026-10-30）

修正後の app を PostgreSQL でも動かし、SQLite のテストでは見えない壊れが無いかを見た。

- 対象: `git archive`（366686f 相当。/health と一括完了の修正を含む）のコピー。作業ツリーでは実行していない
- DB: `/usr/lib/postgresql/16/bin` の pg_ctl で scratchpad に立てたもの（port 55432、DB `w2_pg` を新しく作成）。
  `DATABASE_URL=postgresql://postgres@127.0.0.1:55432/w2_pg`（app が `postgresql+psycopg://` に正規化。driver=psycopg を確認）
- 終わった後、自分で起動した postgres（PID 14059）を `pg_ctl stop` で止め、`ps` で消えたことを確かめた

| 手順 | 結果 |
|---|---|
| `flask db upgrade` | `Running upgrade -> a746d6870e5f` |
| `flask seed` | シードデータを作成 |
| `GET /health` | 200 `{"status": "ok"}` |
| 全 GET ルートを admin・user1・user2 で開く（`tests/test_pages.py` と同じ見方、102リクエスト） | 500 は0件。テンプレの未定義参照は CSRF を切った設定でだけ出る `csrf_token` の2件のみ。403 はユーザー編集の権限どおり |
| 絞り込み付きの GET（`/users?role=…&status=…`、`/tasks/?status=…&priority=…`、`/search/?…`、`/search/quick?q=a`） | すべて 200 |
| `POST /tasks/bulk-complete`（task_ids=["1","2"]） | **修正前は `operator does not exist: integer = character varying` で失敗**。`getlist(..., type=int)` にした後（078b346）は task 2 が done |
| `POST /tasks/1/start`・`/stop`・`/quick-time`（minutes=30）・`/comments/add` | どれも 302。同じ DB を app の engine で select して、task 1 の time_spent が分で増え（60.0）、comments に行が入った（3件）ことを確かめた |
