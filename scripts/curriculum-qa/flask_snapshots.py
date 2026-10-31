#!/usr/bin/env python3
"""教材のコードブロック（フェンス）を読者の手元のツリーに当てる差し込みエンジン。

規則の定義は material/_meta/fence-spec.md だけにある。ここはその実装で、loop-runner（apply_day）と
フックの filepath 一致検査（material_filepath_frame.py）が同じ関数を呼ぶ。片方だけ規則を変えると、
「ループは緑なのにフックが deny する」「フックは通るのにツリーが組めない」が起きるため。

コマンド:
  apply <dayNN.md> <tree>       Day の Markdown のフェンスを tree に当てる
  tree <N> <out>                日割りの Day N の正しいツリー（fence-spec §7）を out に書く（写経のファイルだけ）
  generate [--days 4-29] [--out build/fence-drafts]
                                日割りだけから Day ごとのフェンスを Markdown に書き出す（教材が無い段階の検証用）
  roundtrip [--out build/fence-roundtrip]
                                Day0 の scaffold に Day1〜29 の生成フェンスを順に当て、各 Day のツリーと、
                                最後に app/ と1バイトも違わないかを見る
"""

from __future__ import annotations

import argparse
import ast
import json
import re
import shutil
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_day_budget as cdb  # noqa: E402
from curriculum_blocks import (  # noqa: E402
    FILEPATH,
    REAL_PREFIXES,
    REAL_ROOT_FILES,
    _split_target,
    filepath_value,
)
from markdown_scan import fence_states  # noqa: E402

REPO = Path(__file__).resolve().parents[2]
FENCE_LANGS = frozenset({"python", "py", "html", "jinja", "yaml", "yml", "toml", "ini"})
OPS = {"を置き換え": "replace", "の後に追加": "after", "の前に追加": "before", "に追加": "imports"}
WHOLE_FILE = "ファイル全体"
IMPORT = "import"
_WRAP = {
    "hash": re.compile(r"^\s*#\s?(.*?)\s*$"),
    "jinja": re.compile(r"^\s*\{#\s*(.*?)\s*#\}\s*$"),
    "html": re.compile(r"^\s*<!--\s*(.*?)\s*-->\s*$"),
}
_MARK = re.compile(r"^◆\s*(?P<target>.+?)\s*(?P<op>を置き換え|の後に追加|の前に追加|に追加)$")
ELLIPSIS = "..."


class FenceError(Exception):
    """フェンスが fence-spec に合わない、または当てられない。"""


@dataclass
class Section:
    op: str  # whole / replace / after / before / imports
    target: str | None
    lines: list[str]
    lineno: int  # Markdown の中の印の行（whole はブロックの開始行）


@dataclass
class Fence:
    path: str
    lang: str
    source: str
    lineno: int
    body: list[str]
    sections: list[Section] = field(default_factory=list)

    @property
    def mode(self) -> str:
        return "whole" if self.sections and self.sections[0].op == "whole" else "anchor"


# ---------------------------------------------------------------- 書式


def style_of(path: str) -> str:
    if path.endswith(".html"):
        return "jinja" if path.startswith("app/templates/") else "html"
    return "hash"


def is_python(path: str) -> bool:
    return path.endswith(".py")


def is_writing_target(target: str) -> bool:
    return target.startswith(REAL_PREFIXES) or target in REAL_ROOT_FILES


def comment_inner(line: str, style: str) -> str | None:
    m = _WRAP[style].match(line)
    return m.group(1) if m else None


def is_ellipsis(line: str, style: str) -> bool:
    return comment_inner(line, style) == ELLIPSIS


def parse_marker(line: str, style: str) -> tuple[str, str] | None:
    """印の行なら (操作, 単位) を返す。◆ で始まるのに読めない印は FenceError。"""
    inner = comment_inner(line, style)
    if inner is None or not inner.startswith("◆"):
        return None
    m = _MARK.match(inner)
    if not m:
        raise FenceError(f"印の書式が読めません: {line.strip()!r}（fence-spec §3）")
    return OPS[m.group("op")], m.group("target")


def _check_marker(path: str, op: str, target: str) -> None:
    style = style_of(path)
    if target == IMPORT:
        if not is_python(path):
            raise FenceError(f"{path}: import の印は Python のファイルだけです")
        if op == "replace":
            raise FenceError(f"{path}: import は「に追加」「の後に追加」「の前に追加」で指します")
        return
    if op == "imports":
        raise FenceError(f"{path}: 「に追加」は import だけに使います（{target}）")
    if target == WHOLE_FILE:
        if op != "replace":
            raise FenceError(f"{path}: ファイル全体は「を置き換え」だけです")
        return
    if style == "jinja" or style == "html":
        if not target.startswith("block "):
            raise FenceError(f"{path}: テンプレートの単位は「block 名前」か「ファイル全体」です（{target}）")
        return
    if not is_python(path):
        raise FenceError(f"{path}: Python 以外のファイルの単位は「ファイル全体」だけです（{target}）")
    if not re.fullmatch(r"[A-Za-z_]\w*(\.[A-Za-z_]\w*)?", target):
        raise FenceError(f"{path}: 単位の名前が読めません: {target!r}（関数・クラス・代入の名前か Class.名前）")


