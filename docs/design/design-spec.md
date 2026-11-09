# v0.2 デザイン仕様書（R2a 設計物）

Design Freeze の承認対象。実装（R3a 以降）はこの文書・`tokens.css`・`mock/`・`components/` に従う。

## 1. 目的と指針

- **目的**: 学習者が完成画面を見て「こんなものまで自分で作れるのか！」と思うこと（計画 §3.2）。購入動機と 30 日やり切る意欲の源。
- **手法**: Bootstrap 5.3 は残し、配色・角丸・影・タイポを配布 CSS（`docs/design/tokens.css`）で統一する。学習者が書くのは「意味のあるクラス名」の Jinja テンプレート。Tailwind・Node ビルド・独自 JS は入れない。
- **配色はライトのみ**。OS のダーク設定に関係なく `data-bs-theme` 未指定で常にライト表示し、スクショと画面を一致させる。
- **ブランド**: Redmine 由来の「赤」を現代の色相に寄せたアクセント（`--rc-accent: #dc2626`）+ ニュートラルな slate 系。ロゴはテキスト `Redmine<accent> Clone</accent>`。
- **見た目の骨格**: 白いナビバー（下線つき・sticky ではない）+ グレーの背景 `#f6f7f9` + 白いカード面。黒帯からの脱却が v0.1 との最大の見た目の差。

## 2. トークンと配布物

| 配布物 | 置き場（実装後） | 内容 |
|---|---|---|
| `tokens.css` | `app/static/tokens.css` | :root の CSS 変数（色・角丸・影・タイポ・余白・レイアウト）＋ Bootstrap 上書き層 ＋ 意味クラス層。約 430 行（計画の 300〜500 行内） |
| `components/*.html` | `app/templates/components/` | 配布 Jinja マクロ6本（下表）。学習者は呼ぶだけ |
| `base.html` | 配布骨組み（scaffold 更新） | 白いナビ＋tokens.css・Bootstrap Icons 読み込み＋`.page` ラッパー＋flash マクロ呼出し |
| `errors/error.html` | 配布（scaffold 更新） | `error-page`/`error-code` パターン |
| `flask check-classes` | `app/cli.py` 等に追加（R3a） | テンプレートのクラス名・HTMX 属性の打ち間違いを一覧するコマンド |

### 読み込み物（base.html の head。計3リンク）

1. Bootstrap 5.3 CSS（CDN・現行どおり）
2. Bootstrap Icons 1.11（CDN・新規。stat_card・empty_state・ナビのアイコン用）
3. `app/static/tokens.css`（新規）

フォントは外部読み込みせず、tokens.css の `font-family` で `Inter` / `Noto Sans JP` → システムフォントへ段階的に落とす。入っていない環境ではシステムフォントで表示される（ネット遮断でも崩れない）。

### 配布 Jinja マクロ（`docs/design/components/` が設計正）

| マクロ | 呼出し例 | 出すもの |
|---|---|---|
| `page_header` | `page_header("タスク一覧", "全24件", url_for('task.create'), "新しいタスク")` | タイトル＋サブタイトル＋右のアクション |
| `stat_card` | `stat_card("完了タスク", 14, "check2-circle", "success")` | アイコン＋ラベル＋値の統計カード |
| `empty_state` | `empty_state("タスクはまだありません", "最初の1件を作りましょう。", url, "タスクを作成")` | 破線枠の空状態＋任意のアクション |
| `status_badge` | `status_badge(task.status)` | 3ステータス（未着手/進行中/完了）の色つきバッジ。project.status の `completed` も完了に写像 |
| `flash_messages` | base.html で1回だけ | dismiss 可能な alert 列 |
| `delete_button` | `delete_button(url, "取り消せません。")` | CSRF 入り confirm つき小さい POST フォーム |

## 3. 意味のあるクラス（学習者が書く名前）

`check-classes` が正として検査する名前一覧（tokens.css 3 節）:

