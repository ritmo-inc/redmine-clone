# R2c 評価ガイド（モックの pairwise 判定）

計画 §3 の工程 R2c: **評価者8名以上**が現行画面と新モックを見比べて採否を判定する工程の、評価者向け手順と記録用紙。
この文書は作者作業用（`docs/` は教材 ZIP に入らない）。

## 評価者にお願いすること（所要 20〜30 分）

1. この repo の `docs/design/mock/` をブラウザで開く（`01-index.html` から `25-comment-edit.html`。ダブルクリックで開ける。インターネット接続が要るのは Bootstrap の CDN 取得だけ）
2. 実際に動いている現在のアプリ（`flask run` で起動したもの、またはスクショ集）と、同じ画面を見比べる
3. 下の判定基準で **A（現行のままが良い）/ B（新デザインが良い）/ 同等** のどれかと、気づいた点を1行で記録する

## 判定基準（優先度順）

- **見た目の第一印象**: 「これを自分で作れたら嬉しい」と思えるのはどちらか
- **読みやすさ**: 文字・表・余白が読みやすいのはどちらか
- **分かりやすさ**: 次に何をする画面か（ボタン・導線）が分かりやすいのはどちらか

## 対象画面（モック 20 画面＋状態集）

| 組 | 現行画面 | 新モック |
|---|---|---|
| 1 | `/`（未ログイン） | 01-index.html |
| 2 | `/login` | 02-login.html |
| 3 | `/register` | 03-register.html |
| 4 | `/dashboard/` | 04-dashboard.html |
| 5 | `/projects/` | 05-projects.html |
| 6 | `/projects/1/` | 06-project-detail.html |
| 7 | `/projects/create/` | 07-project-form.html |
| 8 | `/projects/1/members/` | 08-project-members.html |
| 9 | `/tasks/` | 09-tasks.html |
| 10 | `/tasks/1/` | 10-task-detail.html |
| 11 | `/tasks/create/` | 11-task-form.html |
| 12 | `/tasks/1/time-tracking` | 12-time-tracking.html |
| 13 | `/profile` | 13-profile.html |
| 14 | `/profile/edit` | 14-profile-edit.html |
| 15 | `/users`（管理者） | 15-users.html |
| 16 | `/user/2/edit` | 16-user-edit.html |
| 17 | `/report/` | 17-report.html |
| 18 | `/report/weekly` | 18-report-weekly.html |
| 19 | `/search/` | 19-search.html |
| 20 | 403 / 404 | 20-error-403.html / 21-error-404.html |
| 参考 | 空・エラー・読込中の部品 | 22-states.html |
| 参考 | ユーザー詳細・パスワード変更・コメント編集 | 23・24・25 |

## 記録用紙（評価者ごとに1行ずつ）

| 組 | A/B/同等 | 気づいた点（1行） |
|---|---|---|
| 1〜20 | | |

## 集計ルール（作者側）

- 各組で B（新デザイン）が半数以上 → その画面は新デザイン採用
- A が多い組・「同等」でも具体的な指摘がある組 → 該当モックを修正して **その組だけ再評価**（全体のやり直しはしない）
- 指摘がトークン値（色・余白）だけの修正で済むなら Design Freeze の変更申請は不要（tokens.css の値変更はスクショ撮り直しのみ）。構造（マクロ呼出し・意味クラス）が変わるなら `day-markup-increments.md` の該当行を更新し、上限を超える Day が出たら変更申請