# ---------------------------------------------------------------- Markdown から読む


@dataclass
class Scanned:
    start: int  # Markdown の開始フェンスの行（1 始まり）
    end: int  # 閉じフェンスの行
    target: str
    fence: Fence | None
    error: str | None


def scan_fences(text: str, source: str = "<md>") -> list[Scanned]:
    """書き込み先を持つブロックを、読めたもの（fence）と fence-spec に合わないもの（error）に分けて返す。

    フックは書き込みで触れたブロックだけを判定するので、1つ読めないブロックがあっても残りを見られるようにする。
    """
    out: list[Scanned] = []
    buf: list[str] = []
    start = 0
    lang = ""
    for lineno, line, state, fence in fence_states(text):
        if state == "open":
            buf, start, lang = [], lineno, (fence.lang if fence else "")
        elif state == "inside":
            buf.append(line)
        elif state == "close":
            at = next((i for i, x in enumerate(buf) if FILEPATH.match(x)), None)
            if at is None:
                continue
            target, _note = _split_target(filepath_value(FILEPATH.match(buf[at])))  # type: ignore[arg-type]
            if not is_writing_target(target):
                continue
            try:
                out.append(Scanned(start, lineno, target, _to_fence(buf, lang, source, start), None))
            except FenceError as e:
                out.append(Scanned(start, lineno, target, None, str(e)))
    return out


def parse_fences(text: str, source: str = "<md>") -> list[Fence]:
    """Markdown から、書き込み先を持つフェンスを現れた順に返す（fence-spec §1〜§4）。合わないブロックは FenceError。"""
    out: list[Fence] = []
    for sc in scan_fences(text, source):
        if sc.error is not None:
            raise FenceError(sc.error)
        assert sc.fence is not None
        out.append(sc.fence)
    return out


def _to_fence(buf: list[str], lang: str, source: str, start: int) -> Fence | None:
    at = next((i for i, line in enumerate(buf) if FILEPATH.match(line)), None)
    if at is None:
        return None
    target, _note = _split_target(filepath_value(FILEPATH.match(buf[at])))  # type: ignore[arg-type]
    if not is_writing_target(target):
        return None
    where = f"{source}:{start}"
    if at != 0:
        raise FenceError(f"{where}: filepath 行はブロックの1行目に置きます（{target}）")
    if (lang or "").lower() not in FENCE_LANGS:
        raise FenceError(f"{where}: {target} のブロックの言語 {lang!r} は {sorted(FENCE_LANGS)} のどれかにします")
    fence = Fence(target, lang.lower(), source, start, list(buf[1:]))
    fence.sections = split_sections(fence.path, fence.body, start + 1)
    return fence


def split_sections(path: str, body: list[str], first_lineno: int = 1) -> list[Section]:
    style = style_of(path)
    marks = [(i, parse_marker(line, style)) for i, line in enumerate(body)]
    marks = [(i, m) for i, m in marks if m is not None]
    if not marks:
        if any(is_ellipsis(line, style) for line in body):
            raise FenceError(f"{path}: 印の無いブロック（ファイル全体）に省略記号は書けません（fence-spec §4）")
        return [Section("whole", None, list(body), first_lineno)]
    if marks[0][0] != 0:
        raise FenceError(f"{path}: 印はブロックの1行目（filepath 行の次）から置きます（fence-spec §1）")
    sections: list[Section] = []
    for k, (i, (op, target)) in enumerate(marks):
        _check_marker(path, op, target)
        end = marks[k + 1][0] if k + 1 < len(marks) else len(body)
        lines = list(body[i + 1 : end])
        if op in ("after", "before") and any(is_ellipsis(line, style) for line in lines):
            raise FenceError(f"{path}: 「{target} {'の後に追加' if op == 'after' else 'の前に追加'}」に省略記号は書けません")
        if not any(line.strip() for line in lines):
            raise FenceError(f"{path}: 印「{target}」の節が空です")
        sections.append(Section(op, target, lines, first_lineno + i))
    return sections


# ---------------------------------------------------------------- 単位の範囲


@dataclass
class Span:
    name: str | None
    start: int  # 0 始まり、両端を含む
    end: int
    container: str  # "module" / クラス名 / "file"


def split_text(text: str) -> list[str]:
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    return lines


def join_lines(lines: list[str]) -> str:
    return "\n".join(lines) + "\n" if lines else ""


def _stmt_name(node: ast.stmt) -> str | None:
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
        return node.name
    if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
        return node.targets[0].id
    if isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
        return node.target.id
    return None


def _container_spans(lines: list[str], body: list[ast.stmt], bound: int, container: str, prefix: str) -> list[Span]:
    spans: list[Span] = []
    prev_end = bound
    for node in body:
        start = min([d.lineno for d in getattr(node, "decorator_list", [])] + [node.lineno]) - 1
        while start - 1 > prev_end and lines[start - 1].strip().startswith("#"):
            start -= 1
        end = (node.end_lineno or node.lineno) - 1
        name = _stmt_name(node)
        spans.append(Span(f"{prefix}{name}" if name else None, start, end, container))
        prev_end = end
    return spans


