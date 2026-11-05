#!/bin/bash
# 本番（render.yaml）と同じビルドと起動を、共有状態を変えずに確かめる（プラン Phase 3.5 検証3）。
# 使い方: render_smoke.sh <commit> <label> <python 実行ファイル>
# 1回の実行で: Postgres を1つ立て、DATABASE_URL のスキーム postgres:// と postgresql:// のそれぞれについて
#   git archive のコピー・素の venv・envVars の流し込み・buildCommand の各行・環境の記録・startCommand・
#   upgrade/seed/HTTP・psql の行数を取り、最後に自分が起動したプロセスだけを PID で止める。
set -u
P35=/tmp/claude-0/-home-user/76fa41b3-0528-4d97-837b-7b17437a9e89/scratchpad/p35
SP=/tmp/claude-0/-home-user/76fa41b3-0528-4d97-837b-7b17437a9e89/scratchpad
REPO=/home/user/redmine-clone
TOOLS=$P35/tools
COMMIT=$(git -C "$REPO" rev-parse --verify "$1^{commit}") || exit 2
LABEL=$2
PYEXE=$3
R=$P35/smoke-$(date +%Y%m%d-%H%M%S)-$LABEL
mkdir -p "$R/cache/poetry" "$R/cache/pip"
exec > >(tee "$R/run.log") 2>&1

step() { echo; echo "##### $*"; }

step "(0) 隔離: commit=$COMMIT label=$LABEL run=$R"
# プランは `df -h / /mnt/e`。/mnt/e が無い環境では df が rc=1 になるので、その旨も残す
{ df -h / /mnt/e 2>&1; echo "(df rc=$?)"; [ -e /mnt/e ] || echo "/mnt/e はこの環境に無い（$(ls -d /mnt/e 2>&1)）。/ だけを見た"; } | tee "$R/df.txt"
git -C "$REPO" status --short > "$R/worktree-before.txt"
(cd / && poetry config --list) > "$R/before-global.txt" 2>&1
echo "before-global: $(wc -l < "$R/before-global.txt") 行（$(command -v poetry)）"

step "(a') Postgres を $R/pg に立てる（root では initdb できないので user namespace で uid 1000 に写す）"
PGBIN=/usr/lib/postgresql/16/bin
UNS=(unshare --user --map-user=1000 --map-group=1000)
PGD=$R/pg
mkdir -p "$PGD"
python3 -c 'import secrets;print(secrets.token_hex(16))' > "$PGD/pw"
PGPORT=$(python3 -c 'import socket;s=socket.socket();s.bind(("127.0.0.1",0));print(s.getsockname()[1])')
"${UNS[@]}" "$PGBIN/initdb" -D "$PGD/data" -U smoke --pwfile="$PGD/pw" -A scram-sha-256 -E UTF8 > "$PGD/initdb.log" 2>&1 \
  || { echo "initdb 失敗"; tail "$PGD/initdb.log"; exit 1; }
"${UNS[@]}" "$PGBIN/pg_ctl" -D "$PGD/data" -l "$PGD/pg.log" \
  -o "-p $PGPORT -c listen_addresses=127.0.0.1 -c unix_socket_directories=''" -w start || { tail "$PGD/pg.log"; exit 1; }
PGPID=$(head -1 "$PGD/data/postmaster.pid")
echo "postgres pid=$PGPID port=$PGPORT"
ps -o pid,ppid,user,cmd -p "$PGPID"
PSQL=(env PGPASSWORD="$(cat "$PGD/pw")" psql -X -q -h 127.0.0.1 -p "$PGPORT" -U smoke)
for s in postgres postgresql; do "${PSQL[@]}" -d postgres -c "create database smoke_$s"; done

PASS_ENV=()
for k in HTTPS_PROXY https_proxy HTTP_PROXY http_proxy NO_PROXY no_proxy SSL_CERT_FILE PIP_CERT REQUESTS_CA_BUNDLE CURL_CA_BUNDLE UV_NATIVE_TLS; do
  [ -n "${!k:-}" ] && PASS_ENV+=("$k=${!k}")
done