- レイアウト・見出し: `page` `page-header` `page-title` `page-subtitle` `page-actions` `section-title`
- 部品: `stat-card` `stat-icon` `icon-success|icon-info|icon-warning` `stat-label` `stat-value` `status-badge` `status-todo|doing|done` `empty-state` `empty-state-icon|title|body` `table-card` `detail-list` `comment` `comment-avatar|meta|author|body` `user-avatar` `avatar-admin` `auth-page` `auth-card` `auth-brand` `auth-links` `error-page` `error-code|title|body` `hero` `hero-title|body` `feature-grid` `feature-card` `search-hit` `rc-navbar` `rc-footer`
- Bootstrap 由来（許容）: `btn-*` `card` `card-body|header` `table` `form-*` `alert-*` `list-group*` `progress*` `badge` `row/col-*` `d-*` `mb-*` など

## 4. 画面デザイン（24 GET 画面＋基底）

モックは `docs/design/mock/`（Bootstrap 5.3 + Icons + `../tokens.css` を読む静的 HTML。ブラウザで直接開ける）。

| # | 画面（ルート） | モック | 設計の要点 |
|---|---|---|---|
| 1 | `/` main.index（未ログイン） | 01-index | `hero`＋`feature-grid`。未ログイン専用の軽いナビ |
| 3 | ダッシュボード | 04-dashboard | `stat_card`×4＋進捗カード＋担当タスクの `list-group` |
| 4 | 登録 | 03-register | `auth-page`+`auth-card` の中央カード |
| 5 | ログイン | 02-login | 同上 |
| 7 | プロフィール | 13-profile | アバター大＋`detail-list`＋セキュリティカード |
| 8 | プロフィール編集 | 14-profile-edit | カード内フォーム（全フォーム共通パターン） |
| 9 | ユーザー一覧（管理者） | 15-users | `table-card`＋権限の `status-badge`＋アバター |
| 10 | ユーザー詳細 | 23-user-detail | プロフィールと同パターン（編集ボタンは管理者/本人のみ） |
| 11 | ユーザー編集 | 16-user-edit | カード内フォーム＋`form-check` の権限チェック |
| 12 | パスワード変更 | 24-password-change | カード内フォーム |
| 14 | コメント編集 | 25-comment-edit | カード内フォーム |
| 16 | プロジェクト一覧 | 05-projects | `page-header`＋`table-card`＋`status-badge` |
| 17 | プロジェクト詳細 | 06-project-detail | `page-header`＋完了率カード＋`table-card` のタスク表 |
| 18 | プロジェクト作成 | 07-project-form | カード内フォーム（edit も同型） |
| 19 | プロジェクト編集 | 07-project-form と同型 | 同上 |
| 21 | メンバー | 08-project-members | 追加フォームカード＋`table-card`＋役割バッジ |
| 24 | タスク一覧 | 09-tasks | `page-header`＋絞り込みフォーム（フラット・行数規則）＋`table-card`＋一括完了 |
| 25 | マイタスク | 09-tasks と同型 | 同テンプレート |
| 26 | タスク詳細 | 10-task-detail | `page-header`＋`detail-list`＋`comment` 部品＋作業時間サイドカード |
| 27 | タスク作成 | 11-task-form | カード内フォーム（2段グリッド） |
| 28 | タスク編集 | 11-task-form と同型 | 同上 |
| 31 | 作業時間 | 12-time-tracking | 記録フォームカード＋記録一覧 `table-card` |
| 36 | レポート | 17-report | `stat_card`×3＋`table-card`（行内 progress） |
| 37 | 週次レポート | 18-report-weekly | 期間切替 `btn-group`（Day29 の HTMX 対象）＋条件アラート＋`stat_card`＋日別 progress＋`table-card` |
| 38 | 検索 | 19-search | 検索カード＋`list-group` 結果（`search-hit` 強調） |
| — | base.html | `mock/_nav.html` | 白ナビ＋アイコン＋`rc-footer` |
| — | エラーページ | 20/21-error-403/404 | `error-page`＋巨大コード＋戻るボタン |
| — | 状態集（空・flash・フォームエラー・読込中） | 22-states | 評価・確認用の部品集（画面ではない） |

### 状態セルの扱い（直積表の状態列）

