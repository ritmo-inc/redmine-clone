#!/usr/bin/env bash
set -euo pipefail
repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
fixture="$(mktemp -d)"
trap 'rm -rf "$fixture"' EXIT
mkdir "$fixture/script" "$fixture/bin"
cp "$repo_root/script/ci-fast.sh" "$fixture/script/ci-fast.sh"
cp "$repo_root/Taskfile.yml" "$fixture/Taskfile.yml"
cat > "$fixture/bin/poetry" <<'MOCK'
#!/usr/bin/env bash
printf '%s\n' "$2" >> "$COMMAND_LOG"
if [ "$2" = "$FAIL_TOOL" ]; then exit 42; fi
MOCK
chmod +x "$fixture/bin/poetry"
export PATH="$fixture/bin:$PATH"
export COMMAND_LOG="$fixture/commands"
# なぜ: 共通入口が途中の失敗を伝播し、後続の検査を誤って成功扱いしない。
for tool in black isort flake8 mypy; do
  export FAIL_TOOL="$tool"
  : > "$COMMAND_LOG"
  if task --taskfile "$fixture/Taskfile.yml" ci:fast > "$fixture/output" 2>&1; then
    echo "FAIL $tool failure was ignored"
    exit 1
  fi
  test "$(tail -1 "$COMMAND_LOG")" = "$tool"
done
export FAIL_TOOL=none
: > "$COMMAND_LOG"
task --taskfile "$fixture/Taskfile.yml" ci:fast > "$fixture/output" 2>&1
test "$(tr '\n' ' ' < "$COMMAND_LOG")" = 'black isort flake8 mypy '
export FAIL_TOOL=pytest
: > "$COMMAND_LOG"
if task --taskfile "$fixture/Taskfile.yml" ci > "$fixture/output" 2>&1; then
  echo "FAIL ci accepted a failed pytest"
  exit 1
fi
test "$(tr '\n' ' ' < "$COMMAND_LOG")" = 'black isort flake8 mypy pytest '
export FAIL_TOOL=none
: > "$COMMAND_LOG"
task --taskfile "$fixture/Taskfile.yml" ci > "$fixture/output" 2>&1
test "$(tr '\n' ' ' < "$COMMAND_LOG")" = 'black isort flake8 mypy pytest '
echo "OK shared lint/full CI entries execute every check and preserve failures"