for s in postgres postgresql; do
  W=$R/$s
  mkdir -p "$W"/{src,home,poetry-config,xdg,xdg-cache,xdg-data,render-bin}
  step "[$s] コピー: git archive $COMMIT"
  git -C "$REPO" archive "$COMMIT" | tar -x -C "$W/src"

  step "[$s] (a) uv で素の venv（--seed で pip を入れる。Render の venv にも pip がある）"
  # RENDER_LAYOUT=1: Render の Python ランタイムと同じく venv をリポジトリ直下の .venv に置き（VENV_ROOT=/opt/render/project/src/.venv）、
  # build に CI=true、起動に GUNICORN_CMD_ARGS（--preload --access-logfile - --bind）を渡す（render.com/docs/environment-variables）
  VENV=$W/venv; [ "${RENDER_LAYOUT:-0}" = 1 ] && VENV=$W/src/.venv
  UV_CACHE_DIR=$P35/uv-cache uv venv --seed --python "$PYEXE" "$VENV" > "$W/uv.log" 2>&1 || { cat "$W/uv.log"; exit 1; }
  # NO_VIRTUAL_ENV=1: venv/bin を PATH の先頭に置くだけで、VIRTUAL_ENV は渡さない（Render が build で venv を有効にしているかは docs に無いので、両方を試す）
  VENV_VAR=("VIRTUAL_ENV=$VENV"); [ "${NO_VIRTUAL_ENV:-0}" = 1 ] && VENV_VAR=()
  RENDER_VARS=(); [ "${RENDER_LAYOUT:-0}" = 1 ] && RENDER_VARS=("VENV_ROOT=$VENV")
  BASE=(env -i "PATH=$VENV/bin:$W/render-bin:/usr/bin:/bin" "HOME=$W/home" "${VENV_VAR[@]}" "${RENDER_VARS[@]}" LANG=C.UTF-8
        "POETRY_CONFIG_DIR=$W/poetry-config" "POETRY_CACHE_DIR=$R/cache/poetry" "PIP_CACHE_DIR=$R/cache/pip"
        "XDG_CONFIG_HOME=$W/xdg" "XDG_CACHE_HOME=$W/xdg-cache" "XDG_DATA_HOME=$W/xdg-data" "${PASS_ENV[@]}")
  PREFIX=$("${BASE[@]}" python -c 'import sys;print(sys.prefix)')
  { echo "sys.prefix=$PREFIX"; echo "which python: $("${BASE[@]}" which python)"; echo "which pip: $("${BASE[@]}" which pip)";
    echo "python: $("${BASE[@]}" python -V)"; } | tee "$W/a-venv.txt"
  [ "$PREFIX" = "$VENV" ] || { echo "中止: sys.prefix が venv を指していない"; exit 1; }

  step "[$s] (a'') render.yaml の envVars を流し込む"
  python3 "$TOOLS/render_envvars.py" "$W/src/render.yaml" "$s://smoke:$(cat "$PGD/pw")@127.0.0.1:$PGPORT/smoke_$s" \
      "$W/envvars.env" "$W/envvars.txt" || { echo "中止: envVars に想定外の形"; exit 1; }
  cat "$W/envvars.txt"
  mapfile -d '' ENVV < "$W/envvars.env"
  getv() { local kv; for kv in "${ENVV[@]}"; do [ "${kv%%=*}" = "$1" ] && { echo "${kv#*=}"; return; }; done; }
  PYV=$("${BASE[@]}" python -c 'import platform;print(platform.python_version())')
  echo "PYTHON_VERSION=$(getv PYTHON_VERSION) venv=$PYV"
  [ "$(getv PYTHON_VERSION)" = "$PYV" ] || { echo "中止: PYTHON_VERSION と venv の版が違う"; exit 1; }
  # Render が Python ランタイムに入れておく Poetry。POETRY_VERSION があればその版、無ければ既定（2025-06-12 以降に作ったサービスは 2.1.3）
  PV=$(getv POETRY_VERSION); PV=${PV:-2.1.3}
  case "$PV" in 2.5.1) PBIN=$SP/pv/bin/poetry ;; 2.1.3) PBIN=$SP/pv213/bin/poetry ;; *) echo "中止: Poetry $PV を用意していない"; exit 1 ;; esac
  ln -s "$PBIN" "$W/render-bin/poetry"
  echo "Render 側の Poetry を模したもの: $W/render-bin/poetry -> ${PBIN}（$("$PBIN" --version)）。PATH は venv/bin の後ろ"

  step "[$s] (b) buildCommand を書かれた順に1行ずつ（各行は別の bash -c。失敗しても次の行へ進めて rc を残す）"
  python3 -c 'import sys,yaml;[print(l) for l in yaml.safe_load(open(sys.argv[1]))["services"][0]["buildCommand"].splitlines() if l.strip()]' \
      "$W/src/render.yaml" > "$W/build-lines.txt"
  : > "$W/build-rc.txt"
  n=0
  while IFS= read -r line; do
    n=$((n+1))
    BUILD_VARS=(); [ "${RENDER_LAYOUT:-0}" = 1 ] && BUILD_VARS=(CI=true)
    (cd "$W/src" && "${BASE[@]}" "${ENVV[@]}" "${BUILD_VARS[@]}" bash -c "$line") > "$W/build-$n.log" 2>&1
    rc=$?
    printf '%s\trc=%s\t%s\n' "$n" "$rc" "$line" | tee -a "$W/build-rc.txt"
    tail -3 "$W/build-$n.log" | sed 's/^/    | /'
  done < "$W/build-lines.txt"

  step "[$s] (b') 依存がどの環境に入ったか"
  rec() { local out rc; out=$(cd "$W/src" && "${BASE[@]}" "${ENVV[@]}" bash -c "$1" 2>&1); rc=$?; printf '$ %s\n%s\n(rc=%s)\n' "$1" "$out" "$rc"; }
  {
    rec 'which python gunicorn poetry'
    rec 'poetry --version'
    rec 'poetry env info -p'
    rec 'poetry config virtualenvs.create'
    rec 'python -c "import sys;print(sys.prefix)"'
    rec 'python -c "import flask_migrate;print(flask_migrate.__file__)"'
    rec 'python -c "import psycopg;print(psycopg.__version__, psycopg.pq.__impl__, psycopg.__file__)"'
    rec 'python -c "import psycopg2;print(psycopg2.__version__)"'
    rec 'ls -d .venv && ls .venv/bin | grep -E "^(gunicorn|flask|python)$"'
  } | tee "$W/b-env.txt"

  step "[$s] (b'') buildCommand の poetry install の行を、Render が入れる Poetry（render-bin/poetry）で --dry-run"
  # (b) では build の行が PATH で先に見つけた poetry で動く（修正前は2行目の pip install poetry が venv に入れた版）。
  # ここでは Render 自身の版（POETRY_VERSION、無ければ既定 2.1.3）で同じ引数を受け付けるかを、何も入れずに確かめる
  {
    echo "Render の Poetry の代わり: $("$W/render-bin/poetry" --version)"
    grep -E '^[[:space:]]*poetry install' "$W/build-lines.txt" | while IFS= read -r line; do
      args=${line#*poetry }
      out=$(cd "$W/src" && "${BASE[@]}" "${ENVV[@]}" bash -c "\"$W/render-bin/poetry\" $args --dry-run" 2>&1); rc=$?
      printf '$ render-bin/poetry %s --dry-run\n%s\n(rc=%s)\n' "$args" "$(printf '%s\n' "$out" | tail -n 15)" "$rc"
    done
  } | tee "$W/b2-render-poetry.txt"

  step "[$s] (d) startCommand"
  START=$(python3 -c 'import sys,yaml;print(yaml.safe_load(open(sys.argv[1]))["services"][0]["startCommand"])' "$W/src/render.yaml")
  HC=$(python3 -c 'import sys,yaml;print(yaml.safe_load(open(sys.argv[1]))["services"][0].get("healthCheckPath",""))' "$W/src/render.yaml")
  APPPORT=$(python3 -c 'import socket;s=socket.socket();s.bind(("127.0.0.1",0));print(s.getsockname()[1])')
  echo "startCommand: ${START}（PORT=${APPPORT}。Render は PORT を渡す）"
  START_VARS=(); [ "${RENDER_LAYOUT:-0}" = 1 ] && START_VARS=("GUNICORN_CMD_ARGS=--preload --access-logfile - --bind=0.0.0.0:$APPPORT")
  (cd "$W/src" && exec setsid "${BASE[@]}" "${ENVV[@]}" "PORT=$APPPORT" "${START_VARS[@]}" bash -c "$START") > "$W/start.log" 2>&1 &
  SPID=$!
  echo "start pid=${SPID}（setsid で新しいプロセスグループ。止めるときはこのグループだけ）"
  up=0
  for i in $(seq 1 90); do
    if curl -s -o /dev/null "http://127.0.0.1:$APPPORT/"; then up=1; break; fi
    kill -0 "$SPID" 2>/dev/null || break
    sleep 1
  done
  echo "listening=$up after ${i}s"; tail -5 "$W/start.log" | sed 's/^/    | /'

  step "[$s] (e) upgrade・seed・ヘルスチェック・主要 URL・psql"
  {
    rec 'flask db upgrade'
    rec 'flask db current'
    rec 'flask seed'
    rec 'python -c "from app import create_app, db
app = create_app()
with app.app_context():
    print(db.engine.url.render_as_string(hide_password=True), db.engine.dialect.driver)"'
    rec 'ls -la instance 2>&1; ls instance/*.db 2>/dev/null'
  } | tee "$W/e-db.txt"
  if [ "$up" = 1 ]; then
    python3 "$TOOLS/http_smoke.py" "http://127.0.0.1:$APPPORT" "$HC" "$W/http.json" | tee "$W/http.txt"
    if [ "${PLAYWRIGHT:-0}" = 1 ]; then
      NODE_PATH=/opt/node22/lib/node_modules node "$TOOLS/dom_check.js" "http://127.0.0.1:$APPPORT" "$W/dom.json" 2>&1 | tee "$W/dom.txt"
    fi
  else
    echo "サーバーが起動しなかったので HTTP は確かめられない" | tee "$W/http.txt"
  fi
  {
    echo "== psql: smoke_$s の public スキーマのテーブルと行数"
    TABLES=$("${PSQL[@]}" -d "smoke_$s" -At -c "select tablename from pg_tables where schemaname='public' order by 1")
    [ -z "$TABLES" ] && echo "(テーブル 0 本)"
    for t in $TABLES; do echo "$t $("${PSQL[@]}" -d "smoke_$s" -At -c "select count(*) from \"$t\"")"; done
    if ls "$W/src/instance/"*.db >/dev/null 2>&1; then
      for f in "$W/src/instance/"*.db; do
        echo "== sqlite: ${f#$W/src/}（Postgres の代わりにアプリが書いた先）"
        python3 -c 'import sqlite3,sys
c=sqlite3.connect(sys.argv[1])
for (t,) in c.execute("select name from sqlite_master where type=\"table\" order by 1"):
    print(t, c.execute(f"select count(*) from \"{t}\"").fetchone()[0])' "$f"
      done
    fi
  } | tee "$W/psql-counts.txt"

  step "[$s] (f) 自分が起動したプロセスグループ $SPID だけを止める"
  ps -o pid,pgid,cmd -g "$SPID" 2>/dev/null | tee "$W/procs-before-stop.txt"
  kill -TERM -- "-$SPID" 2>/dev/null
  for i in $(seq 1 30); do pgrep -g "$SPID" >/dev/null || break; sleep 1; done
  { echo "start pid=${SPID}（pgid も同じ）を TERM で止めた後、pgrep -g $SPID:"
    if pgrep -g "$SPID" >/dev/null; then echo "残っている: $(pgrep -g "$SPID" | tr '\n' ' ')"; else echo "pgid $SPID のプロセスは 0 件"; fi
  } | tee "$W/stop.txt"
  wait "$SPID" 2>/dev/null
