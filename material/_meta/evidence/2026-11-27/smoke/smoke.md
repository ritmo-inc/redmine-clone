# Smoke test (release)
- Commit: a0e6609 (origin/develop, detached worktree /home/user/wt-devzip). git status clean (no tracked edits).
- Env: Python 3.14.6, `flask --app app` via worktree .venv; throwaway SQLite smoke.db; `db upgrade` + `seed` OK; port 5077.
- Login: admin@example.com / Admin123! (seed.py). Viewport 1280x800 @2x, video smoke.webm.

| # | Step | Result | HTTP | File |
|---|---|---|---|---|
| 1 | GET /login | PASS | 200 | 01_login.png |
| 2 | Login as admin | PASS (POST 302 -> / "Redmine Clone") | 302, 200 | 02_dashboard.png |
| 3 | Project list /projects/ | PASS | 200 | 03_projects.png |
| 4 | Project detail /projects/1/ | PASS | 200 | 04_project_detail.png |
| 5 | Task list /tasks/ | PASS | 200 | 05_tasks.png |
| 6 | Task detail /tasks/3/ | PASS | 200 | 06_task_detail.png |
| 7 | Create task "リリース確認のタスク" (project: テストプロジェクト1) | PASS: POST /tasks/create/ 302 -> /tasks/4/, title shown; also in list | 302, 200 | 07/08/09 png |
| 8 | Logout | PASS: GET /logout 302 -> /login | 302, 200 | 10_after_logout.png |
| 9 | GET /health | PASS | 200 `{"status":"ok"}` | - |

Notes
- First attempt of step 7 failed only because my script did not select the required project (form validation "This field is required."); rerun with project selected passed. Evidence is from the rerun.
- Console: 33x `Failed to load resource: net::ERR_TUNNEL_CONNECTION_FAILED` = CDN assets (Bootstrap etc.) blocked by sandbox proxy; pages render unstyled/partly styled. No pageerror, no HTTP >=400 responses in browser.
- Flask log: 0 responses with 5xx, no tracebacks/ERROR lines (flask.log).
- Extra: run-log.txt (script output), smoke.js (script).
