#!/bin/bash
# material-writing-gate.sh
# PreToolUse hook (matcher: Write|Edit|MultiEdit|Bash): 文体スペックを読まずに教材へ書くのを止める。
# あわせて、教材の Day ファイルへの書き込みでは filepath 一致検査（material_filepath_frame.py）を起動する。
#
# WHY: 同じディレクトリの material-writing-reminder.sh は、自分でも書いているとおり
#   「書いた後に届く安全網」である。PreToolUse の additionalContext はツール結果の隣に
#   届くので、モデルは書いてから読む。外部レビューで指摘された「AIっぽい・翻訳文みたい」は
#   書く前に効く機構が無いことが原因で、注意の払い方では止まらない。
#   ここは permissionDecision で書き込みそのものを拒否する。
#
# Bash も見る理由: Write/Edit だけを塞いでも、python3 や printf で同じファイルへ書ける。
#   姉妹教材のリポジトリでは python3 のワンライナーで教材を一括置換した実績がある。
#   塞いだつもりで一番使う抜け道が空いている状態は、無いより悪い。
#   書き込み手段を列挙する方式は取らない。node -e や自作スクリプトのように名前を
#   挙げきれない経路があり、列挙は必ず漏れる。教材のパスに触れるコマンドは既定で
#   拒否し、明らかに読むだけの入り口だけを通す。
#
# 判定材料は material-writing-skill-marker.sh がセッションIDごとに置く印だけ。
# 印が無ければ deny する。逃げ道は「スキルを読む」1つだけなので、詰まることはない。
#
# 対象はこのリポジトリの material/ 配下の .md だけ。他の場所は常に通す。
# 移植元（姉妹教材）との違い: 対象ディレクトリが material/30days-curriculum、印の置き場が
#   redmine-clone-material-writing-loaded-<uid>、MultiEdit も見る、filepath 枠を呼ぶ。
# 緊急停止: リポジトリ直下に .claude/disable-material-writing-gate を作る。
#   これはチェックアウト単位で効く。同じチェックアウトの他セッションにも効くので、
#   置いたら用が済み次第すぐ消すこと。
#
# 契約: 判定できない場合（jq が無い、payload が壊れている、対象外パス）は exit 0。
#   deny するのは「対象パス かつ 印が無い」と確定したときだけ。
#
# ROLLBACK: .claude/hooks/rollback-material-writing-gate.md を参照。

set -uo pipefail

INPUT="$(cat 2>/dev/null || true)"
[[ -n "$INPUT" ]] || exit 0
command -v jq >/dev/null 2>&1 || exit 0

# リポジトリの実体。ここを基準に「このリポジトリの material/」を決める。
# リポジトリ名の部分一致で判定すると、別名でチェックアウトしたときに黙って無効になり、
# /tmp/material/notes.md のような無関係なパスまで拾う（移植元で codex が指摘した不具合）。
ROOT="${CLAUDE_PROJECT_DIR:-}"
[[ -n "$ROOT" ]] || exit 0
[[ -d "$ROOT/material/30days-curriculum" ]] || exit 0
[[ -f "$ROOT/.claude/disable-material-writing-gate" ]] && exit 0

TOOL="$(printf '%s' "$INPUT" | jq -r '.tool_name // empty' 2>/dev/null || true)"

# 教材本文にあたるか。監査記録・スクリプト・設定は文体スペックの管轄外なので通す。
is_material() {
  local f="$1"
  [[ "$f" == *.md ]] || return 1
  case "$f" in
    "$ROOT"/material/*) return 0 ;;
    material/*) return 0 ;;
    ./material/*) return 0 ;;
  esac
  return 1
}

TARGETED=0
case "$TOOL" in
  Write|Edit|MultiEdit|NotebookEdit)
    FILE_PATH="$(printf '%s' "$INPUT" | jq -r '.tool_input.file_path // empty' 2>/dev/null || true)"
    [[ -n "$FILE_PATH" ]] || exit 0
    is_material "$FILE_PATH" && TARGETED=1
    ;;
  Bash)
    CMD="$(printf '%s' "$INPUT" | jq -r '.tool_input.command // empty' 2>/dev/null || true)"
    [[ -n "$CMD" ]] || exit 0
    # 教材のパスに触れていなければ関係ない。
    if printf '%s' "$CMD" | grep -qE '(^|[^A-Za-z0-9_/.-])(\./)?material/[^ "'"'"']*\.md|'"$ROOT"'/material/[^ "'"'"']*\.md|material/30days-curriculum'; then
      # 書き込みの手段を列挙する方式はやめた。node -e や自作スクリプトのように
      # 名前を挙げきれない経路がいくらでもあり、列挙は必ず漏れる（codex 指摘）。
      # 既定を拒否にして、明らかに読むだけの入り口だけを通す。
      # 誤って止めても逃げ道は「スキルを読む」1つなので、漏れるより厳しい側へ倒す。
      FIRST="$(printf '%s' "$CMD" | sed -E 's/^[[:space:]]*//; s/^\(//; s/^[A-Za-z_][A-Za-z0-9_]*=[^ ]*[[:space:]]+//' | awk '{print $1}' | xargs -n1 basename 2>/dev/null || true)"
      READONLY=0
      case "$FIRST" in
        grep|rg|egrep|fgrep|cat|head|tail|less|more|wc|ls|find|file|stat|diff|git|md5|md5sum|shasum|sha256sum|awk|cut|sort|uniq|nl|column)
          READONLY=1 ;;
      esac
      # リダイレクトがあれば読むだけではない。sed の上書きも同じ。
      if printf '%s' "$CMD" | grep -qE '>|\btee\b|\bsed\b[^|]*-i'; then
        READONLY=0
      fi
      [[ "$READONLY" -eq 1 ]] || TARGETED=1
    fi
    ;;
  *)
    exit 0
    ;;