- **空**: `empty_state` マクロで統一。report/dashboard・weekly は今は空文言が無い → 新デザインで `empty_state` に置き換える（screen-matrix「デザイン統一時の対象候補」どおり）。
- **エラー**: フォームエラーは `is-invalid` + `invalid-feedback`（22-states の形）。500 は errors/error.html。
- **権限なし**: 下の F-6 の決定どおり。403 は `error-page` デザイン、flash+redirect は `alert` デザイン。
- **読み込み中**: Day29 の HTMX 切替だけ。`hx-get` 実行中は対象領域に spinner（22-states 末尾）。他画面は全行「該当なし」（HTMX を使わないため。理由は screen-matrix に追記済みの前提どおり）。

## 5. Day ごとの設計上の変更（増分の詳細は day-markup-increments.md）

- **Day01 完成品ツアー**: 冒頭に6画面を置く — `04-dashboard`・`05-projects`・`06-project-detail`・`08-project-members`・`10-task-detail`・`18-report-weekly`。各画像の横に「この画面を Day 何で作るか」の表（ダッシュボード=28、プロジェクト=17〜22、タスク詳細=19・24・26、メンバー=22、レポート=29）。
- **Day06 index**: `hero` に置き換え。導入ボタン1行だけ増やす（増分 +1、上限1・ぎりぎり収まる）。
- **Day12・13 認証画面**: `auth-card` パターン。login +3・register +3・profile +4・2フォーム +2+2。
- **Day14 マクロ導入**: `{% from "components/flash_messages.html" import flash_messages %}` を base.html に1行、flash の for 文3行を `flash_messages()` 呼出しに置き換え（−2）。「呼ぶだけで部品が出る」ことをこの1回で教える。
- **Day17〜21 一覧・詳細**: `page_header`・`table-card`・`status_badge`・`detail_list` を順に入れる。Day21（上限2）は `table-card` のみ、Day27（上限0）はクラス付け替えのみ。
- **Day22 メンバー**: 役割に `status-badge`、アバターを行内に。
- **Day24 コメント**: `comment` 部品に置き換え（アバターは名前の頭1文字）。
- **Day25 ユーザー管理**: `table-card`＋権限バッジ＋アバター。
- **Day26 作業時間**: 記録フォームのカード＋一覧 `table-card`＋詳細のサイドカード。
- **Day28 ダッシュボード**: `stat_card` ループ＋進捗カード。
- **Day29 レポート＋HTMX（計画の案A。2026-11-09 に入れないと決めた。§11）**: `report/weekly` の期間切替を `hx-get`+`hx-select` に。読み込みは HTMX CDN（base.html に script 1行・配布）。返り値のページ全体から `#weekly-body` だけを差し替える構造（部分テンプレート不要）。CSRF 不要（GET のみ）。
- **Day30 着せ替え**: 配布 `tokens.css` の `:root` 変数を数か所変えて全画面の見た目が変わる課題（学習者の打つ CSS は20行まで）。付録に「配布 CSS の構造図」と「変数→見た目の対応表」を置く。ダークモードは発展課題（任意）として言及のみ。カンバンも発展課題として付録へ。

## 6. F-6 の決定（権限なし UX の統一）

**決定: 「表示できる画面が無い拒否は abort(403) のエラーページ、処理の拒否は flash＋安全な画面へ redirect」で統一する。**

- GET で画面を開こうとして権限が無い → `abort(403)`（新デザインの `error-page` が出る）。対象は GET を含むルートの事前ガード（`edit_user`、`project.detail`、`task.detail` 等の「その対象を見る権限が無い」ケース）。
- POST/アクションの拒否 → flash「権限がありません」＋直前の安全な画面へ redirect（現行の多数派をそのまま）。
- 根拠: 「ページが無い」と「操作が断られた」は初学者にも区別しやすく、Day7 に作る 403 ページの出番が実在する設計になる。現在の「`edit_user` だけ 403、他は flash」の恣意的な混在を解消する。
- 影響: `check_project_access`・task のアクセスガード等で GET 拒否を flash から `abort(403)` へ変更する Day が出る。教材の改稿はその Day の修正として扱い、行の増分には数えない（動作変更の Step、写経行は同程度）。

## 7. check-classes（配布コマンド）の仕様

`flask check-classes`: `app/templates/**/*.html` を走査し、class 属性の値が「tokens.css 3 節の意味クラス一覧」にも「Bootstrap 5.3 の既知クラス一覧」にも無いものを、ファイル名:行で出す。`hx-*` 属性も既知の一覧と照合する。終了コードは検出 0 で 0。各 Day の「よくあるエラー」表に「見た目が崩れる」「押しても何も起きない」の行として案内する。