def python_spans(lines: list[str]) -> tuple[list[Span], dict[str, list[Span]], Span | None]:
    """モジュール直下とクラス直下の単位、入れ物ごとの並び、import の並びを返す。"""
    try:
        tree = ast.parse(join_lines(lines))
    except SyntaxError as e:
        raise FenceError(f"Python として読めません（{e.lineno} 行目: {e.msg}）") from e
    module = _container_spans(lines, tree.body, -1, "module", "")
    containers: dict[str, list[Span]] = {"module": module}
    units = list(module)
    for node in tree.body:
        if isinstance(node, ast.ClassDef):
            members = _container_spans(lines, node.body, node.lineno - 1, node.name, f"{node.name}.")
            containers[node.name] = members
            units += members
    imports = _import_region(tree, module)
    return units, containers, imports


def _import_region(tree: ast.Module, module: list[Span]) -> Span | None:
    idx = [i for i, n in enumerate(tree.body) if isinstance(n, (ast.Import, ast.ImportFrom))]
    if not idx:
        return None
    first = idx[0]
    last = first
    while last + 1 < len(tree.body) and isinstance(tree.body[last + 1], (ast.Import, ast.ImportFrom)):
        last += 1
    return Span(IMPORT, tree.body[first].lineno - 1, module[last].end, "module")


def import_insertion_point(lines: list[str]) -> int:
    """import が1本も無いファイルで、import を置く行（docstring と from __future__ の後）。"""
    tree = ast.parse(join_lines(lines))
    at = 0
    for node in tree.body:
        is_doc = isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant) and isinstance(node.value.value, str)
        if is_doc and at == 0:
            at = node.end_lineno or node.lineno
            continue
        break
    return at


def template_spans(lines: list[str], name: str) -> list[Span]:
    opens = [i for i, line in enumerate(lines) if re.search(r"{%-?\s*block\s+" + re.escape(name) + r"\b", line)]
    if len(opens) > 1:
        raise FenceError(f"block {name} が {len(opens)} か所にあります（あいまい）")
    got = cdb.template_block(lines, name)
    if got is None:
        return []
    return [Span(f"block {name}", got[0] - 1, got[1] - 1, "file")]


def whole_span(lines: list[str]) -> Span:
    last = max((i for i, line in enumerate(lines) if line.strip()), default=-1)
    return Span(WHOLE_FILE, 0, last, "file")


def find_unit(path: str, lines: list[str], target: str) -> tuple[Span, list[Span] | None]:
    """単位の範囲と、同じ入れ物の単位の並び（空行の数を決めるため。Python 以外は None）。"""
    if target == WHOLE_FILE:
        return whole_span(lines), None
    if target.startswith("block "):
        found = template_spans(lines, target.split(None, 1)[1])
        if not found:
            raise FenceError(f"{path}: {target} が見つかりません")
        return found[0], None
    units, containers, imports = python_spans(lines)
    if target == IMPORT:
        if imports is None:
            raise FenceError(f"{path}: import の並びがありません")
        return imports, containers["module"]
    hits = [u for u in units if u.name == target]
    if not hits:
        raise FenceError(f"{path}: {target} が見つかりません（関数・クラス・代入の名前か Class.名前）")
    if len(hits) > 1:
        raise FenceError(f"{path}: {target} が {len(hits)} か所にあります（あいまい）")
    return hits[0], containers[hits[0].container]


# ---------------------------------------------------------------- 当てる


def _same(a: str, b: str) -> bool:
    return a.rstrip() == b.rstrip()


def _unique(o: list[str], line: str, lo: int, hi: int, what: str) -> int:
    hits = [i for i in range(lo, hi) if _same(o[i], line)]
    if not hits:
        raise FenceError(f"{what}の行が見つかりません: {line.strip()!r}")
    if len(hits) > 1:
        raise FenceError(f"{what}の行が {len(hits)} 回現れます（あいまい）: {line.strip()!r}")
    return hits[0]


def _tokens(lines: list[str], style: str) -> list[list[str] | None]:
    """断片と省略記号（None）の並び。省略記号が続けば FenceError。"""
    toks: list[list[str] | None] = []
    for line in lines:
        if is_ellipsis(line, style):
            if toks and toks[-1] is None:
                raise FenceError("省略記号が2行続いています")
            toks.append(None)
        else:
            if not toks or toks[-1] is None:
                toks.append([])
            toks[-1].append(line)  # type: ignore[union-attr]
    return toks


def replace_with_ellipsis(o: list[str], body: list[str], style: str) -> list[str]:
    """fence-spec §4 の当て方。o は置き換える前の単位の行。"""
    toks = _tokens(body, style)
    out: list[str] = []
    pos = 0
    for k, tok in enumerate(toks):
        if tok is not None:
            if k == len(toks) - 1:
                out += tok  # 最後の断片は単位の末尾まで
            continue
        prev = toks[k - 1] if k > 0 else None
        nxt = toks[k + 1] if k + 1 < len(toks) else None
        if nxt is None:
            if prev is None:
                return list(o)
            e = _unique(o, prev[-1], pos, len(o), "省略記号の直前（文脈）")
            out += prev + o[e + 1 :]
            return out
        q = _unique(o, nxt[0], pos + 1 if prev is not None else 0, len(o), "省略記号の直後（文脈）")
        if prev is None:
            out += o[:q]
        else:
            e = _unique(o, prev[-1], pos, q, "省略記号の直前（文脈）")
            out += prev + o[e + 1 : q]
        pos = q
    return out


