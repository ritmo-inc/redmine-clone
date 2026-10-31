#!/usr/bin/env python3
"""filepath 一致検査（プラン §3-2）。material-writing-gate.sh から、スキルを読んだセッションの
Day ファイルへの Write / Edit / MultiEdit のときだけ呼ばれる。

教材に載せるコードは作業ツリーの実ファイルから写す（AGENTS.md の恒久ルール）。それを機械で
確かめるのがこの検査で、照合先は reader-tree（`build/reader-tree`）の Step の commit である。本体の `app/` は
完成形なので、途中の Day のコードとは一致しない。

規則は material/_meta/fence-spec.md の §6 だけが定義で、実装は差し込みエンジン
（scripts/curriculum-qa/flask_snapshots.py の judge_material）を呼ぶ。ループ（loop_runner.py replay）とフックで
規則が割れないようにするため。

## やること

1. 入力の解析。Write は `content` 全体、Edit / MultiEdit は現ファイルに置換を当てて適用後の
   内容を組み立て直す。
2. 対象 Day の特定（ファイル名の `dayNN_`）。
3. 判定する Step の決定。Write は全 Step、Edit / MultiEdit は変わった行に触れるブロックの Step。
4. Step ごとに、教材のブロックを reader-tree の `day NN step K:` の commit の親に当て、commit の中身と比べる。
   断片が含まれるかではなく当てた結果を比べるので、印の単位の取り違え・行の欠け・二重の追加も落ちる。

一致しないブロックが1つでもあれば deny する（permissionDecision）。

付録（`appendix_*.md`）は Step を持たないので、ブロックごとに filepath 行の注記「（Day NN の終わり）」の tag
`day-NN-end` のファイルと比べる（`judge_appendix`。fence-spec §6 の付録）。

## 出力

- stdout: PreToolUse の JSON。deny のときは permissionDecision と理由、通るときは additionalContext に要約。
- ログ: `${TMPDIR:-/tmp}/redmine-clone-filepath-frame-<uid>.log` に1件1行の JSON。

## 契約

例外で落ちたときも deny する（判定できないまま通すと、手で打ったコードが黙って教材に入る）。
理由に例外の中身と、緊急停止（.claude/disable-material-writing-gate）を書く。
"""

from __future__ import annotations

import datetime
import difflib
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(os.environ.get("ROOT") or os.environ.get("CLAUDE_PROJECT_DIR") or ".").resolve()
CURRICULUM = ROOT / "material" / "30days-curriculum"
READER_TREE = ROOT / "build" / "reader-tree"
DAY_FILE = re.compile(r"^day(\d{2})_.*\.md$")
LOG = Path(os.environ.get("TMPDIR", "/tmp")) / f"redmine-clone-filepath-frame-{os.getuid()}.log"

sys.path.insert(0, str(ROOT / "scripts" / "curriculum-qa"))
fs = None  # main() の中で読む。読めないときも下の例外処理で deny にするため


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


def emit(record: dict, deny: bool, lines: list[str]) -> None:
    with LOG.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")
    out: dict = {"hookEventName": "PreToolUse"}
    if deny:
        out["permissionDecision"] = "deny"
        out["permissionDecisionReason"] = "\n".join(lines)
    else:
        out["additionalContext"] = "\n".join(lines)
    print(json.dumps({"hookSpecificOutput": out}, ensure_ascii=False))


