#!/bin/bash
# session-start-roadmap.sh
# SessionStart hook: セッションの始めに、目的の入口（skill course-mission）と roadmap.md の「次の一手」を文脈に入れる。
#
# WHY: 「続けて」だけ、または指示なしで始まったセッションが、散らばった記録を探し回らずに
#   次の作業を選べるようにする。stdout は SessionStart では文脈に入る。
# 契約: 何があっても exit 0。roadmap.md が無ければ何も出さない。中身は長く出さない（次の一手の節だけ）。
set -uo pipefail
ROOT="${CLAUDE_PROJECT_DIR:-$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)}"
ROADMAP="$ROOT/material/_meta/roadmap.md"
[[ -f "$ROADMAP" ]] || exit 0
echo "【redmine-clone】作業の前に skill course-mission（.agents/skills/course-mission/SKILL.md）を読む。現在地と次の一手は material/_meta/roadmap.md。"
echo "以下は roadmap.md の抜粋（実際の状態は git log・git status で確かめてから動く）:"
awk '/^## /{p=($0 ~ /^## (現在地|次の一手)/)} p' "$ROADMAP" | head -n 40
exit 0
