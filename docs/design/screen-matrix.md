# 画面マトリクス（直積表）

R1 の実測物。`develop` @ f4f5589（PR #145 merge 済みの状態）を対象に、**ルート41本 × ロール5種 × 状態5種** の直積で画面を網羅する。v0.2 のデザイン変更（CSS・マークアップ）で影響を受ける画面の完全な一覧が目的。

## ロールの定義

| ロール | 判定 | 根拠 |
|---|---|---|
| 管理者 | `current_user.is_admin` | User モデル |
| 作成者 | `project.created_by` / `task.created_by` | プロジェクト作成者・タスク作成者 |
| メンバー | `project.members` 多対多 | `check_project_access`（project.py:13-26） |
| 非メンバー | ログイン済み・上記以外 | — |
| 未ログイン | `is_authenticated` 偽 | `@login_required` は `login_manager.login_view = "user.login"`（app/__init__.py:26）へ 302 |

## 状態の定義と横断的事実

- **未ログイン**: `@login_required` のルートは全て `/login?next=…` へリダイレクト（401 ではない）。以降の表の「権限なし」欄はログイン済みロールの拒否のみを指す。
- **読み込み中**: リポジトリ内に HTMX・AJAX・Fetch は無い（`hx-`/`htmx` grep 0件。JS は Bootstrap 5 CDN バンドルと `onsubmit` confirm のみ）。全画面同期遷移のため **全行で該当なし**。Day29 で HTMX を入れる予定の行にだけ計画値として残る。
- **権限なしの UX は3種**: ① flash+redirect（大多数）② 403 エラーページ（`user.edit_user` のみ abort(403)）③ ログインリダイレクト（未ログイン全般）。
- **404**: `db.get_or_404` 使用ルートはID不存在で 404 ページ（errors/error.html）。エラーハンドラは 403/404/500 を登録（error_handler.py:10-26）。CSRF トークン欠落はグローバル CSRFProtect により 400（登録ハンドラの対象外）。

## ルート一覧（41 URL ルール / 38 ビュー関数）

凡例: アクセス = 正常応答を得られるロール。状態列: ○=あり —=なし △=部分的/条件付き。

