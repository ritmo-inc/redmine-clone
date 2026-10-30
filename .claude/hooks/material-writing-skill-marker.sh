#!/bin/bash
# material-writing-skill-marker.sh
# PostToolUse hook (matcher: Skill): このリポジトリの material-writing を読み込んだセッションに印を置く。
#
# WHY: material-writing-gate.sh が「このセッションは文体スペックを読んだか」を
#   判定するための唯一の材料。Claude Code には「スキルを読み込んだ」というイベントが
#   無いので、Skill ツールの呼び出しを観測して自分で記録する。
#
# 名前は部分一致で見ない。移植元（姉妹教材）は `*material-writing*` で判定していたため、
# 他リポジトリのスキル（例: 姉妹教材の `<repo>:material-writing`。日数もパスも違う別の文面）を読んだだけで
# この教材のゲートが開いてしまう。次のどちらかのときだけ印を置く。
#   1. スキル名が `redmine-clone:material-writing` に完全一致する
#   2. スキル名が `material-writing` に完全一致し、かつ CLAUDE_PROJECT_DIR がこのリポジトリ
#      （material/21days-curriculum と .claude/skills/material-writing/SKILL.md を持つ）である
# どちらの場合も、このリポジトリの SKILL.md に canary（MW-CANARY-REDMINE-<6桁16進>）が
# あることを確かめる。canary が無い SKILL.md は、sync か手作業で別リポジトリの版に
# 置き換わった疑いがあるので印を置かない。
# tool_response に別の MW-CANARY-* が出ていて、この canary が出ていない場合も印を置かない
# （読み込まれた本文が別の版だった証拠になる）。
#
# 印はリポジトリの外（一時ディレクトリ）へ置く。リポジトリ内へ置くと、
# セッションごとのゴミが git status に出て、教材の差分に紛れる。
#
# 契約: 常に exit 0。失敗しても書き込みを妨げない（印が付かない側に倒れるので、
#   ゲートは「未読」と判定して deny する。逃げ道は「スキルを読む」だけなので詰まない）。
#
# ROLLBACK: .claude/hooks/rollback-material-writing-gate.md を参照。

set -uo pipefail

INPUT="$(cat 2>/dev/null || true)"
[[ -n "$INPUT" ]] || exit 0
command -v jq >/dev/null 2>&1 || exit 0

ROOT="${CLAUDE_PROJECT_DIR:-}"
[[ -n "$ROOT" ]] || exit 0
[[ -d "$ROOT/material/21days-curriculum" ]] || exit 0
SKILL_MD="$ROOT/.claude/skills/material-writing/SKILL.md"
[[ -f "$SKILL_MD" ]] || exit 0

SKILL="$(printf '%s' "$INPUT" | jq -r '.tool_input.skill // .tool_input.command // empty' 2>/dev/null || true)"
SKILL="${SKILL#/}"
case "$SKILL" in
  redmine-clone:material-writing|material-writing) ;;
  *) exit 0 ;;
esac

CANARY="$(grep -oE 'MW-CANARY-REDMINE-[0-9a-f]{6}' "$SKILL_MD" | head -1 || true)"
[[ -n "$CANARY" ]] || exit 0

RESPONSE="$(printf '%s' "$INPUT" | jq -c '.tool_response // empty' 2>/dev/null || true)"
if printf '%s' "$RESPONSE" | grep -qE 'MW-CANARY-[A-Z]+-?[0-9a-f]{6}'; then
  printf '%s' "$RESPONSE" | grep -qF "$CANARY" || exit 0
fi

SESSION="$(printf '%s' "$INPUT" | jq -r '.session_id // empty' 2>/dev/null || true)"
[[ -n "$SESSION" ]] || exit 0

# 実行ユーザーごとに分ける。共有ホストで /tmp を直に使うと、先に作った利用者の
# 0755 ディレクトリへ後の利用者が書けず、印を置けないまま deny され続ける。
MARKER_DIR="${TMPDIR:-/tmp}/redmine-clone-material-writing-loaded-$(id -u)"
mkdir -p "$MARKER_DIR" 2>/dev/null || exit 0
chmod 700 "$MARKER_DIR" 2>/dev/null || true
: > "$MARKER_DIR/$SESSION" 2>/dev/null || true

exit 0
