#!/usr/bin/env bash
# ルート直下の tracked ファイルと、material/_meta/app-triage.md の「ルート直下」表を突き合わせる（Phase 3.5 検証5）。
#
# 1. `git ls-files | grep -v /` の集合と、表で配布の区分が「削除」以外の行の集合が、両方向とも差集合 0 であること
# 2. 表で「削除」の行のファイルが tracked でないこと
# 3. 削除したファイルへの参照が 0 件であること。ただし次は数えずに件数だけ出す:
#    - material/_meta/（作業記録。消したことを説明として書いている）
#    - material/ 直下の旧教材 *.md（Phase 4 の終わりに material/ 直下ごと削除する）
# 件数は固定値にせず、実行のたびに数えてログに出す（ファイルの増減で突き合わせが誤って赤にならないように）。
set -uo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT" || exit 2
TABLE="material/_meta/app-triage.md"

python3 - "$TABLE" <<'PY'
import re
import subprocess
import sys

table_path = sys.argv[1]
text = open(table_path, encoding="utf-8").read()
m = re.search(r"<!-- root-triage:begin -->\n(.*?)<!-- root-triage:end -->", text, re.S)
if not m:
    print(f"❌ {table_path} に root-triage の印が無い")
    sys.exit(1)
rows = []
for line in m.group(1).splitlines():
    cells = [c.strip() for c in line.strip().strip("|").split("|")]
    if len(cells) < 6 or cells[0] in ("対象", "---") or set(cells[0]) <= {"-"}:
        continue
    rows.append((cells[0].strip("`"), cells[-1]))

tracked = set(subprocess.run(["git", "ls-files"], capture_output=True, text=True, check=True).stdout.split("\n"))
root_tracked = {f for f in tracked if f and "/" not in f}
kept = {name for name, kind in rows if kind != "削除"}
deleted = {name for name, kind in rows if kind == "削除"}
dupes = sorted({n for n, _ in rows if [r[0] for r in rows].count(n) > 1})

print(f"git ls-files | grep -v / : {len(root_tracked)} 件")
print(f"表の行: {len(rows)} 行（削除以外 {len(kept)}、削除 {len(deleted)}）")
ok = True
for label, items in (
    ("表に無い tracked ファイル", sorted(root_tracked - kept)),
    ("表では残すのに tracked でないファイル", sorted(kept - root_tracked)),
    ("表では削除なのに tracked のままのファイル", sorted(deleted & tracked)),
    ("表で重複している行", dupes),
):
    print(f"{label}: {len(items)} 件 {items if items else ''}")
    ok = ok and not items

# .py は拡張子まで、それ以外は拡張子を外した名前で探す（「Taskfile の記述」のような書き方も拾うため。
# プランの検証5の rg と同じ形）
pattern = "|".join(re.escape(n if n.endswith(".py") else n.rsplit(".", 1)[0]) for n in sorted(deleted))
print(f"削除したファイルへの参照（git grep -nE '{pattern}'）:")
grep = subprocess.run(["git", "grep", "-nE", pattern, "--", ".", ":!:scripts/check-root-triage.sh"],
                      capture_output=True, text=True).stdout.splitlines()
records = [h for h in grep if h.startswith("material/_meta/")]
old_material = [h for h in grep if re.match(r"material/[^/]+\.md:", h)]
bad = [h for h in grep if h not in records and h not in old_material]
print(f"  material/_meta/（作業記録、数えない）: {len(records)} 件")
print(f"  material/ 直下の旧教材（Phase 4 末に削除、数えない）: {len(old_material)} 件")
print(f"  それ以外: {len(bad)} 件")
for h in bad:
    print(f"  ❌ {h[:200]}")
ok = ok and not bad
print("✅ ルート直下の仕分けと実物が一致し、削除したファイルへの参照は 0 件" if ok else "❌ 突き合わせに失敗")
sys.exit(0 if ok else 1)
PY
