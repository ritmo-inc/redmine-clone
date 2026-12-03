#!/usr/bin/env bash
# deploy-r2.yml の「Compute next version」（id: calc）の run をそのまま取り出し、仮のリポジトリで版を数える（#202・#205）。
# 使い方: bash material/_meta/evidence/2026-11-27/test_version_calc.sh <deploy-r2.yml> [作業フォルダ]
# 作業フォルダを省くと mktemp -d で作る。PyYAML の入った python3 が要る。
set -uo pipefail
WF="$1"
WORK="${2:-$(mktemp -d)}"
mkdir -p "$WORK"
RUN="$WORK/calc_run.sh"
python3 - "$WF" "$RUN" <<'EOF'
import sys, yaml
wf = yaml.safe_load(open(sys.argv[1]))
for job in wf["jobs"].values():
    for st in job.get("steps", []):
        if st.get("id") == "calc":
            open(sys.argv[2], "w").write(st["run"])
            sys.exit(0)
sys.exit("calc の step が見つからない")
EOF
fail=0
check() { # <期待の版> <subject> [本文]
  local want="$1" subj="$2" body="${3:-}"
  local d; d=$(mktemp -d "$WORK/bump.XXXX")
  ( cd "$d" && git init -q && git -c user.name=t -c user.email=t@example.invalid commit -q --allow-empty -m "init" &&
    git tag v0.2.1 &&
    git -c user.name=t -c user.email=t@example.invalid commit -q --allow-empty -m "$subj" -m "$body" &&
    GITHUB_OUTPUT="$d/out" bash "$RUN" >/dev/null 2>&1 )
  local got; got=$(sed -n 's/^version=//p' "$d/out")
  local shown="$subj"
  [ -n "$body" ] && shown="$subj ｜ ${body//$'\n'/ / }"
  if [ "$got" = "$want" ]; then echo "OK   $want ← $shown"; else echo "FAIL want=$want got=$got ← $shown"; fail=1; fi
  rm -rf "$d"
}
check 0.2.2 "fix: 直す"
check 0.2.2 "docs(meta): 注意" "merge commit でマージし、BREAKING CHANGE と
行頭の xxx!: を書かない注意を足した"
check 0.2.2 "docs: 説明" "途中の BREAKING-CHANGE: は数えない"
check 0.3.0 "feat: 足す"
check 0.3.0 "feat(app): 足す"
check 1.0.0 "feat!: 壊す"
check 1.0.0 "fix(api)!: 壊す"
check 1.0.0 "refactor: 変える" "BREAKING CHANGE: 古い設定を消した"
check 1.0.0 "refactor: 変える" "BREAKING-CHANGE: 古い設定を消した"
check 1.0.0 "refactor: 変える" "BREAKING CHANGE：古い設定を消した"
check 1.0.0 "Merge pull request #9 from o/develop" "feat!: PR のタイトル"
check 0.2.2 "Merge pull request #9 from o/develop" "docs: PR のタイトル"
check 0.3.0 "Merge pull request #9 from o/develop" "feat: PR のタイトル"
check 0.3.0 "docs: まとめ (#9)" "* docs: 説明
* feat(app): 足す"
check 1.0.0 "docs: まとめ (#9)" "* fix: 直す
* feat!: 壊す"
check 1.0.0 "docs: まとめ (#9)" "* BREAKING CHANGE: 古い設定を消した"
check 1.0.0 "i18n!: 文言の鍵を変える"
check 1.0.0 "build-deps(py)!: 3.14 だけにする"
check 0.2.2 "fix: 直す" "Co-Authored-By: someone <x@example.invalid>
Claude-Session: https://example.invalid/s
Co-authored-by: Devin <d@example.invalid>"
check 0.2.2 "docs: 説明" "featured な所を直す: 見出し"
check 0.2.2 'Revert "feat!: 壊す"' 'This reverts commit abc.'
check 0.2.2 "docs: 説明" "Note!: 英語の書き出し"
check 0.2.2 "docs: 説明" "* Warning!: 英語の書き出し"
check 0.2.2 "docs: 説明" "BREAKING CHANGE（全角の括弧）は脚注ではない"
check 0.2.2 "docs: 説明" "* BREAKING CHANGE，全角の読点"
exit $fail