def merge_imports(lines: list[str], body: list[str], path: str) -> list[str]:
    """fence-spec §5。"""
    lines = list(lines)
    for frag in _tokens(body, "hash"):
        if frag is None:
            continue
        _, _, region = python_spans(lines)
        if region is None:
            at = import_insertion_point(lines)
            lines[at:at] = ([""] if at > 0 else []) + frag + ([""] if at < len(lines) else [])
            continue
        lo, hi = region.start, region.end + 1
        anchor = None
        for j, line in enumerate(frag):
            if line.strip() and any(_same(x, line) for x in lines[lo:hi]):
                anchor = j
                break
        if anchor is None:
            raise FenceError(f"{path}: import に追加の断片に、既にある import 行が1行もありません（位置が決まらない）")
        at = _unique(lines, frag[anchor], lo, hi, "import の足場")
        for line in frag[:anchor]:
            if line.strip() and any(_same(x, line) for x in lines[lo:hi]):
                raise FenceError(f"{path}: 二重の import: {line.strip()!r}")
        lines[at:at] = frag[:anchor]
        cur = at + anchor + 1
        hi += anchor
        for line in frag[anchor + 1 :]:
            if cur < len(lines) and _same(lines[cur], line):
                cur += 1
                continue
            if line.strip() and any(_same(x, line) for x in lines[lo:hi]):
                raise FenceError(f"{path}: 二重の import: {line.strip()!r}")
            lines.insert(cur, line)
            cur += 1
            hi += 1
    return lines


def _blank_run_after(lines: list[str], end: int) -> int:
    n = 0
    while end + 1 + n < len(lines) and not lines[end + 1 + n].strip():
        n += 1
    return n if end + 1 + n < len(lines) else 0


def _blank_run_before(lines: list[str], start: int) -> int:
    n = 0
    while start - 1 - n >= 0 and not lines[start - 1 - n].strip():
        n += 1
    return n if start - 1 - n >= 0 else 0


def _gap(lines: list[str], unit: Span, siblings: list[Span] | None, op: str) -> int:
    """fence-spec §3 の空行の数。"""
    if siblings is not None:
        # import の並びは最後の import 文の単位で探す（並びの先頭は単位の先頭のコメントを含まないため）
        i = next(k for k, s in enumerate(siblings) if s.end == unit.end)
        after = siblings[i + 1] if i + 1 < len(siblings) else None
        before = siblings[i - 1] if i > 0 else None
        first, second = (after, before) if op == "after" else (before, after)
        if first is not None:
            return _blank_run_after(lines, unit.end) if op == "after" else _blank_run_before(lines, unit.start)
        if second is not None:
            return _blank_run_before(lines, unit.start) if op == "after" else _blank_run_after(lines, unit.end)
        return 2 if unit.container == "module" else 1
    has_after = any(line.strip() for line in lines[unit.end + 1 :])
    has_before = any(line.strip() for line in lines[: unit.start])
    if op == "after":
        if has_after:
            return _blank_run_after(lines, unit.end)
        return _blank_run_before(lines, unit.start) if has_before else 1
    if has_before:
        return _blank_run_before(lines, unit.start)
    return _blank_run_after(lines, unit.end) if has_after else 1


def apply_section(path: str, lines: list[str], sec: Section) -> list[str]:
    style = style_of(path)
    if sec.op == "imports":
        return merge_imports(lines, sec.lines, path)
    assert sec.target is not None
    unit, siblings = find_unit(path, lines, sec.target)
    if sec.op == "replace":
        new = replace_with_ellipsis(lines[unit.start : unit.end + 1], sec.lines, style)
        return lines[: unit.start] + new + lines[unit.end + 1 :]
    k = _gap(lines, unit, siblings, sec.op)
    body = list(sec.lines)
    if sec.op == "after":
        return lines[: unit.end + 1] + [""] * k + body + lines[unit.end + 1 :]
    return lines[: unit.start] + body + [""] * k + lines[unit.start :]


def apply_text(path: str, before: str | None, sections: list[Section]) -> str:
    if sections and sections[0].op == "whole":
        return join_lines(list(sections[0].lines))
    if before is None:
        raise FenceError(f"{path}: アンカーのブロックですが、ファイルがまだありません（新しいファイルは印なしで全体を書きます）")
    lines = split_text(before)
    for sec in sections:
        try:
            lines = apply_section(path, lines, sec)
        except FenceError as e:
            raise FenceError(f"{path}（印 {sec.target} {sec.op}）: {e}") from e
    return join_lines(lines)