def appendix(payload: dict, tool: str, ti: dict, path: Path, rel: Path) -> int:
    """付録（appendix_*.md）は Step を持たないので、ブロックごとに注記の Day の終わり（day-NN-end）と比べる。
    Edit でも全ブロックを見る（付録のブロックはどれも1ファイル全体で、互いに依存しないため、まとめて見ても誤って止めない）。"""
    if len(rel.parts) > 1:
        emit({"file": str(rel), "judgement": "deny"}, True, [f"[filepath 一致検査] 付録は material/30days-curriculum の直下に置きます（{rel}）"])
        return 0
    before = path.read_text(encoding="utf-8") if path.is_file() else ""
    if tool == "Write":
        after = ti.get("content", "")
    else:
        after = apply_edits(before, (ti.get("edits") if tool == "MultiEdit" else [ti]) or [])
        if after is None:
            return 0
    judged = fs.judge_appendix(after, fs.ReaderTree(READER_TREE), path.name)
    if not judged:
        return 0
    bad = [v for v in judged if not v.ok]
    record = {
        "time": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "session_id": payload.get("session_id"),
        "tool": tool,
        "file": str(path.relative_to(ROOT)),
        "appendix": True,
        "blocks": [{"start": v.start, "end": v.end, "path": v.target, "ok": v.ok, "why": v.why} for v in judged],
        "judgement": "deny" if bad else "allow",
    }
    head = [f"[filepath 一致検査] {tool} {record['file']}（付録）", f"照合先: reader-tree の day-NN-end（filepath 行の注記の Day）、対象ブロック {len(judged)} 件"]
    if bad:
        emit(record, True, head + [f"- L{v.start}-{v.end} {v.target}: {v.why}" for v in bad] + ["", "付録のコードは reader-tree の day-NN-end のファイルから写します（fence-spec §6 の付録）。"])
        return 0
    emit(record, False, head + [f"- L{v.start}-{v.end} {v.target}: {v.why}" for v in judged])
    return 0


def main() -> int:
    global fs
    import flask_snapshots as fs  # noqa: PLC0415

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
    try:
        rel = path.relative_to(CURRICULUM.resolve())
    except ValueError:
        return 0
    m = DAY_FILE.match(path.name)
    if not m:
        if fs.APPENDIX_FILE.match(path.name):
            return appendix(payload, tool, ti, path, rel)
        return 0
    day = int(m.group(1))
    if len(rel.parts) > 1:
        # 下のフォルダの Day ファイルはループも目次も読まないので、検査を外れたコードの置き場になる
        emit({"file": str(rel), "judgement": "deny"}, True, [f"[filepath 一致検査] Day ファイルは material/30days-curriculum の直下に置きます（{rel}）"])
        return 0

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

    found = fs.scan_steps(after, path.name)
    steps = None
    if touched is not None:
        steps = {st for b, st in found if any(b.start <= n <= b.end for n in touched)}
        if not steps:
            return 0
    if not found:
        return 0
    judged, _problems = fs.judge_material(after, day, fs.ReaderTree(READER_TREE), path.name, steps=steps)
    bad = [v for v in judged if not v.ok]
    record = {
        "time": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "session_id": payload.get("session_id"),
        "tool": tool,
        "file": str(path.relative_to(ROOT)),
        "day": day,
        "steps": sorted(str(x) for x in steps) if steps is not None else "all",
        "blocks": [{"start": v.start, "end": v.end, "path": v.target, "step": v.step, "ok": v.ok, "why": v.why} for v in judged],
        "judgement": "deny" if bad else "allow",
    }
    head = [
        f"[filepath 一致検査] {tool} {record['file']}（Day {day:02d}）",
        f"照合先: reader-tree の Step の commit、対象ブロック {len(judged)} 件",
    ]
    if bad:
        lines = head + [f"- L{v.start}-{v.end} Step {v.step} {v.target}: {v.why}" for v in bad] + [
            "",
            "教材のコードは reader-tree（build/reader-tree）の Step の commit から写します（fence-spec §6）。",
            "過去の Day を直すときは、loop_runner.py fix-step で reader-tree の Step を直し、後続の Day を rebase して retag してから教材を直します。",
        ]
        emit(record, True, lines)
        return 0
    emit(record, False, head + [f"- L{v.start}-{v.end} Step {v.step} {v.target}: {v.why}" for v in judged])
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:  # noqa: BLE001 — 判定できないまま通さない（契約）
        msg = f"[filepath 一致検査] 検査が例外で止まりました: {exc!r}"
        print(msg, file=sys.stderr)
        try:
            with LOG.open("a", encoding="utf-8") as f:
                f.write(json.dumps({"error": msg}, ensure_ascii=False) + "\n")
        except OSError as log_error:
            print(f"[filepath 一致検査] ログにも書けません: {log_error!r}", file=sys.stderr)
        reason = msg + "\n検査を直すまで止める場合は .claude/disable-material-writing-gate を作ります（同じチェックアウトの他セッションにも効きます）。"
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": reason}}, ensure_ascii=False))
        sys.exit(0)
