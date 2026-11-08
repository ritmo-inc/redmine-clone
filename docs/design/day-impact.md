# Day ごとの影響と余り（R1）

> 生成物。`python3 scripts/design/screen_matrix.py` で作り直す。予算の値は `material/_meta/day-budget.json` の見積もり（実測で直すまでは見積もり）。

## 要約

- リデザインで作り直す Day（ブラウザの画面のスクショがある Day と、完成品ツアーを足す Day01）: **27 Day**（01, 03, 04, 06, 07, 09, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30）
- ブラウザの画面のスクショが無い Day: 01, 02, 05, 08
- 余りが少ない Day（写経の余りが30行未満、または120分超）: **14 Day**（12, 13, 15, 16, 17, 18, 19, 20, 21, 24, 25, 26, 27, 28）
- 本文中の `templates/` の参照が9件以上の Day: 14 Day（06, 12, 13, 17, 18, 19, 20, 21, 22, 24, 25, 26, 29, 30）
- マークアップの増分の上限 = min(写経の行の10%, 200 − 写経の行)（§3.2 の規則②）。R2a のデザイン役にはこの列を渡す

スクショの分け方: ファイル名の先頭が `flask-run`・`flask-shell`・`git-`・`repl-`・`shell-` などのものはターミナルの画面として除いた（一覧は `scripts/design/screen_matrix.py` の `TERMINAL_PREFIXES`）。UI に触れる文は、本文（コードブロックの外）で「ボタン・色・配置・カード・バッジ・アイコン」などに触れる行の数。

## Day ごとの表

| Day | スクショ（全/画面） | UI に触れる行 | `templates/` 参照 | 写経の行（うちテンプレート） | 概念 | ファイル | 分 | 写経の余り | 分の余り | 増分の上限 | 初めて作る画面 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 01 | 4/0 | 4 | 0 | 0（0） | 3 | 0 | 105 | 200 | 15 | 0 | — |
| 02 | 3/0 | 1 | 0 | 0（0） | 3 | 0 | 100 | 200 | 20 | 0 | — |
| 03 | 7/4 | 26 | 6 | 0（0） | 3 | 0 | 105 | 200 | 15 | 0 | — |
| 04 | 3/1 | 1 | 1 | 4（0） | 3 | 1 | 110 | 196 | 10 | 0 | — |
| 05 | 3/0 | 1 | 1 | 26（0） | 3 | 2 | 87 | 174 | 33 | 2 | — |
| 06 | 3/1 | 4 | 11 | 17（7） | 3 | 3 | 84 | 183 | 36 | 1 | `main/index.html` |
| 07 | 4/1 | 2 | 2 | 28（0） | 3 | 2 | 85 | 172 | 35 | 2 | — |
| 08 | 5/0 | 0 | 1 | 61（0） | 3 | 2 | 104 | 139 | 16 | 6 | — |
| 09 | 5/1 | 0 | 0 | 9（0） | 3 | 2 | 117 | 191 | 3 | 0 | — |
| 10 | 8/2 | 1 | 4 | 28（3） | 3 | 3 | 88 | 172 | 32 | 2 | `base.html` |
| 11 | 4/1 | 10 | 1 | 78（0） | 3 | 1 | 107 | 122 | 13 | 7 | — |
| 12 ⚠ | 9/5 | 9 | 9 | 106（24） | 3 | 4 | 132 | 94 | -12 | 10 | `user/login.html` |
| 13 ⚠ | 13/10 | 16 | 19 | 152（72） | 1 | 5 | 135 | 48 | -15 | 15 | `user/edit_profile.html`, `user/password_change.html`, `user/profile.html`, `user/register.html` |
| 14 | 7/2 | 1 | 2 | 42（3） | 2 | 5 | 111 | 158 | 9 | 4 | — |
| 15 ⚠ | 9/2 | 8 | 0 | 102（0） | 1 | 4 | 128 | 98 | -8 | 10 | — |
| 16 ⚠ | 5/1 | 1 | 0 | 139（0） | 2 | 5 | 150 | 61 | -30 | 13 | — |
| 17 ⚠ | 7/5 | 6 | 17 | 132（54） | 3 | 4 | 138 | 68 | -18 | 13 | `project/detail.html`, `project/list.html` |
| 18 ⚠ | 5/5 | 29 | 16 | 127（41） | 1 | 5 | 148 | 73 | -28 | 12 | `project/_form.html`, `project/edit.html`, `project/new.html` |
| 19 ⚠ | 3/3 | 10 | 19 | 160（51） | 1 | 5 | 137 | 40 | -17 | 16 | `task/_form.html`, `task/detail.html`, `task/new.html` |
| 20 ⚠ | 5/5 | 36 | 9 | 153（31） | 1 | 5 | 134 | 47 | -14 | 15 | `task/edit.html` |
| 21 ⚠ | 4/4 | 23 | 20 | 198（106） | 1 | 5 | 153 | 2 | -33 | 2 | `task/_table.html`, `task/list.html` |
| 22 | 6/6 | 39 | 14 | 147（60） | 0 | 4 | 114 | 53 | 6 | 14 | `project/members.html` |
| 23 | 4/1 | 10 | 0 | 77（0） | 0 | 5 | 106 | 123 | 14 | 7 | — |
| 24 ⚠ | 3/3 | 21 | 10 | 147（42） | 1 | 5 | 150 | 53 | -30 | 14 | `comment/edit.html` |
| 25 ⚠ | 8/8 | 12 | 22 | 174（97） | 1 | 5 | 145 | 26 | -25 | 17 | `user/detail.html`, `user/edit_user.html`, `user/list.html` |
| 26 ⚠ | 7/5 | 42 | 12 | 178（53） | 0 | 5 | 136 | 22 | -16 | 17 | `task/time_tracking.html` |
| 27 ⚠ | 4/4 | 8 | 7 | 200（39） | 0 | 4 | 137 | 0 | -17 | 0 | `search/index.html` |
| 28 ⚠ | 3/3 | 15 | 6 | 152（46） | 1 | 5 | 144 | 48 | -24 | 15 | `dashboard/index.html` |
| 29 | 5/5 | 12 | 12 | 111（44） | 0 | 5 | 110 | 89 | 10 | 11 | `report/dashboard.html`, `report/weekly.html` |
| 30 | 3/3 | 10 | 9 | 0（0） | 0 | 0 | 90 | 200 | 30 | 0 | — |

