#!/bin/bash
# 教材品質チェック統合スクリプト
# すべてのチェックを実行し、最終結果をまとめる
# 引数: ファイルパス（複数可）またはディレクトリパス

SCRIPT_DIR="$(dirname "$0")"
FAILED=0
FILES=()
ROOTS=()

if [ $# -eq 0 ]; then
  echo "❌ エラー: ファイルパスまたはディレクトリを指定してください"
  echo "使用法: bash scripts/curriculum-qa/check_quality.sh material/30days-curriculum/dayXX_xxx.md"
  echo "        bash scripts/curriculum-qa/check_quality.sh material/30days-curriculum/"
  exit 1
fi

# 引数を展開: ディレクトリなら配下の教材md（day/appendix）を収集、ファイルはそのまま追加
# 目次・ロードマップ等のナビ文書は日次教材の構造チェック（Agenda/表/スクショ）の
# 対象外なので、ディレクトリ一括では day/appendix のみを見る。
# 注: CIのGate2は dayXX_*.md のみを対象にしており、ここ（day+appendix）より狭い。
# 命名規則を外れた md（day1_x.md 等）が無検査のまま通過しないよう、
# 許可パターン外のファイルが存在したら FAIL するガードを併設する。
for arg in "$@"; do
  if [ -d "$arg" ]; then
    # ガード: 許可パターン {day[0-9][0-9]_*, appendix_*, 00_*, 00-1_*} 以外の md を検出
    UNEXPECTED=$(find "$arg" -type f -name "*.md" \
      ! -name "day[0-9][0-9]_*.md" \
      ! -name "appendix_*.md" \
      ! -name "00_*.md" \
      ! -name "00-1_*.md" | sort)
    if [ -n "$UNEXPECTED" ]; then
      echo "❌ エラー: 命名規則外の md ファイルを検出しました（品質ゲートの対象外になるため許可できません）:"
      echo "$UNEXPECTED"
      echo "   day ファイルは day[0-9][0-9]_*.md 形式に、付録は appendix_*.md 形式にリネームしてください"
      exit 1
    fi
    while IFS= read -r f; do
      FILES+=("$f")
    done < <(find "$arg" -type f \( -name "day[0-9][0-9]_*.md" -o -name "appendix_*.md" \) | sort)
    ROOTS+=("$arg")
  elif [ -f "$arg" ]; then
    FILES+=("$arg")
    ROOTS+=("$(dirname "$arg")")
  else
    echo "❌ エラー: ファイルが見つかりません: $arg"
    exit 1
  fi
done

# ディレクトリを渡されて教材が0本のときは、教材を書き始める前の正しい状態である
# （redmine-clone の Phase 3 は material/30days-curriculum/.gitkeep だけ）。
# そのときも検査そのものの退行テストは走らせる。ファイル指定で0本になることは無いので、
# ROOTS が無いまま0本なら引数の誤りとして止める。
if [ ${#FILES[@]} -eq 0 ] && [ ${#ROOTS[@]} -eq 0 ]; then
  echo "❌ エラー: 対象ファイルが見つかりませんでした"
  exit 1
fi
if [ ${#FILES[@]} -eq 0 ]; then
  echo "⏭️  教材ファイルが0本です（${ROOTS[*]}）。ファイル単位の検査は対象なし、退行テストだけ走らせます"
fi

run_checks_for_file() {
  local TARGET_FILE="$1"
  local FILE_FAILED=0

  echo ""
  echo "🔍 品質チェック開始: $TARGET_FILE"
  echo ""

  # 1. 視覚化チェック（表・スクショ・Mermaid図）
  echo "=========================================="
  echo "📊 Step 1: 視覚化チェック"
  echo "=========================================="
  if [ ! -f "$SCRIPT_DIR/check_visualization.py" ]; then
    echo "❌ Step 1 FAIL (スクリプト欠落: check_visualization.py)"
    FILE_FAILED=1
  elif python3 "$SCRIPT_DIR/check_visualization.py" "$TARGET_FILE"; then
    echo "✅ Step 1 PASS"
  else
    echo "❌ Step 1 FAIL"
    FILE_FAILED=1
  fi

  # 2. コードブロック長さチェック（25行以下）
  echo ""
  echo "=========================================="
  echo "📏 Step 2: コードブロック長さチェック"
  echo "=========================================="
  if [ ! -f "$SCRIPT_DIR/check_step_length.py" ]; then
    echo "❌ Step 2 FAIL (スクリプト欠落: check_step_length.py)"
    FILE_FAILED=1
  elif python3 "$SCRIPT_DIR/check_step_length.py" "$TARGET_FILE"; then
    echo "✅ Step 2 PASS"
  else
    echo "❌ Step 2 FAIL"
    FILE_FAILED=1
  fi

  # 3. ステップ連続性チェック（省略なし）
  echo ""
  echo "=========================================="
  echo "🔗 Step 3: ステップ連続性チェック"
  echo "=========================================="
  if [ ! -f "$SCRIPT_DIR/check_no_skip.py" ]; then
    echo "❌ Step 3 FAIL (スクリプト欠落: check_no_skip.py)"
    FILE_FAILED=1
  elif python3 "$SCRIPT_DIR/check_no_skip.py" "$TARGET_FILE"; then
    echo "✅ Step 3 PASS"
  else
    echo "❌ Step 3 FAIL"
    FILE_FAILED=1
  fi

  # 4. 禁止ワードチェック
  echo ""
  echo "=========================================="
  echo "🚫 Step 4: 禁止ワードチェック"
  echo "=========================================="
  FORBIDDEN_WORDS=("同様に" "残りも" "以下略" "簡単です" "同じように")
  FOUND_FORBIDDEN=0

  for word in "${FORBIDDEN_WORDS[@]}"; do
    if grep -q "$word" "$TARGET_FILE"; then
      echo "❌ 禁止ワード発見: '$word'"
      grep -n "$word" "$TARGET_FILE" | head -5
      FOUND_FORBIDDEN=1
    fi
  done

  if [ $FOUND_FORBIDDEN -eq 0 ]; then
    echo "✅ 禁止ワードなし"
    echo "✅ Step 4 PASS"
  else
    echo "❌ Step 4 FAIL"
    FILE_FAILED=1
  fi

  # 5. 技術スタックチェック（他フレームワークの import と # type: ignore の禁止）
  echo ""
  echo "=========================================="
  echo "🛠️ Step 5: 技術スタックチェック"
  echo "=========================================="
  if [ ! -f "$SCRIPT_DIR/check_tech_stack.py" ]; then
    echo "❌ Step 5 FAIL (スクリプト欠落: check_tech_stack.py)"
    FILE_FAILED=1
  elif python3 "$SCRIPT_DIR/check_tech_stack.py" "$TARGET_FILE"; then
    echo "✅ Step 5 PASS"
  else
    echo "❌ Step 5 FAIL"
    FILE_FAILED=1
  fi

  # 6. コード完全性チェック（filepath:コメント、省略禁止）
  echo ""
  echo "=========================================="
  echo "📝 Step 6: コード完全性チェック"
  echo "=========================================="
  if [ ! -f "$SCRIPT_DIR/check_code_completeness.py" ]; then
    echo "❌ Step 6 FAIL (スクリプト欠落: check_code_completeness.py)"
    FILE_FAILED=1
  elif python3 "$SCRIPT_DIR/check_code_completeness.py" "$TARGET_FILE"; then
    echo "✅ Step 6 PASS"
  else
    echo "❌ Step 6 FAIL"
    FILE_FAILED=1
  fi

  # 7. 文体チェック（敬体一貫・AI構文ゼロ・関西弁混入ゼロ）
  echo ""
  echo "=========================================="
  echo "🗣️ Step 7: 文体チェック"
  echo "=========================================="
  if [ ! -f "$SCRIPT_DIR/check_tone.py" ]; then
    echo "❌ Step 7 FAIL (スクリプト欠落: check_tone.py)"
    FILE_FAILED=1
  elif python3 "$SCRIPT_DIR/check_tone.py" "$TARGET_FILE"; then
    echo "✅ Step 7 PASS"
  else
    echo "❌ Step 7 FAIL"
    FILE_FAILED=1
  fi

  # 8. 理解度チェック（専門用語・確認ポイント）
  echo ""
  echo "=========================================="
  echo "🎓 Step 8: 理解度チェック"
  echo "=========================================="
  if [ ! -f "$SCRIPT_DIR/check_comprehension.py" ]; then
    echo "❌ Step 8 FAIL (スクリプト欠落: check_comprehension.py)"
    FILE_FAILED=1
  elif python3 "$SCRIPT_DIR/check_comprehension.py" "$TARGET_FILE"; then
    echo "✅ Step 8 PASS"
  else
    echo "❌ Step 8 FAIL"
    FILE_FAILED=1
  fi

  return $FILE_FAILED
}

# corpus 全体を一度に見る検査。CI の Gate 4 と同じ顔ぶれをここでも走らせる。
#
# ここを入れる前は、手元が緑でも CI が赤くなることがあった。Gate 4 は
# 「day13 の語を直した結果 day20 と表記が割れた」型の破損を見るので、
# 1ファイル単位のチェックだけでは原理的に観測できない。手元の判定が
# CI の判定を予測しないと、赤くなるのはPRを出したあとになる。
#
# 1ファイルだけを渡された場合も、そのファイルが置かれているディレクトリを
# corpus とみなして走らせる。範囲を狭めると、また同じずれが戻ってくる。
# 移植元（姉妹教材）の CORPUS_CHECKS 23本・SELF_TESTS 37本のうち、Flask に当てはまらないもの
# （JSX・tRPC・Next.js の scaffold・写経ビルド・スクリーンショット撮影）は外した。
# 外した理由と、作り直す時期（Phase 3.7 / 3.8）は material/_meta/qa-port-triage.md にある。
CORPUS_CHECKS=(
  check_variants
  check_step_time
  check_anchor
  check_step_ref
  check_zip_reference
  check_unused_image
  check_why
  check_terms
  check_crossref
  check_setext_heading
  check_quiz
  check_fence_roles
  run_writing_lint
)
# 検査そのものの退行テスト。Gate 4 は本体とセットでこれも走らせる。
SELF_TESTS=(
  test_markdown_scan
  test_check_crossref
  test_check_variants
  test_check_step_time
  test_check_anchor
  test_check_step_ref
  test_sale_package
  test_build_zip
  test_check_zip_reference
  test_check_unused_image
  test_check_why
  test_check_tone
  test_check_code_completeness
  test_check_comprehension
  test_check_no_skip
  test_check_step_length
  test_check_tech_stack
  test_check_terms
  test_check_visualization
  test_check_setext_heading
  test_check_quiz
  test_filepath_marker
  test_check_fence_roles
  test_run_writing_lint
  test_check_day_budget
  test_scaffold_manifest
  test_flask_snapshots
  test_material_filepath_frame
  test_loop_runner
)

run_corpus_checks() {
  local corpus_failed=0

  echo ""
  echo "=========================================="
  echo "📦 vendor（hana652 / Xamfonos）の照合"
  echo "=========================================="
  if ! bash "$SCRIPT_DIR/vendor-files.sh"; then
    echo "❌ vendor-files FAIL"
    corpus_failed=1
  fi

  echo ""
  echo "=========================================="
  echo "🧪 Gate 4 相当: 検査そのものの退行テスト"
  echo "=========================================="
  for t in "${SELF_TESTS[@]}"; do
    if [ ! -f "$SCRIPT_DIR/$t.py" ]; then
      echo "❌ $t FAIL (スクリプト欠落: $t.py)"
      corpus_failed=1
    elif python3 "$SCRIPT_DIR/$t.py"; then
      :
    else
      echo "❌ $t FAIL"
      corpus_failed=1
    fi
  done

  # 日割り（day-budget.json）は 2026-10-30 のユーザー決定で確定したので、ゲート（引数なし）で毎回見る。
  # 上限・概念の順番・Step の抜けに加え、app/・tests/ との行数、前の Day から後の Day を指す参照（forward）も落とす。
  # Day ごとのツリーを組んで動かす check_day_trees.py は Flask の入った python が要るので、ここでは回さない
  # （poetry run python scripts/curriculum-qa/check_day_trees.py で回す）。
  if [ -f "$SCRIPT_DIR/../../material/_meta/day-budget.json" ]; then
    echo ""
    echo "📅 日割り（check_day_budget）"
    local budget_out budget_rc=0
    budget_out=$(python3 "$SCRIPT_DIR/check_day_budget.py" 2>&1) || budget_rc=$?
    if [ $budget_rc -ne 0 ]; then
      echo "$budget_out" | tail -n 40
      echo "❌ check_day_budget FAIL (rc=$budget_rc)"
      corpus_failed=1
    else
      echo "$budget_out" | tail -n 1
    fi
  fi

  # 書いた Day の教材を reader-tree の Step の commit に当て直す（fence-spec §6）。フックは書いた瞬間の
  # ブロックしか見ないので、過去の Day を fix-step で直した後に古いまま残った教材は、ここでしか見つからない。
  # reader-tree はこの機械の build/ にしか無い（gitignore）ので、無いチェックアウトでは回さない。
  if [ -d "$SCRIPT_DIR/../../build/reader-tree/.git" ]; then
    echo ""
    echo "🔁 教材と reader-tree の Step の照合（loop_runner.py replay --all）"
    local replay_out replay_rc=0
    replay_out=$(python3 "$SCRIPT_DIR/../loop-runner/loop_runner.py" replay --all 2>&1) || replay_rc=$?
    echo "$replay_out" | tail -n 40
    if [ $replay_rc -ne 0 ]; then
      echo "❌ loop_runner replay FAIL (rc=$replay_rc)"
      corpus_failed=1
    fi
  fi

  # 配布物の境界（scaffold-manifest.json）と販売 ZIP（Makefile の zip-export）の突き合わせ。
  # 区分の無い tracked ファイル・消えたファイルを指す行・-x だけが古い状態を、教材の有無にかかわらず毎回落とす。
  echo ""
  echo "📦 scaffold と販売 ZIP（check_scaffold_zip_sync）"
  if ! python3 "$SCRIPT_DIR/check_scaffold_zip_sync.py"; then
    echo "❌ check_scaffold_zip_sync FAIL"
    corpus_failed=1
  fi

  # 同じディレクトリを2回渡されても1回だけ走らせる。
  local seen=()
  for root in "${ROOTS[@]}"; do
    local dup=0
    for s in "${seen[@]}"; do
      [ "$s" = "$root" ] && dup=1
    done
    [ $dup -eq 1 ] && continue
    seen+=("$root")

    # day ファイルが1つも無い置き場は corpus ではない。ここを見ないと、
    # 教材以外の md を1枚渡しただけで「dayファイルが見つかりません」で落ちる。
    if ! compgen -G "$root/day[0-9][0-9]_*.md" > /dev/null; then
      echo ""
      echo "⏭️  corpus 全体チェックは対象外（day ファイルがありません）: $root"
      continue
    fi

    echo ""
    echo "=========================================="
    echo "🌐 Gate 4 相当: corpus 全体チェック ($root)"
    echo "=========================================="
    for c in "${CORPUS_CHECKS[@]}"; do
      if [ ! -f "$SCRIPT_DIR/$c.py" ]; then
        echo "❌ $c FAIL (スクリプト欠落: $c.py)"
        corpus_failed=1
      elif python3 "$SCRIPT_DIR/$c.py" "$root"; then
        :
      else
        echo "❌ $c FAIL"
        corpus_failed=1
      fi
    done
  done

  return $corpus_failed
}

# 全ファイルを処理
for f in "${FILES[@]}"; do
  if ! run_checks_for_file "$f"; then
    FAILED=1
  fi
done

if ! run_corpus_checks; then
  FAILED=1
fi

# 最終結果
echo ""
echo "=========================================="
echo "📋 品質チェック結果 (${#FILES[@]} ファイル)"
echo "=========================================="
if [ $FAILED -eq 0 ]; then
  echo "✅ ALL CHECKS PASS"
  exit 0
else
  echo "❌ SOME CHECKS FAIL"
  exit 1
fi