def apply_fences(tree: Path, fences: list[Fence]) -> list[str]:
    """フェンスを順に当て、変えたファイルのパスを返す。"""
    changed: list[str] = []
    for f in fences:
        target = tree / f.path
        before = target.read_text(encoding="utf-8") if target.is_file() else None
        try:
            after = apply_text(f.path, before, f.sections)
        except FenceError as e:
            raise FenceError(f"{f.source}:{f.lineno}: {e}") from e
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(after, encoding="utf-8")
        if f.path not in changed:
            changed.append(f.path)
    return changed


def apply_markdown(md: Path, tree: Path) -> list[str]:
    return apply_fences(tree, parse_fences(md.read_text(encoding="utf-8"), md.name))


# ---------------------------------------------------------------- 前処理と包含判定（fence-spec §6）


def _norm(lines: list[str]) -> list[str]:
    out = [line.replace("\r", "").rstrip() for line in lines]
    while out and not out[-1]:
        out.pop()
    return out


def fragments(fence: Fence) -> list[list[str]]:
    """印・省略記号の行を外し、それで区切った空でない断片を返す（filepath 行は parse の時点で外れている）。"""
    style = style_of(fence.path)
    out: list[list[str]] = []
    cur: list[str] = []
    for line in fence.body:
        if parse_marker(line, style) is not None or is_ellipsis(line, style):
            out.append(cur)
            cur = []
        else:
            cur.append(line)
    out.append(cur)
    return [f for f in (_norm(x) for x in out) if any(line for line in f)]


def contained(fence: Fence, file_text: str) -> tuple[bool, str]:
    """ブロックが照合先のファイルに合うか。(a) は全体一致、(b) は断片ごとの連続部分列。"""
    target = _norm(split_text(file_text.replace("\r\n", "\n")))
    if fence.mode == "whole":
        ok = _norm(fence.body) == target
        return ok, "ファイル全体が一致" if ok else "ファイル全体と一致しない（印の無いブロックは全体を写します）"
    for frag in fragments(fence):
        while frag and not frag[0]:
            frag = frag[1:]
        n = len(frag)
        if not any(target[i : i + n] == frag for i in range(len(target) - n + 1)):
            head = next(line for line in frag if line).strip()
            return False, f"断片（{head[:50]!r} から {n} 行）が照合先の連続した行に無い"
    return True, "断片がすべて照合先の連続した行に在る"


# ---------------------------------------------------------------- 日割りから Day のツリーとフェンスを作る（fence-spec §7）


@dataclass
class Plan:
    budget: dict[str, Any]
    repo: Path
    owner: dict[str, dict[int, int]]
    first: dict[str, int]
    final: dict[str, list[str]]

    @classmethod
    def load(cls, repo: Path = REPO, budget_path: Path | None = None) -> "Plan":
        budget = json.loads((budget_path or repo / "material/_meta/day-budget.json").read_text(encoding="utf-8"))
        owner, first = cdb.line_owner(budget, repo)
        final = {p: split_text((repo / p).read_text(encoding="utf-8")) for p in owner}
        return cls(budget, repo, owner, first, final)

    def coding_days(self) -> list[int]:
        return [int(d["day"]) for d in self.budget["days"] if d["files"]]

    def day_paths(self, n: int) -> list[str]:
        for d in self.budget["days"]:
            if int(d["day"]) == n:
                return list(dict.fromkeys(f["path"] for f in d["files"]))
        return []

    def rows(self, path: str, n: int) -> list[tuple[str, int | None, bool]] | None:
        """Day N の行: (中身, 最終形の行番号（空行は None）, Day N に増えた行か)。"""
        if self.first[path] > n:
            return None
        lines = self.final[path]
        own = self.owner[path]
        out: list[tuple[str, int | None, bool]] = []
        for i, line in enumerate(lines, 1):
            if not line.strip() or own.get(i, 0) > n:
                continue
            new = own.get(i, 0) == n
            if out:
                j = i - 1
                run: list[str] = []
                while j >= 1 and not lines[j - 1].strip():
                    run.insert(0, lines[j - 1])
                    j -= 1
                out += [(b, None, new) for b in run]
            out.append((line, i, new))
        return out

    def text(self, path: str, n: int) -> str | None:
        rows = self.rows(path, n)
        return None if rows is None else join_lines([r[0] for r in rows])


def write_tree(plan: Plan, n: int, out: Path) -> list[str]:
    """Day N のツリーの写経のファイルを out に書く（無いファイルは消す）。"""
    written = []
    for p in sorted(plan.owner):
        text = plan.text(p, n)
        target = out / p
        if text is None:
            target.unlink(missing_ok=True)
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
        written.append(p)
    return written


def _lang(path: str) -> str:
    if path.endswith(".py"):
        return "python"
    if path.endswith(".html"):
        return "jinja" if path.startswith("app/templates/") else "html"
    if path.endswith((".yaml", ".yml")):
        return "yaml"
    return path.rsplit(".", 1)[-1]


def _wrap(path: str, inner: str) -> str:
    style = style_of(path)
    return {"hash": f"# {inner}", "jinja": f"{{# {inner} #}}", "html": f"<!-- {inner} -->"}[style]


