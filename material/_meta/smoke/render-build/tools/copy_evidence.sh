#!/bin/bash
# スモークの証跡を material/_meta/smoke/render-build/<label>/ へ写す。scratch の長いパスは $RUN に置き換え、パスワードが残っていないことを確かめる。
# 使い方: copy_evidence.sh <run dir> <label>
set -eu
RUN=$1; LABEL=$2
DST=/home/user/redmine-clone/material/_meta/smoke/render-build/$LABEL
rm -rf "$DST"; mkdir -p "$DST"
san() { sed -e "s#$RUN#\$RUN#g" -e 's#/tmp/claude-0/-home-user/76fa41b3-0528-4d97-837b-7b17437a9e89/scratchpad#$SCRATCH#g' "$1"; }
PW=$(cat "$RUN/pg/pw")
for f in df.txt before-global.txt after-global.txt global-diff.txt stop.txt worktree-before.txt worktree-after.txt worktree-diff.txt; do [ -f "$RUN/$f" ] && san "$RUN/$f" > "$DST/$f"; done
for s in postgres postgresql; do
  W=$RUN/$s; D=$DST/$s; mkdir -p "$D"
  for f in a-venv.txt envvars.txt build-rc.txt b-env.txt b2-render-poetry.txt e-db.txt psql-counts.txt http.txt http.json dom.txt dom.json procs-before-stop.txt stop.txt; do
    [ -f "$W/$f" ] && san "$W/$f" > "$D/$f"
  done
  for f in "$W"/build-*.log "$W/start.log"; do
    [ -f "$f" ] || continue
    b=$(basename "$f" .log)
    [ "$b" = build-rc ] && continue
    if [ "$(wc -l < "$f")" -le 50 ]; then { echo "# 全文"; cat "$f"; } | san /dev/stdin > "$D/$b.txt"
    else { echo "# 先頭20行と末尾20行（全文は scratch の \$RUN/$s/$(basename "$f")）"; head -n 20 "$f"; echo "# ……"; tail -n 20 "$f"; } | san /dev/stdin > "$D/$b.txt"; fi
  done
done
if grep -rqF "$PW" "$DST"; then echo "パスワードが残っている"; exit 1; fi
echo "copied to $DST ($(find "$DST" -type f | wc -l) files)"
