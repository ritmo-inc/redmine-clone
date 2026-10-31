# scripts/curriculum-qa 移植の仕分け（Phase 3）

移植元は姉妹教材（task-app）の `scripts/curriculum-qa/`（tracked 87 本、比較の基準は task-app の commit `072a8f9`）。
レビュー時点の想定は47本だったが、移植時に `git ls-files` で数えると 87 本あった。
1本ずつ「そのまま／Flask 向けに作り直す／削除」に分けた。この表は `git show 072a8f9:<file>` と redmine 側の内容の比較から生成している。

| 区分 | 本数 |
|---|---|
| そのまま | 13 |
| Flask 向けに作り直す | 36 |
| 削除 | 38 |

追加したもの: `vendor-files.sh`（移植元の `.github/ci/phase/vendor-files.sh` と同じ判定。SKILL.md の共通節が vendor 照合を前提にしているので、
redmine-clone では check_quality.sh から呼ぶ）。

Phase 3.6 で足したもの: `check_day_budget.py`（日割りの下書き `material/_meta/day-budget.json` を1日の上限と `app/` の行数に当てる。
移植元に無い）と、その自己テスト `test_check_day_budget.py`。自己テストは SELF_TESTS に入れたので、下の基準値の表の
移植後 SELF_TESTS は今 25 本になる。検査本体は、check_quality.sh から `--report` で呼ぶ（超過は over に書いてあれば通し、over の記録漏れ・合計・概念の前提の順番・migrate と commit・push の Step の抜け・テストの割り当て漏れで落とす）。app/・tests/ との突き合わせ（sync・assign・marker・test-import・endpoint）は簡素化を入れる前は合わないので、ゲート（引数なし）でだけ FATAL にする。

Phase 3.6b で変えたもの（2026-10-31）: 日割りがユーザー決定で確定したので、check_quality.sh はゲート（引数なし）を呼ぶ。
ゲートに forward（前の Day の行が後の Day のビュー・テンプレート・import の名前を指す）、range（anchor と2つ以上の Day に出るファイルの項目に unit・range が無い）、
learner（学習者の枝 main と render.yaml・Git の Step）を足した。`check_day_trees.py` も足した。日割りの行だけで Day ごとのツリーを `build/day-trees/` に組み、
create_app・表の登録・GET の全画面・その Day までのテストを回す。Flask の入った python が要るので check_quality.sh からは呼ばず、
`poetry run python scripts/curriculum-qa/check_day_trees.py`（または `--python <venv の python>`）で回す。Day4〜29 で約4分。

## Phase 3.7 で足したもの・変えたもの（2026-10-31）

配布物の境界は `material/_meta/scaffold-manifest.json` の1か所に置いた。tracked ファイル全部を配布・写経・除外のどれか1つに入れ、
`scripts/build-scaffold.sh`（中身は `scaffold_manifest.py build`）が Day0 のツリーを `build/scaffold/` に作る。販売 ZIP（`make zip-export`）はその中身だけを固める。

- 足したもの: `scaffold_manifest.py`（manifest の読み手。区分の無い tracked ファイル・どのファイルにも当たらない行・day-budget と app-triage の食い違いで exit 1）、
  `check_scaffold_zip_sync.py`（Makefile の `-x` と manifest の突き合わせ。check_quality.sh が教材の有無にかかわらず毎回呼ぶ）、
  自己テスト `test_scaffold_manifest.py`（SELF_TESTS に入れたので 26 本）。
- **Makefile の `-x` と manifest の除外は、生成ではなく突き合わせ（check_scaffold_zip_sync）にした。** Makefile を人が読める形のまま保ち、
  生成にすると「生成し忘れ」を見る検査が結局もう1本要るため。突き合わせは両方向（manifest にあって `-x` に無い／`-x` にあって manifest に無い）と、
  `-x@FILE` の禁止（`.gitignore` の書式は zip と違い、`*.env*` が `.env.example` を ZIP から落としていた）、zip -r を scaffold の中で実行していること、
  scaffold に入るファイルが `-x` に当たらないことを見る。
