#!/usr/bin/env python3
"""配布用 ZIP に何が入るかを、`Makefile` の `zip-export` から読み出す。

移植元（姉妹教材）で見つかった最も重い1件は、本文8箇所が「このリポジトリの ◯◯ と見比べて
確認してください」と書いていたことだった。ZIP にはその照合先が入っておらず、買った人の手元に無い。

「ZIP に何が入るか」を検査側へ書き写すと、`Makefile` を変えたときに写した側が古くなる。
ここでは `Makefile` の `zip-export` ターゲットの `zip -r` 行を読んで組み立てる。
ZIP の作り方が変われば、この判定も一緒に動く。ZIP の中身そのものは Phase 3.7 で設計し直す
（今の定義は完成品の `app/` `tests/` を含む）。ここは「今の定義を正しく読む」ことだけを受け持つ。

## zip の除外規則の読み方

`zip -r out.zip . -x PATTERN ... -x@FILE` は、格納名（`app/__init__.py` のような
先頭に `./` の付かない相対パス）が PATTERN 全体に一致するときに除外する。
`*` は `/` も含む任意の文字列に一致する（`-ws` を付けない既定の動作）。
`-x@FILE` は FILE の各行をそのままパターンとして読む。`.gitignore` の書式
（末尾 `/` でディレクトリ、`!` で否定）は解釈しない。たとえば `.gitignore` の
`__pycache__/` は格納名 `__pycache__/` にしか一致せず、その中のファイルは除外しない。
この関数群は zip と同じく `fnmatch` の一致で判定し、git の解釈で補わない。
補うと、実際の ZIP に入るファイルを「入らない」と予測してしまう。
"""

from __future__ import annotations

import fnmatch
import re
import shlex
import subprocess
from functools import cache
from pathlib import Path

__all__ = [
    "REPO_ROOT",
    "MAKEFILE",
    "zip_command",
    "zip_exclude_patterns",
    "zip_exclude_files",
    "exclude_patterns",
    "is_in_zip",
    "predict_entries",
    "tracked_files",
    "in_zip",
    "not_in_zip",
]

REPO_ROOT = Path(__file__).resolve().parents[2]
MAKEFILE = REPO_ROOT / "Makefile"
TARGET = "zip-export"


def _recipe(text: str, target: str) -> list[str]:
    """Makefile から target のレシピ行を、行末 `\\` の継続をつないで返す。"""
    lines = text.splitlines()
    out: list[str] = []
    inside = False
    buf = ""
    for line in lines:
        if not inside:
            if re.match(rf"^{re.escape(target)}\s*:", line):
                inside = True
            continue
        if line.startswith("\t"):
            body = line[1:]
            if body.rstrip().endswith("\\"):
                buf += body.rstrip()[:-1] + " "
                continue
            out.append((buf + body).strip())
            buf = ""
            continue
        if line.strip() == "" and not buf:
            continue
        break
    return out


@cache
def zip_command(makefile: Path = MAKEFILE) -> tuple[str, ...]:
    """`zip-export` の `zip -r` 行を、シェルの規則で語に割って返す。"""
    for line in _recipe(makefile.read_text(encoding="utf-8"), TARGET):
        words = shlex.split(line)
        if words[:2] == ["zip", "-r"]:
            return tuple(words)
    raise ValueError(f"{makefile} の {TARGET} に `zip -r` 行がありません")


def _parse(words: tuple[str, ...]) -> tuple[tuple[str, ...], tuple[str, ...]]:
    patterns: list[str] = []
    files: list[str] = []
    i = 0
    while i < len(words):
        w = words[i]
        if w.startswith("-x@"):
            files.append(w[3:])
        elif w == "-x":
            # `-x` の後ろは、次の `-` で始まる語までが全部パターン。
            i += 1
            while i < len(words) and not words[i].startswith("-"):
                patterns.append(words[i])
                i += 1
            continue
        i += 1
    return tuple(patterns), tuple(files)


def zip_exclude_patterns(makefile: Path = MAKEFILE) -> tuple[str, ...]:
    """`-x "pattern"` で直接書かれた除外パターン。"""
    return _parse(zip_command(makefile))[0]


def zip_exclude_files(makefile: Path = MAKEFILE) -> tuple[str, ...]:
    """`-x@FILE` で読み込まれるパターンファイル（リポジトリ直下からの相対）。"""
    return _parse(zip_command(makefile))[1]


@cache
def exclude_patterns(makefile: Path = MAKEFILE, root: Path = REPO_ROOT) -> tuple[str, ...]:
    """zip が実際に使う除外パターンの全部（直接書いたもの + `-x@FILE` の各行）。"""
    out = list(zip_exclude_patterns(makefile))
    for name in zip_exclude_files(makefile):
        path = root / name
        if path.is_file():
            # zip は空行も含めて各行をそのまま読む。空のパターンは何にも一致しない。
            out.extend(line for line in path.read_text(encoding="utf-8").splitlines() if line)
    return tuple(out)


def is_in_zip(name: str, patterns: tuple[str, ...]) -> bool:
    """格納名 name がパターンのどれにも一致しなければ True（zip と同じ一致規則）。"""
    return not any(fnmatch.fnmatchcase(name, p) for p in patterns)


def predict_entries(files: list[str], patterns: tuple[str, ...]) -> list[str]:
    """ファイル一覧のうち ZIP に入るものを返す（ディレクトリの格納名は含めない）。"""
    return sorted(f for f in files if is_in_zip(f, patterns))


@cache
def tracked_files(root: Path = REPO_ROOT) -> tuple[str, ...]:
    out = subprocess.run(
        ["git", "-C", str(root), "ls-files", "-z"],
        check=True, capture_output=True, text=True,
    ).stdout
    return tuple(f for f in out.split("\0") if f)


def in_zip(location: str) -> bool:
    """教材が名指しした置き場（ファイルかディレクトリ）が ZIP に入るなら True。

    ディレクトリ（末尾 `/`、または配下に tracked ファイルを持つ名前）は、
    配下のファイルが1つでも入れば入るとみなす。
    """
    patterns = exclude_patterns()
    files = tracked_files()
    loc = location.rstrip("/")
    if loc in files:
        return is_in_zip(loc, patterns)
    under = [f for f in files if f.startswith(loc + "/")]
    return any(is_in_zip(f, patterns) for f in under)


def not_in_zip(location: str) -> bool:
    return not in_zip(location)