| # | メソッド+パス（ビュー） | 描画 | アクセス | 空 | 通常 | エラー | 権限なし | 備考 |
|---|---|---|---|---|---|---|---|---|
| 1 | GET `/`（main.index） | main/index.html | 全員(public) | — | ○ | — | — | 静的ページ |
| 2 | GET `/health`（main.health） | JSON | 全員 | — | ○ | ○503(DB断) | — | 画面ではない |
| 3 | GET `/dashboard/`（dashboard.index） | dashboard/index.html | ログイン者全員 | ○(PJ無/担当無) | ○ | — | 未ログイン→login | ロール差: 自分のデータのみ |
| 4 | GET,POST `/register`（user.register） | user/register.html | public（※ログイン中も描画可） | — | ○ | ○(form) | — | ログイン中のガード無し（後述F-1） |
| 5 | GET,POST `/login`（user.login） | user/login.html | 未ログインのみ | — | ○ | ○(form+flash) | ログイン中→index | next 検証あり(user.py:72-79) |
| 6 | GET,POST `/logout`（user.logout） | リダイレクトのみ | ログイン者全員 | — | — | — | — | → login |
| 7 | GET `/profile`（user.profile） | user/profile.html | ログイン者全員 | — | ○ | — | — | 自分のみ描画 |
| 8 | GET,POST `/profile/edit`（user.edit_profile） | user/edit_profile.html | ログイン者全員 | — | ○ | ○(validation+重複) | — | 自分のみ |
| 9 | GET `/users`（user.list_users） | user/list.html | 管理者のみ | ○(0件文言) | ○ | — | flash+redirect→index | バッジ: 管理者/一般 |
| 10 | GET `/user/<id>`（user.view_user） | user/detail.html | ログイン者全員 | — | ○ | — | 404 | 編集ボタンは管理者/本人のみ |
| 11 | GET,POST `/user/<id>/edit` ＋ `/users/<id>/edit`（user.edit_user、別名） | user/edit_user.html | 管理者+本人 | — | ○ | ○(validation) | **abort(403)**・404 | 唯一403ページを出すルート |
| 12 | GET,POST `/change_password` ＋ `/user/change_password`（user.change_password、別名） | user/password_change.html | ログイン者全員 | — | ○ | ○(現PW誤り) | — | 自分のみ |
| 13 | POST `/comments/add`（comment.add_comment） | redirect | 管理者+メンバー | — | — | ○(flash) | flash+redirect | → task.detail |
| 14 | GET,POST `/comments/<id>/edit`（comment.edit_comment） | comment/edit.html | 管理者+コメント作者 | — | ○ | ○(form) | flash+redirect・404 | can_edit 判定 |
| 15 | POST `/comments/<id>/delete`（comment.delete_comment） | redirect | 管理者+コメント作者+タスク作成者 | — | — | — | flash+redirect・404 | can_delete 判定（後述F-4） |
| 16 | GET `/projects/`（project.list_projects） | project/list.html | ログイン者全員 | ○(PJ無) | ○ | — | 未ログイン→login | ⚠ 管理者も自分のPJのみ（後述F-2） |
| 17 | GET `/projects/<id>` ＋ `/projects/<id>/`（project.detail、2デコレータ） | project/detail.html | 管理者+作成者+メンバー | ○(タスク0) | ○ | — | flash+redirect・404 | 空時 rate=0 |
| 18 | GET,POST `/projects/create/`（project.create） | project/new.html | ログイン者全員 | — | ○ | ○(form) | — | → project.detail |
| 19 | GET,POST `/projects/<id>/edit/`（project.edit） | project/edit.html | 管理者+作成者 | — | ○ | ○(form+例外) | flash+redirect・404 | — |
| 20 | POST `/projects/<id>/delete/`（project.delete） | redirect | 管理者+作成者 | — | — | — | flash+redirect・404 | confirm あり |
| 21 | GET `/projects/<id>/members/`（project.members） | project/members.html | 管理者+作成者+メンバー | ○(メンバー0/追加可0) | ○ | — | flash+redirect | ロール差: can_manage |
| 22 | POST `/projects/<id>/members/add/`（project.add_member） | redirect | 管理者+作成者 | — | — | — | flash+redirect・404 | → members |
| 23 | POST `/projects/<id>/members/<uid>/remove/`（project.remove_member） | redirect | 管理者+作成者 | — | — | — | flash+redirect・404 | 作成者自身は除去不可 |
| 24 | GET `/tasks/`（task.list_tasks） | task/list.html | ログイン者全員 | ○(タスク0) | ○ | — | 未ログイン→login | ロール差: admin全PJ/他は自PJ |
| 25 | GET `/tasks/my_tasks/`（task.my_tasks） | task/list.html（is_my_tasks=True） | ログイン者全員 | ○ | ○ | — | — | 同テンプレでUI切替 |
| 26 | GET `/tasks/<id>/`（task.detail） | task/detail.html | 管理者+メンバー | ○(コメント0) | ○ | — | flash+redirect・404 | ロール差: can_edit/can_delete |
| 27 | GET,POST `/tasks/create/`（task.create） | task/new.html | 管理者+メンバー | — | ○ | ○(form+例外) | redirect(0PJの非admin) | — |
| 28 | GET,POST `/tasks/<id>/edit/`（task.edit） | task/edit.html | 管理者+タスク作成者+担当者 | — | ○ | ○(form) | flash+redirect・404 | _can_edit_task |
| 29 | POST `/tasks/<id>/delete/`（task.delete） | redirect | 管理者+タスク作成者 | — | — | — | flash+redirect・404 | _can_delete_task |
| 30 | POST `/tasks/<id>/toggle-complete`（task.toggle_task_complete） | redirect | 管理者+作成者+担当者 | — | — | ○(広いexcept) | redirect | — |
| 31 | GET,POST `/tasks/<id>/time-tracking`（task.time_tracking） | task/time_tracking.html | 管理者+作成者+担当者 | — | ○ | ○(hours) | flash+redirect・404 | — |
| 32 | POST `/tasks/<id>/quick-time`（task.quick_time_add） | redirect | 管理者+作成者+担当者 | — | — | ○(分不正→flash) | redirect・404 | — |
| 33 | POST `/tasks/<id>/start`（task.start_task） | redirect | 管理者+作成者+担当者 | — | — | — | redirect・404 | タイマー開始 |
| 34 | POST `/tasks/<id>/stop`（task.stop_task） | redirect | 管理者+作成者+担当者 | — | — | — | redirect・404 | タイマー停止 |
| 35 | POST `/tasks/bulk-complete`（task.bulk_complete） | redirect | ログイン者全員 | ○(未選択/更新可0→warning) | — | — | — | 権限はクエリでサイレント絞込 |
| 36 | GET `/report/`（report.index） | report/dashboard.html | ログイン者全員 | △(0表示・空文言無) | ○ | — | — | div-zeroガードあり |
| 37 | GET `/report/weekly`（report.weekly_report） | report/weekly.html | ログイン者全員 | △(同上) | ○ | — | — | 条件分岐アラート3種 |
| 38 | GET `/search/`（search.index） | search/index.html | ログイン者全員 | ○(結果0/初期) | ○ | ○(validate) | — | 自タスク+アクセス可PJに限定 |

