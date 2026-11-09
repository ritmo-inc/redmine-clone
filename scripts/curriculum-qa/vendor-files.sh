#!/usr/bin/env bash
# material-writing スキルが同梱する vendor（hana652 / Xamfonos）が実在し、
# hana652 が ATTRIBUTION.md の sha256 一覧と1ファイルずつ一致するかを見る。
# 移植元（姉妹教材）の .github/ci/phase/vendor-files.sh と同じ判定。SKILL.md の共通節が
# 「vendor-files が一覧と突き合わせる」と書いているので、redmine-clone では check_quality.sh から呼ぶ。
set -uo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$ROOT" || exit 1
fail=0
for dir in \
  ".claude/skills/material-writing/hana652-tech-writing-pack" \
  ".claude/skills/material-writing/xamfonos-technical-writing-best-practices"; do
  if [ ! -d "$dir" ]; then
    echo "❌ $dir が存在しません"
    fail=1
    continue
  fi
  count=$(find "$dir" -type f -not -path '*/__pycache__/*' | wc -l)
  if [ "$count" -lt 1 ]; then
    echo "❌ $dir が空です"
    fail=1
  else
    echo "OK: $dir ($count ファイル)"
  fi
done
[ "$fail" -eq 0 ] || exit 1

pack=".claude/skills/material-writing/hana652-tech-writing-pack"
attribution=".claude/skills/material-writing/references/ATTRIBUTION.md"
expected=$(mktemp)
actual=$(mktemp)
trap 'rm -f "$expected" "$actual"' EXIT
sed -n '/<!-- BEGIN hana652-sha256 -->/,/<!-- END hana652-sha256 -->/p' "$attribution" \
  | grep -E '^[0-9a-f]{64}  ' | sort -k2 > "$expected"
if [ ! -s "$expected" ]; then
  echo "❌ $attribution に sha256 一覧がありません"
  exit 1
fi
(cd "$pack" && find . -type f -not -path '*/__pycache__/*' | sed 's#^\./##' | sort | tr '\n' '\0' | xargs -0 sha256sum) | sort -k2 > "$actual"
if ! diff -u "$expected" "$actual"; then
  echo "❌ hana652-tech-writing-pack が ATTRIBUTION.md の一覧と一致しません"
  exit 1
fi
echo "OK: hana652 $(wc -l < "$expected") ファイルが一致"