- 作り直したもの: `sale_package.py` は「ZIP に入るもの」を manifest の Day0 のファイルから Makefile の `-x` を引いて予測する（今までは tracked 全部から引いていた）。
  `test_build_zip.py` は git archive のコピーに索引を作り直して `make zip-export` を2回実行し、予測との一致・完成品と作者の道具が入らないこと・配布が全部入ること・
  stub の base.html・2回の ZIP が同じバイト列であることを見る。`curriculum_blocks.REAL_ROOT_FILES` は manifest のルート直下の写経から作る。
- 検証指摘の対応（2026-10-31）: `-x` の突き合わせだけでは、zip-export のレシピが別の形で崩れたとき（scaffold に入ってから `cd ../..` し直す、
  zip の対象に `../../app` を足す、scaffold に `cp -r app tests` する行を足す）に完成品の入った ZIP を通していた。**できた ZIP を正解と比べる形に変えた**:
  zip-export の最後で `scaffold_manifest.py verify-zip` が ZIP の一覧と各ファイルのバイト列を manifest から作った Day0 のツリーと比べ、違えば ZIP を消して exit 1。
  `check_scaffold_zip_sync.py` はレシピが決まった行（scaffold を作る・dist を作る・古い ZIP を消す・zip 1回・verify-zip・@echo）だけでできていること、
  zip の対象が「.」だけで後ろが `-x パターン` の並びだけであることも見る（verify-zip の行を外す崩れ方を落とすため）。
  scaffold は作業ツリーから作るので、commit していない tracked ファイルの変更があれば build が止まる（書きかけの秘密の値が ZIP に入った実例を検証で再現した）。
  test_build_zip は SELF_TESTS に元から入っており（check_quality.sh が毎回呼ぶ）、git archive の HEAD で ZIP を作る。

## Phase 3.8 で足したもの・変えたもの（2026-10-31）

差し込み規約を `material/_meta/fence-spec.md` の1か所に決め、写経ビルドを Flask 向けに作り直した。

- 足したもの: `flask_snapshots.py`（差し込みエンジン。フェンスの読み取り・(a) 全体と (b) アンカーの当て方・§3-2 の照合（Step のブロックを Step の commit の親に当てて比べる judge_material）・
  日割りから Day のツリーとフェンスを作る generate・Day0 から app/ まで一周する roundtrip）、`scripts/loop-runner/loop_runner.py`
  （apply_day / verify_day / snapshot_day・reader-tree の init・日割りだけで回す validate）、自己テスト `test_flask_snapshots.py`・
  `test_material_filepath_frame.py`（§3-2 の4種）・`test_loop_runner.py`。SELF_TESTS に3本入れたので 29 本。
- 変えたもの: `check_day_trees.py` のデータ作成（4人・プロジェクト・タスク・コメント）を `DATA` に切り出し、巡回と verify_day が同じものを使う。
  フック `.claude/hooks/material_filepath_frame.py` は枠（warn）から本体（deny）にした。
- 作り直さずに置き換えたもの（下の表の「Phase 3.8 で作り直す」）: `build_day_snapshots.py` は loop-runner と flask_snapshots に、
  `check_complete_code.py`・`check_complete_section_fences.py`・`check_version_split.py`（「完成コード全体」節と版の並びの検査）は、
  fence-spec でブロックを (a)・(b) の2種類に限り、apply が当てられないブロックを FenceError にし、フックが reader-tree との一致を見る形で要らなくなった。
  `check_tag_balance.py`（タグの開閉）は、Jinja の開閉の誤りが verify_day の巡回でテンプレートの描画エラー（500）として出るので作らない。
- verify_day の本体（pytest・空の DB からの flask db upgrade・flask run と DOM の確認ポイント）は Flask の入った python が要るので、
  check_quality.sh からは呼ばない。`python3 scripts/loop-runner/loop_runner.py --python <venv の python> validate` で回す（Day1〜29 で約6分）。
- 検証の指摘で変えたもの（2026-10-31）: §3-2 の照合を「断片が含まれるか」から「Step のブロックを reader-tree の Step の commit の親に当てて
  commit と比べる」（`judge_material`）に替えた。含まれるかだけでは、印の単位の取り違え・行の欠け・二重の追加・直す前の古い教材が通っていた。
  あわせて loop-runner に step・replay・fix-step・retag を足し（snapshot --retag は外した）、`replay --all` を check_quality.sh に入れた
  （reader-tree のある機械だけ）。verify に `flask db check`（モデルと migration のずれ）を足した。エンジンは書式の違う印・省略記号・
  filepath 行・閉じていないブロック・CRLF・当てた結果の構文エラー・デコレータの消失をエラーにし、ゲートはスキルを読んだセッションでも
  シェル経由の教材への書き込みを止める。

