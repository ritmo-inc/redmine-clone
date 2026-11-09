# Day ごとのマークアップ増分の表（R2a 設計物）

計画 §3.2 の規則②に基づく、リデザインで増える写経行の Day 別見積もり。

- **増分上限** = min(その Day の写経行の 10%（切り捨て）, 200 − 写経行)
- **増分見込み** = 新デザインで学習者が打つ行数 − 現在の写経行。同じ行の中でクラス名が変わるだけの変更は 0 行。
- **写経対象**: `material/_meta/day-budget.json` の files（templates/ エントリのみ）。
- **配布物は対象外**: `base.html`（骨組み配布・ナビのアンカーだけ写経）、`errors/error.html`（配布）、新規の `tokens.css` と `components/*.html`（配布）。これらのリデザインは写経行を消費しない。
  - ただし `base.html` のアンカー行は写経なので、ナビの行数が増える分はその Day の増分に数える。

## 設計の基本方針（なぜ収まるか）

1. **クラス付け替えは 0 行**。`badge bg-primary` → `status-badge status-doing`、`container` → `table-card` のような同一行内の変更は増分に数えない。ほとんどの見た目はこの方法で変える。
2. **くり返し使う部品は配布 Jinja マクロ**（Day14 で教える）。マクロ呼出しは 1 行で、置き換えるブロック（例: flash の for 文 3 行）より短い → **負の増分**（余りが増える）。
3. **構造追加だけが増分**。カード・`page-header`・`table-card` のラッパー、auth 画面の器など。1 画面 +2〜4 行に抑える設計にした（モック `docs/design/mock/` が正）。
4. Day14 より前（06〜13）はマクロを使わず、配布 CSS のクラスと Bootstrap だけで組む（計画の規則①）。

## 増分表

| Day | 対象テンプレート | 写経行 | 行余り | 増分上限 | 増分見込み | 判定 | 変更の内訳 |
|---|---|---|---|---|---|---|---|
| 06 | main/index | 7 | 176 | 1 | +1 | ✓ | `container` → `hero`（0行）＋ヒーローの導入ボタン1行 |
| 07 | （error.html は配布） | — | — | — | 0 | ✓ | 配布物の書き換え。エラーページの新デザインは読者の打ち込みなし |
| 10 | base.html アンカー | 3 | 175 | 2 | 0 | ✓ | ナビのクラス付け替えのみ（行数不変） |
| 12 | user/login | 23 | 166 | 10 | +3 | ✓ | `auth-page`・`auth-card` の器2行＋ロゴ行1行 |
| 13 | register / profile / edit_profile / password_change | 72 | 45 | 15 | +11 | ✓ | register に auth 器 +3、profile にカード+アバター +4、2フォームにカード器 +2+2 |
| 14 | base.html アンカー | 3 | 156 | 4 | +1 | ✓ | マクロ読み込みの import 1行。flash の for 3行→ `flash_messages()` 1行で −2 と相殺 |
| 17 | project/list, project/detail | 54 | 63 | 13 | +9 | ✓ | `page-header` マクロ呼出し各 +1、`table-card` 器 +2、detail の完了率カード +4、import +1 |
| 18 | project/_form, new, edit, list アンカー | 32 | 69 | 12 | +5 | ✓ | new/edit にカード器 +2+2、アンカーのボタンを `page-actions` へ +1 |
| 19 | task/_form, new, detail | 51 | 31 | 16 | +8 | ✓ | new/edit にカード器 +2、detail を `detail-list`+`page-header` へ +6 |
| 20 | task/edit, detail アンカー | 31 | 33 | 16 | +1 | ✓ | ボタンを `page-actions` へ +1、削除フォーム → `delete_button` マクロで −2 と相殺 |
| 21 | task/list, task/_table, base アンカー | 106 | 2 | 2 | +2 | ⚠ 上限ちょうど | `table-card` 器 +2 のみ。絞り込みフォームはクラス付け替えのみ（0行）で乗り切る |
| 22 | project/members, detail/new アンカー | 62 | 51 | 14 | +7 | ✓ | `page-header` +1、追加フォームのカード +3、`table-card` +2、アバター列内追加 +1 |
| 24 | comment/edit, detail アンカー | 44 | 51 | 14 | +7 | ✓ | コメント部品（avatar/meta/body）ループ内 +3、投稿フォームのカード +2、edit にカード器 +2 |
| 25 | user/list, user/detail, edit_user, base アンカー | 97 | 26 | 17 | +8 | ✓ | `table-card` +2、detail にカード+アバター +4、edit にカード器 +2 |
| 26 | task/time_tracking, detail アンカー | 53 | 22 | 17 | +8 | ✓ | 記録フォームのカード +2、一覧の `table-card` +2、detail 側バーのカード +4 |
| 27 | search/index | 39 | 0 | 0 | 0 | ⚠ 上限ちょうど | **行追加なし**。`search-hit`・`status-badge` のクラス付け替えのみ |
| 28 | dashboard/index | 46 | 48 | 15 | +11 | ✓ | 実装（2026-11-08）: 統計カードのアイコン・2列の器 +6、完了率のカード +7、リンクを見出しの右へ移して −2 で、46→57 行 |
| 29 | report/dashboard, report/weekly, base アンカー | 44 | 89 | 11 | +9 | ⚠ 上限内・余り小 | stat_card 呼出し +2、`table-card` +2、weekly の期間切替 `btn-group`+HTMX 属性行 +5 |
| 30 | （新規: tokens.css の :root 書き換え） | — | — | 別規則 | +20 | ✓ | 計画独自ルール「学習者が打つ CSS は Day30 の着せ替え 20 行まで」。:root の変数を書き換える |

※ Day01〜05・08・09・11・15・16・23・30（写経のテンプレート無し）は増分 0。Day30 は独自規則。

## 上限を超えないためのデザイン上の約束

- **Day21（上限2）・Day27（上限0）は構造を一切増やさない**。モックでも絞り込みフォームのカード器は「候補」として描いたが、実装では入れない。モック 09-tasks / 19-search は本文転記時にフラット版に落とす（表は `table-card` だけ）。
- **分の超過は別管理**（計画の U-13）。増分が行数内でも、既に120分超の Day（12・13・15〜21・24〜28）は、増分分の作業分をユーザー承認の対象として別表で出す。増分見込み × 0.4分/行 では、最大でも Day19 の約+3分。実質の懸念はスクショ撮り直しと本文改稿の方で、行数規則とは別に工程管理する。
- **新規ファイルは増やさない**（ファイル軸が天井 5 の Day が多いため）。components/ は配布物なので学習者のファイル数には数えない。
- **新概念の追加**: Day14 に「Jinja マクロ」（概念 2→3）、Day29 に「HTMX の属性」（0→1）、Day30 に「CSS の変数」（0→1）。いずれも概念軸の範囲内。

## R-1 判定の対象

この表が R-1 の「Day ごとのマークアップの増分が §3.2 の上限に収まる」の根拠になる。
Design Freeze 後に構造の変更が出た場合は、この表の該当行を更新し、超える Day が出たら影響 Day 一覧つきの変更申請とする。