## 撮り直す画面のスクショ（Day ごと）

- Day03: `base-bg-primary.png`, `base-with-bootstrap.png`, `base-without-css.png`, `not-found.png`
- Day04: `not-found.png`
- Day06: `top-page.png`
- Day07: `error-404.png`
- Day09: `top.png`
- Day10: `goal-login.png`, `top.png`
- Day11: `top.png`
- Day12: `csrf-missing.png`, `login-error.png`, `login-success.png`, `login.png`, `top-nav.png`
- Day13: `edit-profile-done.png`, `edit-profile-error.png`, `edit-profile.png`, `logout.png`, `password-done.png`, `password-wrong.png`, `profile.png`, `register-done.png`, `register-error.png`, `s1-login-required.png`
- Day14: `nav-guest.png`, `nav-member.png`
- Day15: `profile.png`, `s5-members.png`
- Day16: `profile-tasks.png`
- Day17: `denied.png`, `detail.png`, `list.png`, `s1-access.png`, `s4-filters.png`
- Day18: `list-buttons.png`, `project-created.png`, `project-deleted.png`, `project-edit.png`, `project-new.png`
- Day19: `no-project.png`, `task-detail.png`, `task-new.png`
- Day20: `task-buttons.png`, `task-deleted.png`, `task-done.png`, `task-edit.png`, `task-updated.png`
- Day21: `bulk-complete.png`, `my-tasks.png`, `task-filter.png`, `task-list.png`
- Day22: `member-added.png`, `members-as-taro.png`, `members-full.png`, `members.png`, `project-detail.png`, `task-new-cancel.png`
- Day23: `task-detail.png`
- Day24: `comment-denied.png`, `comment-edit.png`, `comment-posted.png`
- Day25: `edit-403.png`, `nav-admin.png`, `nav-taro.png`, `user-detail.png`, `user-edit-dup.png`, `users-denied.png`, `users-filter.png`, `users-list.png`
- Day26: `detail-time.png`, `recorded-hours.png`, `task1-stopped.png`, `time-tracking.png`, `timer-running.png`
- Day27: `search-case.png`, `search-form.png`, `search-invalid.png`, `search-keyword.png`
- Day28: `dashboard-hanako.png`, `dashboard-taro.png`, `template-not-found.png`
- Day29: `nav.png`, `report-after.png`, `report.png`, `search.png`, `weekly.png`
- Day30: `prod-task.png`, `project-detail.png`, `task-detail.png`

## まだ見積もりの Day（R1 で実測する予定だったもの）

Day01（完成品ツアー）・Day29（HTMX の案 A）・Day30（着せ替え）の増分は、まだ本文に入れていないので上の表には入っていない。§3.2 の見積もりは Day01 約118分・Day29 約125〜135分・Day30 約114分。本文に入れた時点で day-budget.json に足して作り直す。