## 8. R-1 の充足状況

- 直積表の全マス → `screen-matrix.md` の「デザイン対応」節（この PR で追記）で、全セルにモックか「該当なし」の理由。
- 増分の表 → `day-markup-increments.md`（上限内。Day21・27・29 は上限ちょうどまたは余り小として記録）。
- ユーザーの承認 → この PR のレビューで受け取る（Design Freeze 宣言は計画上、承認コメントで確定）。

## 9. Freeze 後の変更ルール

- トークンの値だけ変える → スクショ撮り直しのみ（Day 影響なし）。
- テンプレート構造（意味クラス・マクロの呼出し形）を変える → `day-markup-increments.md` の該当行を更新し、超える Day が出たら影響 Day 一覧つきの変更申請が必須。

## 10. Claude Design でのリデザインと Design Freeze（2026-11-08）

- ユーザーの指示（2026-11-08）「redmineclone の場合は claude design でリデザインを先に行ってからそのまま自律的に作業に入ってください」により、
  R2a の tokens・モックを元に Claude Design（claude.ai の Design キャンバス）で主要8画面を描き直した。
  キャンバス: https://claude.ai/artifact/NYi7RBgHWCS8pjRWfayrxZ（所有者だけが開ける。共有はユーザーが Share から行う）。
  ソースは `docs/design/claude-design/`（`canvas.json` と `*.dc.html`。トークン・部品の見本、ダッシュボード、プロジェクト一覧・詳細、タスク詳細、メンバー、週次レポート、ログイン）。
- 「そのまま自律的に作業に入って」を Design Freeze（R-1 のユーザー承認）として扱い、R3a 以降に進んだ。R2c（評価者8名の pairwise）は人の作業なので未実施のまま残す。
- 配色・角丸・影は R2a の `tokens.css` の値のまま（Claude Design の画面もこの値で描いた）。

## 11. R3a の実装方針（実装で決めたこと）

§3 と day-markup-increments.md の見積もりから、実装では次のように変えた。

| 決めたこと | 理由 |
|---|---|
| **行を増やさずにクラスを付け替える**のを基本にした。表は `<table class="table table-card">`、フォームは `<form class="form-card">`、説明は `<div class="panel">` のように、既にある要素に class を1つ足すだけでカードになる class を `tokens.css` の4節に足した | `<div>` で包むと行が増え、base.html・project/detail・project/list・task/detail・task/new のように行番号（range）で日割りを持つファイルの番号がずれる。後戻り禁止（前の Day の行を書き換えない）とも両立する |
| 配布の Jinja マクロ（`components/`）は今回は app/ に入れなかった | マクロを呼ぶには import の行と新しい概念（Day14）が要る。class の付け替えだけで Claude Design の画面に届いたので、概念と行を増やさない方を採った。`docs/design/components/` は設計物として残す |
| 状態の札は `status-badge status-{{ task.status_badge_color }}` にし、`tokens.css` に Bootstrap の色の名前（secondary・primary・success・info・warning・danger）の6色を足した | モデルの `badge_color`（Day15・16）をそのまま使え、モデルを変えずに済む |
| base.html は読み込みを2行（Bootstrap Icons・tokens.css）足し、ナビの項目の行（学習者が打つ行）の中身は変えなかった | 配布の行だけを変えれば、Day10・12・14・21・25・29 の写経の行は1字も変わらない。range は2行ずらした |
| ダッシュボード（Day28）は構造を変え、アイコン付きの統計カード（Bootstrap Icons）にした | Day28 は行の余りが48行あり、+6行で収まる。完成品ツアーの最初の画面で「こんなものまで作れる」を出すため |
| Day30 に「CSS の変数で自分の色に着せ替える」Step（24分）を足し、概念「CSS の変数」を1つだけ許した（check_day_budget の policy に `celebration_concepts_allowed`） | 計画 §3.2。新機能・ファイル・写経の行は足さない |
| Day01 の冒頭に「30 日後に手元で動くアプリ」（6画面と作る日の表）を置いた | 計画 §3.2 の完成品ツアー |
| プロジェクト詳細のバッジは `project.status` の生の値（`active`）ではなく「進行中／完了」を出すようにした | 一覧（Day17）と表記をそろえる。app-triage に記録 |
| F-6（403 の統一）は 2026-11-09 に入れた（§6 のとおり。app-triage の「F-6 権限なしの UX の統一」） | 403 を最初に使う Day が 25 から 17 になった |
| HTMX（Day29 の案A）は入れないと決めた（2026-11-09） | 30 日目の前日に、新しいライブラリ（配布の base.html に CDN の行）と概念を1つ足すことになる。得られるのは週次レポートの期間を切り替えたときに画面全体を読み直さないことだけで、完全未経験の読者が最後の機能の日に覚える物を増やすほどの価値が無い。Day29 は 110 分で、足すと 120 分を超えて日割りの承認の出し直しも要る。HTMX は付録や続編の題材に回す |

