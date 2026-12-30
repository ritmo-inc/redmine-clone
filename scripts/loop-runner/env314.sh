# Python 3.14.6 と Poetry 2.5.3 の検査用の環境を、リポジトリの外の1つのフォルダに作って有効にする。
# 使い方（bash で source する。初回だけ Python と Poetry をダウンロードする）:
#   source scripts/loop-runner/env314.sh <置き場のフォルダ>   # 例: そのセッションの scratchpad/env314
#   poetry install --no-interaction && bash script/ci-fast.sh && poetry run pytest
# なぜ要るか: pyproject は python >=3.14 を求めるが、リポジトリの .venv は 3.11.11 のままで `poetry run` が動かない。
# .venv を作り直すかはユーザー判断待ち（roadmap.md）なので、venv はリポジトリの外に作る。
# HOME は変えない（変えると git commit の author が取れなくなる。以前の env314.sh で起きた）。
# Poetry の設定・キャッシュは置き場の中に向けるので、グローバルの poetry 設定は変わらない。
if [[ -z "${1:-}" ]]; then
  echo "使い方: source scripts/loop-runner/env314.sh <置き場のフォルダ>" >&2
  return 2 2>/dev/null || exit 2
fi
E314_ROOT="$(mkdir -p "$1" && cd "$1" && pwd)"
export UV_PYTHON_INSTALL_DIR="$E314_ROOT/uv-python" UV_CACHE_DIR="$E314_ROOT/uv-cache"
export POETRY_CONFIG_DIR="$E314_ROOT/poetry-config" POETRY_CACHE_DIR="$E314_ROOT/poetry-cache"
export PIP_CACHE_DIR="$E314_ROOT/pip-cache"
export POETRY_VIRTUALENVS_IN_PROJECT=false POETRY_VIRTUALENVS_PATH="$E314_ROOT/venvs"
export PYTHONDONTWRITEBYTECODE=1
E314_POETRY_VERSION=2.5.3
if [[ ! -x "$E314_ROOT/poetry/bin/poetry" ]]; then
  uv python install 3.14.6 || { echo "uv python install 3.14.6 に失敗" >&2; return 1 2>/dev/null || exit 1; }
  # Poetry 自身は system の python3 の venv に入れる（プロジェクトの venv とは別）
  python3 -m venv "$E314_ROOT/poetry" || { echo "Poetry の venv 作成に失敗" >&2; return 1 2>/dev/null || exit 1; }
fi
if ! "$E314_ROOT/poetry/bin/poetry" --version 2>/dev/null | grep -qF "version ${E314_POETRY_VERSION}"; then
  "$E314_ROOT/poetry/bin/pip" install --quiet "poetry==${E314_POETRY_VERSION}" ||
    { echo "Poetry ${E314_POETRY_VERSION} の導入に失敗" >&2; return 1 2>/dev/null || exit 1; }
fi
export PATH="$E314_ROOT/poetry/bin:$PATH"
E314_PY="$(uv python find 3.14.6)" || { echo "3.14.6 が見つからない" >&2; return 1 2>/dev/null || exit 1; }
( cd "$(git rev-parse --show-toplevel)" && poetry env use "$E314_PY" >/dev/null ) ||
  { echo "poetry env use に失敗" >&2; return 1 2>/dev/null || exit 1; }
echo "env314: python $("$E314_PY" -V 2>&1 | cut -d' ' -f2) / $(poetry --version) / venvs=$POETRY_VIRTUALENVS_PATH"
