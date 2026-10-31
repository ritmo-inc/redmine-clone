#!/usr/bin/env python3
"""filepath 一致検査の枠（Phase 3）。material-writing-gate.sh から、スキルを読んだセッションの
Day ファイルへの Write / Edit / MultiEdit のときだけ呼ばれる。

教材に載せるコードは作業ツリーの実ファイルから写す（AGENTS.md の恒久ルール）。それを機械で
確かめるのがこの検査で、照合先は reader-tree（`build/reader-tree`）の `day-NN-end` tag の
ツリー、tag が無ければ reader-tree の HEAD である。本体の `app/` は完成形なので、途中の Day の
コードとは一致しない。

## 今の段階でやること（枠）

1. 入力の解析。Write は `content` 全体、Edit / MultiEdit は現ファイルに置換を当てて適用後の
   内容を組み立て直す。
2. filepath 付きブロックの抽出。Write は全ブロック、Edit / MultiEdit は変わった行に触れる
   ブロックだけ。
3. 対象 Day の特定（ファイル名の `dayNN_`）。
4. 照合先の解決（reader-tree の tag か HEAD。各ブロックのパスが照合先に在るか）。

包含判定（ブロックが照合先の連続部分列か）はまだしない。アンカー印と省略記号の書式を決める
fence-spec が Phase 3.8 で確定するまで、判定は「fence-spec 未確定のため warn」とし、
書き込みは止めない。判定の本体は fence-spec の確定後、Day01〜03 の試作より前に入れる。

## 出力

- stdout: PreToolUse の JSON（`additionalContext` に warn の要約）。permissionDecision は付けない。
- ログ: `${TMPDIR:-/tmp}/redmine-clone-filepath-frame-<uid>.log` に1件1行の JSON。
  実セッションで枠が起動したことの証跡にする。

## 契約

例外で落ちても書き込みは止めない（呼び出し側が `|| true`）。判定できない入力は何も出さずに終わる。
"""

from __future__ import annotations

import datetime
import difflib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(os.environ.get("ROOT") or os.environ.get("CLAUDE_PROJECT_DIR") or ".").resolve()
CURRICULUM = ROOT / "material" / "30days-curriculum"
READER_TREE = ROOT / "build" / "reader-tree"
DAY_FILE = re.compile(r"^day(\d{2})_.*\.md$")

# 目印の書式は curriculum_blocks の1か所に置く（検査と枠で判定を割らないため）。
sys.path.insert(0, str(ROOT / "scripts" / "curriculum-qa"))
from curriculum_blocks import FILEPATH, filepath_value  # noqa: E402
from markdown_scan import fence_states  # noqa: E402


def apply_edits(before: str, edits: list[dict]) -> str | None:
    """Edit / MultiEdit の置換を順に当てる。当たらない置換があれば None（ツール側も失敗する）。"""
    text = before
    for e in edits:
        old = e.get("old_string", "")
        new = e.get("new_string", "")
        if old == "":
            # 新規ファイルへの Edit（old_string 空）は内容をそのまま置く。
            text = new if text == "" else text
            continue
        if old not in text:
            return None
        text = text.replace(old, new) if e.get("replace_all") else text.replace(old, new, 1)
    return text


def changed_lines(before: str, after: str) -> set[int]:
    """after 側で変わった行の番号（1始まり）。"""
    out: set[int] = set()
    sm = difflib.SequenceMatcher(a=before.splitlines(), b=after.splitlines(), autojunk=False)
    for tag, _i1, _i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            continue
        if j1 == j2:
            out.add(max(j1, 1))  # 削除だけのときは、削除位置の行を変わった行とみなす
        out.update(range(j1 + 1, j2 + 1))
    return out


def blocks(text: str) -> list[dict]:
    """filepath 付きのフェンスを (開始行, 終了行, 言語, パス) で返す。"""
    out: list[dict] = []
    cur: dict | None = None
    for lineno, line, state, fence in fence_states(text):
        if state == "open":
            cur = {"start": lineno, "lang": fence.lang if fence else "", "path": None}
            continue
        if state == "inside" and cur is not None and cur["path"] is None:
            m = FILEPATH.match(line)
            if m:
                cur["path"] = re.split(r"[（(]", filepath_value(m).strip())[0].strip()
            continue
        if state == "close" and cur is not None:
            cur["end"] = lineno
            if cur["path"]:
                out.append(cur)
            cur = None
    return out