done

step "(f) Postgres（pid ${PGPID}）を止める"
"${UNS[@]}" "$PGBIN/pg_ctl" -D "$PGD/data" -m fast -w stop
for i in $(seq 1 20); do kill -0 "$PGPID" 2>/dev/null || break; sleep 1; done
{ echo "pg_ctl stop の後、kill -0 $PGPID:"
  if kill -0 "$PGPID" 2>/dev/null; then echo "postgres pid $PGPID が残っている"; else echo "postgres pid $PGPID は消えた"; fi
  echo "ps -o pid,cmd -p $PGPID:"; ps -o pid,cmd -p "$PGPID" || echo "(該当なし)"
} | tee "$R/stop.txt"
(cd / && poetry config --list) > "$R/after-global.txt" 2>&1
if diff "$R/before-global.txt" "$R/after-global.txt" > "$R/global-diff.txt"; then echo "グローバルの poetry 設定 diff 0"; else echo "diff あり"; cat "$R/global-diff.txt"; fi
git -C "$REPO" status --short > "$R/worktree-after.txt"
if diff "$R/worktree-before.txt" "$R/worktree-after.txt" > "$R/worktree-diff.txt"; then echo "作業ツリーの status は実行前と同じ" | tee -a "$R/stop.txt"
else echo "作業ツリーの status が実行前と違う（worktree-diff.txt）" | tee -a "$R/stop.txt"; cat "$R/worktree-diff.txt"; fi
echo "RUN_DIR=$R"