### 別名・重複ルール（41→38 の内訳）

- `GET /projects/<id>` と `/projects/<id>/` — `project.detail` に2デコレータ（project.py:39-40）。
- `/user/<id>/edit` と `/users/<id>/edit` — `edit_user` の重複（テスト互換性、user.py:185-186）。
- `/change_password` と `/user/change_password` — `change_password` の重複（テスト用エイリアス、user.py:240-241）。

## ロールで見た目が変わる画面（同一ルート・別画面）

| 箇所 | 分岐 |
|---|---|
| base.html ナビ | 認証時のみ Dashboard/プロジェクト/タスク/レポート。「ユーザー」は管理者のみ。検索ボックスは認証時のみ。ログイン/登録 ⇔ プロフィール/ログアウト切替 |
| task.detail | can_edit（管理者/作成者/担当者）で編集・完了切替・タイマー系ボタン、can_delete で削除ボタン、コメントの編集/削除は作者/管理者 |
| project.members | can_manage（管理者/作成者）で追加フォーム・外すボタン。一般メンバーは読み取りのみ |
| task.list_tasks | 管理者は全PJのタスク、非管理者は自PJのみ |
| user.detail | 編集ボタンは管理者/本人のみ |
| user.list | 管理者のみ到達可 |

## 空状態を持つテンプレート（8箇所）

dashboard/index（PJ無・担当タスク無）、project/list、project/detail（タスク0＋rate0）、project/members（2種）、task/list（my_tasks 共有）、task/detail（コメント0）、user/list、search/index。
report/dashboard・report/weekly は 0 件を生数値で出すだけで空文言が無い（デザイン統一時の対象候補）。

## R1 で見つかった権限・画面の不整合（v0.2 作業時の対象候補）

| # | 事象 | 場所 |
|---|---|---|
| F-1 | `/register` に `is_authenticated` ガードが無く、ログイン中も描画される（`/login` にはある） | user.py:23 vs 44 |
| F-2 | `project.list_projects` は管理者にも自分のPJしか出さない（task 側 `_accessible_projects` は admin 全PJ） | project.py:33 vs task.py:25-28 |
| F-3 | project/detail・list が編集/削除ボタンを無条件描画。非作成者メンバーは押すと flash 拒否される | project/detail.html:16-21, list.html:20-25 |
| F-4 | task/detail のコメント削除ボタンは「作者/管理者」だが、サーバ can_delete はタスク作成者も許可（UI↔サーバ不一致） | task/detail.html:85 vs comment.py can_delete |
| F-5 | タスクの担当者候補が全アクティブユーザー。非メンバーを担当にすると本人が閲覧不可 | task.py:119-121 vs _can_access_task |
| F-6 | 権限なしの UX が不統一（abort(403) は edit_user のみ、他は flash+redirect） | user.py:194 vs 全体 |

## 直積の使い方

- POST-only ルート（13本: #6,13,15,20,22,23,29,30,32,33,34,35,36うちリダイレクトのみの物）は画面を持たず、リダイレクト先の行に帰属する。デザイン変更の影響は無いが、確認フロー（confirm モーダル化等）を入れる場合は別途数える。
- デザイン変更が直接触るのは **テンプレートを render する GET ルート 24 本**（#1,3,4,5,7,8,9,10,11,12,14,16,17,18,19,21,24,25,26,27,28,31,36,37,38）と base.html・エラーページ。
- 状態の網羅確認（空/エラー/権限なしの表示）は、上表で ○ のセルが対象。— のセルに無理に状態を作らない。

## デザイン対応（R2a。R-1「全マスにデザインか該当なしの理由」の正本）