def _filepath_line(path: str) -> str:
    return _wrap(path, f"filepath: {path}")


def _marker(path: str, target: str, op: str) -> str:
    word = {v: k for k, v in OPS.items()}[op]
    # 名前（ASCII）と操作の語の間だけ空ける。「ファイル全体を置き換え」は日本語の続きなので空けない
    sep = "" if target == WHOLE_FILE else " "
    return _wrap(path, f"◆ {target}{sep}{word}")


def _show_with_context(new_unit: list[str], is_new: list[bool], ctx: int) -> list[int]:
    """表示する new_unit の行番号。増えた行と、その前後の空でない既存の行を ctx 行ずつ。"""
    show: set[int] = set()
    n = len(new_unit)
    for i in range(n):
        if not is_new[i]:
            continue
        show.add(i)
        for step in (-1, 1):
            j, got = i + step, 0
            while 0 <= j < n and got < ctx:
                show.add(j)
                if new_unit[j].strip() and not is_new[j]:
                    got += 1
                j += step
    return sorted(show)


def _replace_body(path: str, new_unit: list[str], is_new: list[bool], show: list[int]) -> list[str]:
    style = style_of(path)
    ell = {"hash": "# ...", "jinja": "{# ... #}", "html": "<!-- ... -->"}[style]
    body: list[str] = []
    prev = -1
    for i in show:
        if i != prev + 1:
            indent = re.match(r"\s*", new_unit[i]).group(0)  # type: ignore[union-attr]
            body.append(indent + ell)
        body.append(new_unit[i])
        prev = i
    if prev != len(new_unit) - 1:
        indent = re.match(r"\s*", new_unit[prev]).group(0) if prev >= 0 else ""  # type: ignore[union-attr]
        body.append(indent + ell)
    return body


def _try(path: str, old: str, sections: list[Section]) -> str | None:
    try:
        return apply_text(path, old, sections)
    except FenceError:
        return None


def _replace_section(path: str, old_lines: list[str], new_lines: list[str], is_new_all: list[bool], target: str, span: Span) -> Section | None:
    """単位の置き換えの節。文脈を1行から広げ、当てた結果が新しい単位と一致する最小のものを返す。"""
    new_unit = new_lines[span.start : span.end + 1]
    is_new = is_new_all[span.start : span.end + 1]
    for ctx in (1, 2, 3, 5, 8, 10**6):
        body = _replace_body(path, new_unit, is_new, _show_with_context(new_unit, is_new, ctx))
        sec = Section("replace", target, body, 0)
        try:
            unit, _ = find_unit(path, old_lines, target)
            got = replace_with_ellipsis(old_lines[unit.start : unit.end + 1], body, style_of(path))
        except FenceError:
            continue
        if got == new_unit:
            return sec
    return None


def generate_file(plan: Plan, path: str, n: int) -> list[Section]:
    """Day N-1 → Day N の、このファイルのフェンスの節（fence-spec §7）。"""
    new_rows = plan.rows(path, n)
    assert new_rows is not None
    new_lines = [r[0] for r in new_rows]
    old_text = plan.text(path, n - 1) if n > 0 else None
    if old_text is None or not old_text.strip():
        return [Section("whole", None, new_lines, 0)]
    want = join_lines(new_lines)
    is_new = [r[2] for r in new_rows]
    old_lines = split_text(old_text)
    secs: list[Section] | None = None
    try:
        if is_python(path):
            secs = _python_sections(path, old_lines, new_lines, is_new)
        elif style_of(path) == "jinja":
            secs = _template_sections(path, old_lines, new_lines, is_new)
    except FenceError:
        secs = None
    if secs is not None and _try(path, old_text, secs) == want:
        return secs
    span = whole_span(new_lines)
    sec = _replace_section(path, old_lines, new_lines, is_new, WHOLE_FILE, span)
    if sec is not None and _try(path, old_text, [sec]) == want:
        return [sec]
    return [Section("whole", None, new_lines, 0)]


def _hunks(is_new: list[bool], lines: list[str]) -> list[tuple[int, int]]:
    """増えた空でない行のまとまり（両端は空でない行）。"""
    out: list[tuple[int, int]] = []
    i = 0
    while i < len(lines):
        if is_new[i] and lines[i].strip():
            j = i
            while j + 1 < len(lines) and (is_new[j + 1] or not lines[j + 1].strip()):
                j += 1
            while not lines[j].strip() or not is_new[j]:
                j -= 1
            out.append((i, j))
            i = j + 1
        else:
            i += 1
    return out