## 12. デザインの詰め直し（2026-11-08。ユーザーの指示「task-app よりも上を目指す」「デザインをしっかり固めてから作業に入る」）

1回目の実装（§11）の画面を、task-app の完成画面と並べて次の順で詰め直した。記録はセッションのワークフローの結果で、要点だけをここに残す。

1. **批評（5つの観点）**: 階層とタイポグラフィ・色とコントラスト・レイアウトとナビ・部品の一貫性・完成品らしさ。指摘69件。
   主な問題は「一覧の名前が全部赤いリンクで警告の一覧に見える」「主役の数字が無い（task-app の 50% に負ける）」「細い帯に数字を押し込んで読めない」「表の見出しが和語の途中で折り返す」「小さい文字がAAに届かない」。
2. **3つの改訂案**: 白い帯を磨く案・サイドバーにする案・数字で語る案。
3. **3人の審査**（UI デザイナー・教材の編集者・実装者）: 3人とも「白い帯を磨く」案を土台に勧めた。サイドバーは「学習者が写経した上の帯が画面の幅で左に化けると教えにくい」「型が task-app と同じ」で採らなかった。
4. **統合した最終案**を当て、全48画面（PC 幅 1280・スマートフォン幅 390）を撮って4つの観点で審査し、反証役が画像で確かめた44件を直した。

決めた約束:

| 約束 | 具体 |
|---|---|
| 赤は操作・現在地・ブランドの印だけ | 一覧の名前は黒の太字。ふだんの操作（編集・キャンセル・絞り込む）は灰色の枠（`btn-outline-secondary`、`btn-secondary` も同じ見た目にした）。塗りの赤は画面の主な操作1つ |
| 数は大きく、桁をそろえる | `font-variant-numeric: tabular-nums`。ダッシュボードの最上段に完了率の大きな数字・緑の帯・凡例（`stat-hero`・`stat-legend`。Day28 +5行）。レポートは表を数のタイルに組み替える（`stat-table`。行は増やさない） |
| 札は形でも区別する | 状態（未対応・進行中・完了）は先頭に点の付いた丸い札、属性（優先度・役割）は縁取りの札。役割は `status-info`・`status-warning` |
| ナビ | 項目の行は1字も変えず、属性セレクタでアイコン（Bootstrap Icons）と現在地の印（面・太字・色）を付ける。現在地は base.html の `<body data-endpoint="…">`（配布の行）で判定 |
| 詳細画面 | タスク詳細は 992px 以上で本文と属性の2列（`detail-aside`）。プロジェクト詳細の帯は数字入りのカード（`progress-labeled`） |
| アクセシビリティ | 文字は AA 以上に色を調整、入力欄の枠 3:1 以上、フォーカスの輪は白の隙間＋accent の実線、アイコンは読み上げから外す、期限切れは色だけでなく左の線と札でも示す |
| スマートフォン幅 | 表は横スクロールの影で続きを示す、統計は2×2、メンバー表はカード状、入力欄は 16px（iOS の拡大を防ぐ） |

確定の判断: 詰め直した後の全画面（`scripts/screenshots/` で撮れる）を見て、task-app の完成画面を、主役の数字・凡例・現在地の印・2列の詳細・スマートフォン幅の組み替えで上回ったと判断し、作業に戻った。Claude Design のキャンバスも確定したデザインに描き直した。