全 24 GET 画面のデザインは `docs/design/mock/` の静的 HTML が正。状態セル（空・エラー・権限なし・読み込み中）のデザインは下表の「状態の出し方」に統一する。`×` はその状態自体が表の定義で「—（なし）」のマス。

| # | 画面 | ロールごとの差 | 空 | エラー | 権限なし | 読み込み中 |
|---|---|---|---|---|---|---|
| 1 | main.index | ロール差なし（未ログイン用の軽ナビのみ切替） | × | × | × | 該当なし（HTMX 無し） |
| 3 | dashboard.index | 自分のデータのみ（ロール差はデータ範囲・見た目共通） | empty_state（PJ無・担当無） | × | login リダイレクト（画面なし） | 該当なし |
| 4 | register | ロール差なし | × | is-invalid フォーム（mock 22） | × | 該当なし |
| 5 | login | ロール差なし | × | is-invalid フォーム＋alert（mock 22） | × | 該当なし |
| 7 | profile | 自分のみ（ロール差なし） | × | × | × | 該当なし |
| 8 | edit_profile | 自分のみ | × | is-invalid（mock 22） | × | 該当なし |
| 9 | user.list | 管理者のみ | empty_state（0件） | × | **abort(403)→error-page**（F-6。現行 flash → GET なので 403 化） | 該当なし |
| 10 | user.detail | 編集ボタンは管理者/本人のみ | × | × | 404（対象なし→error-page 404） | 該当なし |
| 11 | user.edit_user | 管理者+本人 | × | is-invalid | **abort(403)→error-page**（現行どおり＋新デザイン） | 該当なし |
| 12 | change_password | 自分のみ | × | is-invalid（現PW誤り） | × | 該当なし |
| 14 | comment.edit | 作者+管理者 | × | is-invalid | **abort(403)**（F-6。GET 権限なしを統一） | 該当なし |
| 16 | project.list | admin 全PJ/他は自PJ（見た目共通） | empty_state＋作成ボタン | × | login リダイレクト | 該当なし |
| 17 | project.detail | 編集/削除ボタンは作成者+admin のみ | empty_state（タスク0）＋rate0 の progress | × | **abort(403)**（F-6）・404 | 該当なし |
| 18 | project.create | ロール差なし | × | is-invalid | × | 該当なし |
| 19 | project.edit | 管理者+作成者 | × | is-invalid | **abort(403)**（F-6）・404 | 該当なし |
| 21 | project.members | 追加フォーム/外すボタンは can_manage のみ | empty_state（0件・追加可0） | × | **abort(403)**（F-6） | 該当なし |
| 24 | task.list | admin 全PJ/他は自PJ（見た目共通） | empty_state | × | login リダイレクト | 該当なし |
| 25 | task.my_tasks | 自分のみ | empty_state | × | × | 該当なし |
| 26 | task.detail | ボタンは can_edit/can_delete | empty_state（コメント0） | × | **abort(403)**（F-6）・404 | 該当なし |
| 27 | task.create | 管理者+メンバー（0PJ の非 admin は redirect） | × | is-invalid | flash+redirect（遷移先画面の alert） | 該当なし |
| 28 | task.edit | 管理者+作成者+担当者 | × | is-invalid | **abort(403)**（F-6）・404 | 該当なし |
| 31 | task.time_tracking | 管理者+作成者+担当者 | empty_state（記録0） | is-invalid（hours） | **abort(403)**（F-6）・404 | 該当なし |
| 36 | report.index | 自分のデータのみ | **empty_state に変更**（現行は 0 表示） | × | × | 該当なし |
| 37 | report.weekly | 自分のみ | **empty_state に変更**＋条件アラート | × | × | **spinner**（Day29 HTMX・hx-get 中のみ・mock 22） |
| 38 | search.index | 自タスク+アクセス可PJ（見た目共通） | empty_state（0件・初期状態） | is-invalid | × | 該当なし |

- **POST-only の 13 ルート**: 画面なし。権限なしは F-6 の「処理の拒否 = flash＋安全な画面へ redirect」に統一（現行どおり）。
- **`/health`（#2）**: JSON なのでデザイン対象外。
- **base.html・errors/error.html**: 配布物。デザインは `mock/_nav.html`（ナビ）と `mock/20・21`（エラーページ）。
- **空きマスの残数: 0**（R-1 の条件）。F-6 の「GET 権限なし → abort(403)」への統一で 403 が出る行は design-spec §6 の対象ルートに限る。
