#!/usr/bin/env bash
# 古い記述（Next.js/npm 前提の姉妹教材の記述と、2026-10-30 に30日へ組み直す前の21日の日数・置き場）が
# 指示体系と検査道具に残っていないかを見る機械ゲート。30日は今のこの教材の日数なので、パターンから外した。
#
# 対象: AGENTS.md・prompt/・.agents/instructions/・.claude/・scripts/curriculum-qa/ と、ルート直下の tracked な .md。
# あわせて、tracked な全ファイルで、無くなったファイル・ディレクトリへの参照（CLAUDE.md と doc/。
# Phase 2 で CLAUDE.md を AGENTS.md に統合し、doc/ は material/30days-curriculum に移った）を見る。
# 一致した行のうち material/_meta/stale-allowlist.txt に理由付きで載ったものだけを許す。
# 許可リストの項目がどの一致にも当たらなくなったら、それも失敗にする（stale-allowlist）。
#
# このスクリプト自身は scripts/ の直下に置き、対象（scripts/curriculum-qa/）に入れない。
# パターンの文字列そのものが一致してしまうため。
set -uo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT" || exit 2
ALLOW="material/_meta/stale-allowlist.txt"
PATTERN='21days|21日|Day ?21|day21|npm run|npx |tsx|prisma|shadcn|task-app'

mapfile -t root_md < <(git ls-files -- '*.md' ':!:material/**' ':!:prompt/**' ':!:.claude/**' | grep -v /)
hits=$(rg -n --no-heading "$PATTERN" AGENTS.md prompt .agents/instructions .claude scripts/curriculum-qa "${root_md[@]}" || true)
# 参照切れ。許可リストとこのスクリプト自身はパターンの文字列を含むので外す
REF_PATTERN='CLAUDE\.md|(^|[^A-Za-z0-9_./-])doc/'
ref_hits=$(git grep -nE "$REF_PATTERN" -- . ":!:$ALLOW" ':!:scripts/check-stale-refs.sh' || true)
hits=$(printf '%s\n%s\n' "$hits" "$ref_hits")

python3 - "$ALLOW" <<'PY' "$hits"
import sys
allow_path, hits = sys.argv[1], sys.argv[2]
entries = []
for raw in open(allow_path, encoding="utf-8"):
    line = raw.rstrip("\n")
    if not line or line.startswith("#"):
        continue
    parts = line.split("\t")
    if len(parts) != 3 or not parts[2].strip():
        print(f"❌ 許可リストの書式が違う（パス<TAB>文字列<TAB>理由）: {line}")
        sys.exit(1)
    entries.append(parts)
used = [0] * len(entries)
bad = []
count = 0
for h in hits.splitlines():
    if not h.strip():
        continue
    count += 1
    path, lineno, text = h.split(":", 2)
    ok = False
    for i, (p, needle, _reason) in enumerate(entries):
        if p == path and needle in text:
            used[i] += 1
            ok = True
    if not ok:
        bad.append(h)
unused = [e for e, n in zip(entries, used) if n == 0]
print(f"一致 {count} 件 / 許可 {count - len(bad)} 件 / 許可リスト {len(entries)} 項目")
for h in bad:
    print(f"❌ 古い記述: {h[:200]}")
for p, needle, _ in unused:
    print(f"❌ 使われていない許可（stale-allowlist）: {p}\t{needle}")
if bad or unused:
    sys.exit(1)
print("✅ 古い記述 0 件（許可リストの項目はすべて使われている）")
PY