esac

[[ "$TARGETED" -eq 1 ]] || exit 0

SESSION="$(printf '%s' "$INPUT" | jq -r '.session_id // empty' 2>/dev/null || true)"
# セッションIDが取れない＝判定材料が無い。ここで deny すると復旧手段まで塞ぐので通す。
[[ -n "$SESSION" ]] || exit 0

# 印の置き場は実行ユーザーごとに分ける。共有ホストで /tmp を使うと、
# 先に作った利用者の 0755 ディレクトリへ後の利用者が書けない（codex 指摘）。
MARKER_DIR="${TMPDIR:-/tmp}/redmine-clone-material-writing-loaded-$(id -u)"
if [[ -f "$MARKER_DIR/$SESSION" ]]; then
  # スキルを読んだセッションの Day ファイルへの書き込みだけ、filepath 一致検査（fence-spec §6）を通す。
  # 照合先の reader-tree と一致しないブロックがあれば、検査が deny の JSON を出す（Phase 3.8 で warn から切り替えた）。
  # 検査が例外で止まったときも、検査側が deny を出す。
  case "$TOOL" in
    Write|Edit|MultiEdit)
      FRAME="$ROOT/.claude/hooks/material_filepath_frame.py"
      if [[ -f "$FRAME" ]] && command -v python3 >/dev/null 2>&1; then
        printf '%s' "$INPUT" | ROOT="$ROOT" python3 -I "$FRAME" || true
      fi
      ;;
    Bash)
      # シェル経由の書き込みは filepath 一致検査を通らない（cp や python3 -c で照合を外れたコードが入る）。
      # 教材の本文（30days-curriculum）へは Write/Edit だけで書かせる。読むだけのコマンドと、
      # 品質ゲート・ループの検査コマンド（区切り記号もリダイレクトも無いもの）だけは通す。
      if printf '%s' "$CMD" | grep -q 'material/30days-curriculum'; then
        CHECKER=0
        if printf '%s' "$CMD" | grep -qE '^[[:space:]]*(bash|python3?|npm|npx)[[:space:]]+(scripts/(curriculum-qa|loop-runner)/[A-Za-z0-9_.-]+|run[[:space:]]+lint:text|textlint)([[:space:]]|$)' \
          && ! printf '%s' "$CMD" | grep -qE '[;&|><`]|\$\('; then
          CHECKER=1
        fi
        if [[ "$READONLY" -ne 1 && "$CHECKER" -ne 1 ]]; then
          jq -n --arg reason '教材の本文（material/30days-curriculum）へのシェル経由の書き込みを止めました。

Write / Edit で書くと、コードブロックが reader-tree の Step の commit と一致するかを検査します（fence-spec §6）。
cp・python3 -c・sed などで書くと、この検査を通らないまま教材にコードが入ります。

次の1手: 同じ変更を Write か Edit で行ってください。読むだけのコマンドと、check_quality.sh・loop_runner.py・
textlint の検査は（区切り記号やリダイレクトが無ければ）そのまま通ります。
緊急停止が要る場合は .claude/disable-material-writing-gate を作ってください。' \
            '{hookSpecificOutput: {hookEventName: "PreToolUse", permissionDecision: "deny", permissionDecisionReason: $reason}}'
        fi
      fi
      ;;
  esac
  exit 0
fi

REASON='教材ファイルへの書き込みを止めました。

このセッションはまだ .claude/skills/material-writing を読み込んでいません。
外部レビューで指摘された「AIっぽい・翻訳文みたい」は、書いたあとに直すのでは
戻らないため、書く前に文体スペックを通す必要があります。

次の1手: Skill ツールで material-writing を読み込んでから、同じ操作をやり直してください。

対象はこのリポジトリの material/ 配下の .md だけです。監査記録・スクリプト・設定は
影響を受けません。Write/Edit/MultiEdit だけでなく、シェル経由の書き込みも同じ扱いです。
緊急停止が要る場合は .claude/disable-material-writing-gate を作ってください
（同じチェックアウトの他セッションにも効くので、用が済んだら消してください）。'

jq -n --arg reason "$REASON" \
  '{hookSpecificOutput: {hookEventName: "PreToolUse", permissionDecision: "deny", permissionDecisionReason: $reason}}'

exit 0