def _python_sections(path: str, old_lines: list[str], new_lines: list[str], is_new: list[bool]) -> list[Section] | None:
    try:
        old_units, _, old_imports = python_spans(old_lines)
        units, containers, imports = python_spans(new_lines)
    except FenceError:
        return None
    old_names = {u.name for u in old_units if u.name}
    secs: list[Section] = []
    replaced: dict[str, list[tuple[int, int]]] = {}
    import_hunks: list[tuple[int, int]] = []
    for a, b in _hunks(is_new, new_lines):
        if imports is not None and imports.start <= a and b <= imports.end and old_imports is not None:
            import_hunks.append((a, b))
            continue
        ins = _insertion(path, new_lines, is_new, a, b, containers, old_names, imports, old_imports)
        if ins is not None:
            secs.append(ins)
            continue
        inside = [u for u in units if u.name in old_names and u.start <= a and b <= u.end]
        if not inside:
            return None
        deepest = min(inside, key=lambda u: u.end - u.start)
        replaced.setdefault(deepest.name or "", []).append((a, b))
    if import_hunks:
        secs.insert(0, _import_section(path, new_lines, is_new, import_hunks, imports))  # type: ignore[arg-type]
    for name in replaced:
        span = next(u for u in units if u.name == name)
        sec = _replace_section(path, old_lines, new_lines, is_new, name, span)
        if sec is None:
            return None
        secs.append(sec)
    return secs


def _insertion(path: str, lines: list[str], is_new: list[bool], a: int, b: int, containers: dict[str, list[Span]], old_names: set[str], imports: Span | None, old_imports: Span | None) -> Section | None:
    """まとまり [a, b] が、同じ入れ物の新しい単位を丸ごと並べたものなら、隣の既存の単位への追加にする。"""
    for sibs in containers.values():
        inside = [k for k, s in enumerate(sibs) if s.start <= b and s.end >= a]
        if not inside:
            continue
        k0, k1 = inside[0], inside[-1]
        if sibs[k0].start != a or sibs[k1].end != b:
            continue
        if any(s.name is None or s.name in old_names for s in sibs[k0 : k1 + 1]):
            continue
        if any(not is_new[i] and lines[i].strip() for i in range(a, b + 1)):
            continue
        body = lines[a : b + 1]
        prev = next((s for s in reversed(sibs[:k0]) if s.name in old_names), None)
        nxt = next((s for s in sibs[k1 + 1 :] if s.name in old_names), None)
        if prev is not None and prev is sibs[k0 - 1]:
            return Section("after", prev.name, body, 0)
        if nxt is not None and k1 + 1 < len(sibs) and nxt is sibs[k1 + 1]:
            return Section("before", nxt.name, body, 0)
        if k0 > 0 and imports is not None and old_imports is not None and sibs[k0 - 1].end == imports.end:
            return Section("after", IMPORT, body, 0)
        return None
    return None


def _import_section(path: str, lines: list[str], is_new: list[bool], hunks: list[tuple[int, int]], region: Span) -> Section:
    body: list[str] = []
    for a, b in hunks:
        lo = a
        while lo - 1 >= region.start and (is_new[lo - 1] or not lines[lo - 1].strip()):
            lo -= 1
        if lo - 1 >= region.start:
            lo -= 1
        hi = b
        while hi + 1 <= region.end and (is_new[hi + 1] or not lines[hi + 1].strip()):
            hi += 1
        if hi + 1 <= region.end:
            hi += 1
        if body:
            body.append("# ...")
        body += lines[lo : hi + 1]
    return Section("imports", IMPORT, body, 0)


def _template_sections(path: str, old_lines: list[str], new_lines: list[str], is_new: list[bool]) -> list[Section] | None:
    names = re.findall(r"{%-?\s*block\s+(\w+)", "\n".join(new_lines))
    spans = [s for nm in dict.fromkeys(names) for s in template_spans(new_lines, nm)]
    old_names = set(re.findall(r"{%-?\s*block\s+(\w+)", "\n".join(old_lines)))
    secs: list[Section] = []
    seen: list[str] = []
    for a, b in _hunks(is_new, new_lines):
        inside = [s for s in spans if s.start <= a and b <= s.end and (s.name or "").split()[-1] in old_names]
        if not inside:
            return None
        deepest = min(inside, key=lambda s: s.end - s.start)
        if deepest.name not in seen:
            seen.append(deepest.name or "")
    for name in seen:
        span = next(s for s in spans if s.name == name)
        sec = _replace_section(path, old_lines, new_lines, is_new, name, span)
        if sec is None:
            return None
        secs.append(sec)
    return secs


def render_fence(path: str, sections: list[Section]) -> str:
    body: list[str] = [_filepath_line(path)]
    for sec in sections:
        if sec.op != "whole":
            body.append(_marker(path, sec.target or "", sec.op))
        body += sec.lines
    ticks = "````" if any(line.lstrip().startswith("```") for line in body) else "```"
    return f"{ticks}{_lang(path)}\n" + "\n".join(body) + f"\n{ticks}\n"


def generate_day(plan: Plan, n: int) -> tuple[str, dict[str, int]]:
    """Day N の生成フェンスを Markdown にし、節の種類ごとの数を返す。"""
    parts = [f"# Day {n:02d}（日割りから生成したフェンス。教材の本文ではない）\n"]
    stats: dict[str, int] = {}
    for p in plan.day_paths(n):
        secs = generate_file(plan, p, n)
        for s in secs:
            key = s.op if s.target != WHOLE_FILE else "replace-file"
            stats[key] = stats.get(key, 0) + 1
        parts.append(f"## {p}\n\n" + render_fence(p, secs))
    return "\n".join(parts), stats


# ---------------------------------------------------------------- コマンド