## check_quality.sh の顔ぶれ（基準値）

| 一覧 | 移植前（task-app） | 移植後（redmine-clone） |
|---|---|---|
| CORPUS_CHECKS | 23 | 13 |
| SELF_TESTS | 37 | 24 |

外したもの:

- CORPUS_CHECKS から10本: check_procedure_order・check_tag_balance・check_unclosed_screen・check_false_success・check_jsx_marker・
  check_ja_line_break・check_scaffold_src_sync・check_version_split・check_complete_code・check_complete_section_fences
- SELF_TESTS から13本: 上の10本の自己テストと、test_check_scaffold_alignment・test_build_day_snapshots・test_shoot_screenshots
- 足したものは無い（test_sale_package と test_build_zip は中身を Makefile 版に作り直して残した）

外した理由は下の表の「削除」行にある。作り直す時期は、写経ビルドと fence-spec に依存するものが Phase 3.8、
scaffold に依存するものが Phase 3.7。

## 全件

| ファイル | 区分 | 理由・変更点 |
|---|---|---|
| `build_day_snapshots.py` | 削除 | 写経ビルド。tsc・create-next-app・scaffold 前提（2,135行）。Phase 3.8 で Flask の reader-tree 方式に作り直す |
| `check-sale-package.sh` | 削除 | 姉妹教材の販売 ZIP 名に固定した検査。ZIP の検査は sale_package（Makefile 読み）と test_build_zip に置き換えた |
| `check_anchor.py` | Flask 向けに作り直す | FILEPATH と実ファイルの判定を curriculum_blocks から import（src/ 直書きを廃止） |
| `check_code_completeness.py` | Flask 向けに作り直す | filepath 必須の言語を CODE_LANGS に揃え、省略コメントの書き出しに `#`・`{#`・`<!--` を追加 |
| `check_complete_code.py` | 削除 | 「完成コード全体」節と src/ の照合。build_day_snapshots の版判定（render / version_groups）に依存。Phase 3.8 で fence-spec と一緒に作り直す |
| `check_complete_section_fences.py` | 削除 | 「完成コード全体」節のフェンス検査。build_day_snapshots.is_complete_file に依存。Phase 3.8 で作り直す |
| `check_comprehension.py` | Flask 向けに作り直す | TECH_TERMS を Flask の用語に置き換え |
| `check_crossref.py` | Flask 向けに作り直す | 例と IGNORE を Flask の名前に |
| `check_false_success.py` | 削除 | 構造が閉じていない日の「エラーが出なくなります」検査。check_tag_balance に依存 |
| `check_fence_roles.py` | Flask 向けに作り直す | プレースホルダー注記に Jinja コメント（`{#`）を追加。例を Python に |
| `check_ja_line_break.py` | 削除 | JSX テキスト内の日本語の途中改行を TS の字句解析で見る。Jinja/HTML 版が要るなら字句解析から作り直す（Phase 3.8 で判断） |
| `check_jsx_marker.py` | 削除 | JSX の子要素の `//` 目印検査。Jinja で `#` が地の文になる問題は FILEPATH の書式（`{# #}`）で扱う |
| `check_no_skip.py` | Flask 向けに作り直す | filepath 必須の言語を CODE_LANGS に揃える。GUI 語の Vercel を Render に |
| `check_procedure_order.py` | 削除 | tRPC の手続きの定義順の検査。Flask では該当なし（url_for の実在は Phase 3.8 の写経ビルドで見る） |
| `check_quality.sh` | Flask 向けに作り直す | CORPUS_CHECKS・SELF_TESTS を移植後の顔ぶれにし、vendor-files の照合を追加。教材0本のディレクトリでも退行テストを走らせる |
| `check_quiz.py` | Flask 向けに作り直す | 由来のコメントの日数表記だけ直す |
| `check_scaffold_curriculum_alignment.py` | 削除 | scaffold と教材の import の整合。日ごとの例外表（:218-289）は姉妹教材の day07/08/30 固有。scaffold 未作成のため Phase 3.7 で作り直す |
| `check_scaffold_src_sync.py` | 削除 | scaffold 配布物（scripts/_*）と src/ のずれ検査。scaffold は Phase 3.7 で設計する |
| `check_setext_heading.py` | Flask 向けに作り直す | 同上 |
| `check_step_length.py` | そのまま | 変更なし |
| `check_step_ref.py` | そのまま | 教材の置き場のパスを material/30days-curriculum にする（姉妹教材と同じ名前。21日の間は 21days に置換していた） |
| `check_step_time.py` | Flask 向けに作り直す | 日ごとの例外表 NO_TABLE_DAYS を redmine 用に（表を持たない日は作らないので空） |
| `check_tag_balance.py` | 削除 | JSX タグの開閉の収支を TS の字句解析（mask_code）で数える。Jinja のブロック（{% for %}/{% endfor %}）の収支は別物で、写経ビルドと一緒に作る |
| `check_tech_stack.py` | Flask 向けに作り直す | 作り直し: 指定 UI ライブラリ必須・別ライブラリ禁止 → 他フレームワーク（Django・FastAPI ほか）の import、`# type: ignore`・`# noqa`、jQuery・Chart.js・D3.js の禁止 |
| `check_terms.py` | Flask 向けに作り直す | 同上 |
| `check_tone.py` | そのまま | 変更なし |
| `check_unclosed_screen.py` | 削除 | 閉じていない JSX ファイルの画面を見せていないかの検査。check_tag_balance に依存 |
| `check_unused_image.py` | そのまま | 教材の置き場のパスを material/30days-curriculum にする（姉妹教材と同じ名前。21日の間は 21days に置換していた） |
| `check_variants.py` | そのまま | 教材の置き場のパスを material/30days-curriculum にする（姉妹教材と同じ名前。21日の間は 21days に置換していた） |
| `check_version_split.py` | 削除 | 「完成版」の並びの検査。build_day_snapshots の starts_module（TS の export 判定）に依存。Phase 3.8 で作り直す |
| `check_visualization.py` | Flask 向けに作り直す | 日ごとの例外表（SCREENSHOT_EXEMPT・Mermaid 必須の日）を redmine 用にする。Day が無いので空。必須の日はモジュール定数 REQUIRED_MERMAID_DAYS に出した |
| `check_why.py` | Flask 向けに作り直す | 検査対象の言語を tsx 系から CODE_LANGS と同じ顔ぶれに |
| `check_zip_reference.py` | Flask 向けに作り直す | 照合先の判定を sale_package.not_in_zip に置き換え、置き場の名前を tracked ファイルから作る（src/・prisma/ 直書きを廃止） |
| `curriculum_blocks.py` | Flask 向けに作り直す | REAL_PREFIXES=`app/ tests/ migrations/`、REAL_ROOT_FILES=`config.py pyproject.toml gunicorn.conf.py`（Phase 3.5 のルート直下の仕分けで、wsgi.py は削除・init_db.py は写経から外し、gunicorn.conf.py を写経に入れた。app-triage.md）、CODE_LANGS=`python py html jinja toml ini`、FILEPATH に `{# #}` と `<!-- -->` を追加。JSX 用の字句解析（mask_code ほか）を削除 |
| `day-seed-runner.ts` | 削除 | Prisma の seed 実行。Flask では該当なし |
| `fence_roles.py` | Flask 向けに作り直す | SAFE_PREFIXES / SAFE_ROOT_FILES を curriculum_blocks の値（＋ `.env.example`）に揃える |
| `gen_procedure_map.py` | 削除 | tRPC の procedure×day 表の生成 |
| `markdown_scan.py` | そのまま | 変更なし |
| `run_writing_lint.py` | そのまま | 変更なし |
| `sale_package.py` | Flask 向けに作り直す | 作り直し: scripts/build-zip.sh 読み → Makefile の zip-export 読み（zip の -x と -x@FILE の一致規則をそのまま再現） |
| `screenshot-shot.json` | 削除 | 同上（姉妹教材の画面一覧） |
| `settle-drawn-frames-check.mjs` | 削除 | 同上 |
| `shoot-page.mjs` | 削除 | 同上（Node の撮影スクリプト） |
| `shoot_screenshots.py` | 削除 | Next.js の dev サーバと Playwright でスクショを撮り直す道具。Flask 版はスクショの方針を決めてから作る |
| `test_build_day_snapshots.py` | 削除 | 同上の自己テスト |
| `test_build_zip.py` | Flask 向けに作り直す | 作り直し: git archive で取り出したコピーで make zip-export を実行し、unzip -Z1 と sale_package の予測を突き合わせる |
| `test_check_anchor.py` | Flask 向けに作り直す | Flask の例に置き換え。陽性フィクスチャ（存在しない app/・tests/・テンプレートを名乗るブロックが赤になる）を追加 |
| `test_check_code_completeness.py` | Flask 向けに作り直す | Python・Jinja・HTML の例に置き換え |
| `test_check_complete_code.py` | 削除 | 同上の自己テスト |
| `test_check_complete_section_fences.py` | 削除 | 同上の自己テスト |
| `test_check_comprehension.py` | Flask 向けに作り直す | Flask の用語の例に置き換え |
| `test_check_crossref.py` | そのまま | 変更なし |
| `test_check_false_success.py` | 削除 | 同上の自己テスト |
| `test_check_fence_roles.py` | Flask 向けに作り直す | Python の例に置き換え |
| `test_check_ja_line_break.py` | 削除 | 同上の自己テスト |
| `test_check_jsx_marker.py` | 削除 | 同上の自己テスト |
| `test_check_no_skip.py` | Flask 向けに作り直す | Python・Jinja・HTML の例に置き換え |
| `test_check_procedure_order.py` | 削除 | 同上の自己テスト |
| `test_check_quiz.py` | そのまま | 変更なし |
| `test_check_sale_package.py` | 削除 | check-sale-package.sh の自己テスト |
| `test_check_scaffold_alignment.py` | 削除 | 同上の自己テスト |
| `test_check_scaffold_src_sync.py` | 削除 | 同上の自己テスト |
| `test_check_setext_heading.py` | そのまま | 変更なし |
| `test_check_step_length.py` | Flask 向けに作り直す | 例の言語を python に |
| `test_check_step_ref.py` | Flask 向けに作り直す | 例の言語を python に |
| `test_check_step_time.py` | Flask 向けに作り直す | day01 も表が要る形に |
| `test_check_tag_balance.py` | 削除 | 同上の自己テスト |
| `test_check_tech_stack.py` | Flask 向けに作り直す | 作り直し（検出例を各パターン2つ） |
| `test_check_terms.py` | そのまま | 変更なし |
| `test_check_tone.py` | Flask 向けに作り直す | 例の言語を python に |
| `test_check_unclosed_screen.py` | 削除 | 同上の自己テスト |
| `test_check_unused_image.py` | Flask 向けに作り直す | material-gate.yml が無い間は起動条件の検査を対象外として表示（作れば自動で効く） |
| `test_check_variants.py` | そのまま | 変更なし |
| `test_check_version_split.py` | 削除 | 同上の自己テスト |
| `test_check_visualization.py` | Flask 向けに作り直す | 例外表の振る舞いを見本の値で確かめ、実際の値（空）を固定する形に |
| `test_check_why.py` | Flask 向けに作り直す | Python の例に |
| `test_check_zip_reference.py` | Flask 向けに作り直す | 今の Makefile の ZIP 定義に合わせた例に置き換え |
| `test_day30_release_instructions.py` | 削除 | 姉妹教材の最終日固有 |
| `test_filepath_marker.py` | Flask 向けに作り直す | 作り直し: 4つの目印の書式と、Jinja/HTML/Python のブロックが concat_by_file に入り bash が入らないこと |
| `test_markdown_scan.py` | Flask 向けに作り直す | 例のコマンドを poetry に |
| `test_run_writing_lint.py` | そのまま | 変更なし |
| `test_sale_package.py` | Flask 向けに作り直す | 作り直し: 見本の Makefile の読み取りと、実物の Makefile での in_zip の答え |
| `test_scaffold_biome_pin.py` | 削除 | scaffold-from-scratch.sh（Next.js）の自己テスト |
| `test_scaffold_database.py` | 削除 | 同上 |
| `test_scaffold_failure_recovery.py` | 削除 | 同上 |
| `test_scaffold_runtime.py` | 削除 | 同上 |
| `test_shoot_screenshots.py` | 削除 | 同上の自己テスト |
