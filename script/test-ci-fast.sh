#!/usr/bin/env bash
# script/ci-fast.sh が black・isort・flake8・mypy を順に全部動かし、途中の失敗を握りつぶさないことを確かめる。
# poetry を偽物に差し替え、FAIL_TOOL に指定した道具だけを失敗させる。
set -euo pipefail
repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
fixture="$(mktemp -d)"
trap 'rm -rf "$fixture"' EXIT
mkdir "$fixture/script" "$fixture/bin"
cp "$repo_root/script/ci-fast.sh" "$fixture/script/ci-fast.sh"
cat > "$fixture/bin/poetry" <<'MOCK'
#!/usr/bin/env bash
printf '%s\n' "$2" >> "$COMMAND_LOG"
if [ "$2" = "$FAIL_TOOL" ]; then exit 42; fi
MOCK
chmod +x "$fixture/bin/poetry"
export PATH="$fixture/bin:$PATH"
export COMMAND_LOG="$fixture/commands"
# なぜ: 途中の道具が失敗したら ci-fast.sh も失敗し、後ろの検査を成功扱いしないこと。
for tool in black isort flake8 mypy; do
  export FAIL_TOOL="$tool"
  : > "$COMMAND_LOG"
  if bash "$fixture/script/ci-fast.sh" > "$fixture/output" 2>&1; then
    echo "FAIL $tool failure was ignored"
    exit 1
  fi
  test "$(tail -1 "$COMMAND_LOG")" = "$tool"
done
export FAIL_TOOL=none
: > "$COMMAND_LOG"
bash "$fixture/script/ci-fast.sh" > "$fixture/output" 2>&1
test "$(tr '\n' ' ' < "$COMMAND_LOG")" = 'black isort flake8 mypy '
echo "OK script/ci-fast.sh executes every check and preserves failures"
