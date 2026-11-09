#!/usr/bin/env bash
# 並行で Day を書くときの commit の入口。build/locks/commit.lock の flock の中で動かす。
#
# 本体（redmine-clone）と reader-tree の index は書き手どうしで共有している。2人が同時に git add・commit すると、
# 相手が add したファイルを自分の commit に巻き込むか、.git/index.lock で失敗する。だから commit は全部ここを通し、
# add と commit を1つの lock の中で、名指ししたパスだけに対して行う（git add -A・git commit -a は使わない）。
# loop_runner.py の step・snapshot・fix-step・retag・prebuild と progress.json の書き込みも同じ lock ファイルを使う。
#
# 使い方:
#   commit-lock.sh commit <リポジトリ> <メッセージのファイル> <パス>...
#       名指ししたパスだけを add して commit する（git commit --only と同じ。他の人が add した物は入らない）
#   commit-lock.sh run <コマンド>...
#       lock の中でコマンドを動かす（例: commit-lock.sh run python3 scripts/loop-runner/loop_runner.py retag）
#
# 待つのは最大 COMMIT_LOCK_WAIT 秒（既定 900）。取れなければ rc=75 で止まる。
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO="$(cd "$HERE/../.." && pwd -P)"
LOCK_DIR="${LOOP_LOCK_DIR:-$REPO/build/locks}"  # 自己テストは別の置き場を使う
LOCK="$LOCK_DIR/commit.lock"
WAIT="${COMMIT_LOCK_WAIT:-900}"

usage() {
  sed -n '2,17p' "$0" >&2
  exit 2
}

[ $# -ge 1 ] || usage
mode="$1"
shift

# 中から呼ばれた loop_runner.py が同じ lock を二重に取って止まらないよう、持っていることを環境変数で渡す
locked() {
  if [ "${COMMIT_LOCK_HELD:-}" = "$LOCK" ]; then
    "$@"
    return
  fi
  mkdir -p "$LOCK_DIR"
  exec 9>>"$LOCK"
  if ! flock -w "$WAIT" 9; then
    echo "❌ $LOCK の lock を ${WAIT} 秒待っても取れません（別の書き手が止まったまま持っている可能性）" >&2
    exit 75
  fi
  # lock は fd 9 を閉じたとき（このシェルが終わったとき）に外れる。失敗で set -e が抜けても残らない
  COMMIT_LOCK_HELD="$LOCK" "$@"
}

do_commit() {
  local repo="$1" msg="$2"
  shift 2
  [ $# -ge 1 ] || { echo "❌ commit するパスを1つ以上名指しします" >&2; exit 2; }
  [ -f "$msg" ] || { echo "❌ メッセージのファイルがありません: $msg" >&2; exit 2; }
  local p
  for p in "$@"; do
    case "$p" in
      -*|.|./|'*'|:/) echo "❌ パスの代わりにオプションか全体の指定が来ました: ${p}（ファイルを名指しします）" >&2; exit 2 ;;
    esac
  done
  # 消したファイルも名指しで記録できるよう -A をパスに限って使う
  git -C "$repo" add -A -- "$@"
  if git -C "$repo" diff --cached --quiet -- "$@"; then
    echo "❌ 名指ししたパスに commit する変更がありません: $*" >&2
    exit 1
  fi
  git -C "$repo" commit -q -F "$msg" --only -- "$@"
  git -C "$repo" log --oneline -1
}

case "$mode" in
  commit)
    [ $# -ge 3 ] || usage
    locked do_commit "$@"
    ;;
  run)
    [ $# -ge 1 ] || usage
    locked "$@"
    ;;
  *)
    usage
    ;;
esac