def git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git", "-C", str(READER_TREE), *args], capture_output=True, text=True, timeout=10
    )


def resolve_target(day: int) -> dict:
    """照合先を決める。reader-tree の day-NN-end tag、無ければ HEAD。"""
    if not (READER_TREE / ".git").exists():
        return {"ref": None, "status": "reader-tree 未作成（build/reader-tree。Phase 3.8 で作る）"}
    tag = f"day-{day:02d}-end"
    if git("rev-parse", "-q", "--verify", f"refs/tags/{tag}").returncode == 0:
        return {"ref": tag, "status": "tag"}
    if git("rev-parse", "-q", "--verify", "HEAD").returncode == 0:
        return {"ref": "HEAD", "status": f"tag {tag} が無いので HEAD"}
    return {"ref": None, "status": "reader-tree に commit が無い"}


def main() -> int:
    payload = json.loads(sys.stdin.read() or "{}")
    tool = payload.get("tool_name", "")
    ti = payload.get("tool_input") or {}
    file_path = ti.get("file_path") or ""
    if tool not in ("Write", "Edit", "MultiEdit") or not file_path:
        return 0
    path = Path(file_path)
    if not path.is_absolute():
        path = ROOT / path
    path = path.resolve()
    if path.parent != CURRICULUM.resolve():
        return 0
    m = DAY_FILE.match(path.name)
    if not m:
        return 0
    day = int(m.group(1))

    before = path.read_text(encoding="utf-8") if path.is_file() else ""
    if tool == "Write":
        after = ti.get("content", "")
        touched = None  # Write は全ブロックを見る
    else:
        edits = ti.get("edits") if tool == "MultiEdit" else [ti]
        after = apply_edits(before, edits or [])
        if after is None:
            return 0
        touched = changed_lines(before, after)

    found = blocks(after)
    if touched is not None:
        found = [b for b in found if any(b["start"] <= n <= b["end"] for n in touched)]

    target = resolve_target(day)
    for b in found:
        if target["ref"] is None:
            b["resolved"] = "照合先なし"
        else:
            ok = git("cat-file", "-e", f"{target['ref']}:{b['path']}").returncode == 0
            b["resolved"] = "照合先に在る" if ok else "照合先に無い"

    record = {
        "time": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "session_id": payload.get("session_id"),
        "tool": tool,
        "file": str(path.relative_to(ROOT)),
        "day": day,
        "target": target,
        "blocks": [
            {k: b[k] for k in ("start", "end", "lang", "path", "resolved")} for b in found
        ],
        "judgement": "warn: fence-spec 未確定のため包含判定は保留（Phase 3.8 で本体を入れる）",
    }
    log = Path(os.environ.get("TMPDIR", "/tmp")) / f"redmine-clone-filepath-frame-{os.getuid()}.log"
    with log.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")

    lines = [
        f"[filepath-frame] {tool} {record['file']}（Day {day:02d}）",
        f"照合先: {target['ref'] or 'なし'}（{target['status']}）",
        f"対象ブロック {len(found)} 件"
        + ("" if found else "（filepath 付きブロックに触れていない）"),
    ]
    for b in found:
        lines.append(f"- L{b['start']}-{b['end']} {b['lang'] or '-'} {b['path']}: {b['resolved']}")
    lines.append(record["judgement"])
    print(json.dumps({
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "additionalContext": "\n".join(lines),
        }
    }, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:  # noqa: BLE001 — 枠の失敗で書き込みを止めない（呼び出し側の契約）
        # 握りつぶさない。stderr とログの両方に残し、書き込みだけは通す。
        msg = f"[filepath-frame] 枠が例外で終了: {exc!r}"
        print(msg, file=sys.stderr)
        log = Path(os.environ.get("TMPDIR", "/tmp")) / f"redmine-clone-filepath-frame-{os.getuid()}.log"
        with log.open("a", encoding="utf-8") as f:
            f.write(json.dumps({"error": msg}, ensure_ascii=False) + "\n")
        sys.exit(0)