def _day_range(spec: str | None, plan: Plan) -> list[int]:
    if not spec:
        return plan.coding_days()
    if "-" in spec:
        a, b = spec.split("-", 1)
        return [d for d in plan.coding_days() if int(a) <= d <= int(b)]
    return [int(x) for x in spec.split(",")]


def cmd_generate(args: argparse.Namespace) -> int:
    plan = Plan.load(Path(args.repo))
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    total: dict[str, int] = {}
    for n in _day_range(args.days, plan):
        md, stats = generate_day(plan, n)
        (out / f"day{n:02d}.md").write_text(md, encoding="utf-8")
        for k, v in stats.items():
            total[k] = total.get(k, 0) + v
        print(f"Day {n:02d}: {stats}")
    print(f"✅ 生成: {out}（節の数 {total}）")
    return 0


def roundtrip(plan: Plan, scaffold: Path, out: Path, days: list[int] | None = None) -> list[str]:
    """scaffold の写しに生成フェンスを Day 順に当て、ずれを返す（空なら一致）。"""
    problems: list[str] = []
    if out.exists():
        shutil.rmtree(out)
    shutil.copytree(scaffold, out)
    for p in plan.owner:
        want0 = plan.text(p, 0)
        have = (out / p).read_text(encoding="utf-8") if (out / p).is_file() else None
        if want0 != have:
            problems.append(f"Day 0: {p} が scaffold と Day0 のツリーで違います")
    last = plan.coding_days()[-1]
    for n in days or list(range(1, last + 1)):
        md, _ = generate_day(plan, n) if plan.day_paths(n) else ("", {})
        try:
            apply_fences(out, parse_fences(md, f"day{n:02d}.md"))
        except FenceError as e:
            problems.append(f"Day {n}: 当てられません: {e}")
            break
        for p in sorted(plan.owner):
            want = plan.text(p, n)
            have = (out / p).read_text(encoding="utf-8") if (out / p).is_file() else None
            if want != have:
                problems.append(f"Day {n}: {p} が Day {n} のツリーと違います")
    for p in sorted(plan.owner):
        if (out / p).read_bytes() != (plan.repo / p).read_bytes():
            problems.append(f"最後: {p} が作業ツリーと1バイト以上違います")
    return problems


def build_day0(repo: Path, out: Path) -> list[str]:
    """Day0 の scaffold を out に書く。中身は scaffold_manifest.build と同じ関数で作る。

    build は commit していない変更があると止まる（販売物を作るため）。ここは検証用の写しなので、
    作業ツリーの今の中身で作る。区分の検査に落ちれば FenceError。
    """
    import scaffold_manifest as sm  # noqa: PLC0415 — scaffold を作るときだけ要る

    _manifest, budget, classes, errors = sm.load_all(repo)
    if errors:
        raise FenceError(f"scaffold-manifest の検査に落ちました: {errors[:3]}")
    owner, _ = cdb.line_owner(budget, repo)
    if out.exists():
        shutil.rmtree(out)
    names = sm.day0_files(classes)
    for p in names:
        target = out / p
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(sm.day0_content(repo, p, classes[p], owner))
    return names


def cmd_roundtrip(args: argparse.Namespace) -> int:
    repo = Path(args.repo).resolve()
    plan = Plan.load(repo)
    out = Path(args.out).resolve()
    scaffold = out.parent / (out.name + "-scaffold")
    build_day0(repo, scaffold)
    problems = roundtrip(plan, scaffold, out)
    for p in problems:
        print(f"❌ {p}")
    if problems:
        print(f"❌ roundtrip: {len(problems)} 件")
        return 1
    print(f"✅ roundtrip: Day0 の scaffold に Day1〜{plan.coding_days()[-1]} の生成フェンスを当て、各 Day のツリーと最後の app/ に一致しました（写経のファイル {len(plan.owner)} 本）")
    return 0


def cmd_apply(args: argparse.Namespace) -> int:
    try:
        changed = apply_markdown(Path(args.md), Path(args.tree))
    except FenceError as e:
        print(f"❌ {e}")
        return 1
    print(f"✅ {len(changed)} ファイルに当てました: {changed}")
    return 0


def cmd_tree(args: argparse.Namespace) -> int:
    plan = Plan.load(Path(args.repo))
    written = write_tree(plan, int(args.day), Path(args.out))
    print(f"✅ Day {int(args.day)} のツリーの写経のファイル {len(written)} 本を {args.out} に書きました")
    return 0


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--repo", default=str(REPO))
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("apply")
    a.add_argument("md")
    a.add_argument("tree")
    t = sub.add_parser("tree")
    t.add_argument("day")
    t.add_argument("out")
    g = sub.add_parser("generate")
    g.add_argument("--days")
    g.add_argument("--out", default=str(REPO / "build/fence-drafts"))
    r = sub.add_parser("roundtrip")
    r.add_argument("--out", default=str(REPO / "build/fence-roundtrip"))
    args = ap.parse_args(argv[1:])
    return {"apply": cmd_apply, "tree": cmd_tree, "generate": cmd_generate, "roundtrip": cmd_roundtrip}[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
