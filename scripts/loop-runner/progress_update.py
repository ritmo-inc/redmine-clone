#!/usr/bin/env python3
"""progress.json に1つの Day の記録を足す（並行で書く書き手どうしが上書きし合わないため）。

progress.json は全 Day で1ファイルなので、2人が「読む → 直す → 書く」を同時に行うと、後に書いた人が先の人の記録を消す。
ここでは build/locks/commit.lock の flock の中で読み・混ぜ・書き・commit までを行う（commit-lock.sh・loop_runner.py と同じ lock）。
書き手が触れてよいのは自分の Day の3か所だけにする。phase・next・decision のような全体の欄は統合担当が直す。

  steps.NN                     その Day の Step の一覧（置き換え）
  gates.NN                     その Day のゲートの記録（キーごとに混ぜる。入れ子の dict も混ぜ、list は置き換え）
  reader_tree.days.NN.material_commit   教材の commit
  writing-lint-dispositions.json の entries のうち file が dayNN_ で始まるもの（置き換え）

dispositions も全 Day で1ファイルなので、Edit で直して commit-lock.sh で commit すると、別の書き手が書きかけた行まで
自分の commit に入る（git commit はファイル全体を記録する）。だからここで lock の中で読み・混ぜ・書き・commit する。

使い方:
  progress_update.py --day 6 --patch patch.json [--commit-msg-file msg.txt]
    patch.json は {"steps": [...], "gates": {...}, "material_commit": "abc1234", "dispositions": [...]} の形（どれも省ける）。
    dispositions は run_writing_lint.py --emit-pending と同じ形の entries（action・reason を足したもの）で、自分の Day の分を全部渡す。
    --commit-msg-file を渡すと、同じ lock の中で progress.json（dispositions を渡したならそれも）だけを commit する。
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import loop_runner as lr  # noqa: E402

ALLOWED = {"steps", "gates", "material_commit", "dispositions"}


def merge(base: dict[str, Any], patch: dict[str, Any]) -> dict[str, Any]:
    out = dict(base)
    for k, v in patch.items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = merge(out[k], v)
        else:
            out[k] = v
    return out


def apply_patch(data: dict[str, Any], day: int, patch: dict[str, Any]) -> dict[str, Any]:
    extra = set(patch) - ALLOWED
    if extra:
        raise lr.LoopError(f"書き手が書けるのは {sorted(ALLOWED)} だけです。{sorted(extra)} は統合担当が直します")
    key = f"{day:02d}"
    if "steps" in patch:
        if not isinstance(patch["steps"], list):
            raise lr.LoopError("steps は Step の list で渡します")
        data.setdefault("steps", {})[key] = patch["steps"]
    if "gates" in patch:
        if not isinstance(patch["gates"], dict):
            raise lr.LoopError("gates は dict で渡します")
        gates = data.setdefault("gates", {})
        gates[key] = merge(gates.get(key, {}), patch["gates"])
    if "material_commit" in patch:
        days = data.setdefault("reader_tree", {}).setdefault("days", {})
        if key not in days:
            raise lr.LoopError(f"reader_tree.days に Day {key} がありません（reader-tree の snapshot が先です）")
        days[key]["material_commit"] = patch["material_commit"]
    return data


def apply_dispositions(data: dict[str, Any], day: int, entries: Any) -> dict[str, Any]:
    """dispositions の entries のうち Day の分だけを置き換える。他の Day の行には触らない。"""
    prefix = f"day{day:02d}_"
    if not isinstance(entries, list):
        raise lr.LoopError("dispositions は entries の list で渡します")
    for e in entries:
        if not isinstance(e, dict) or not str(e.get("file", "")).startswith(prefix) or not str(e.get("key", "")).startswith(f"{e.get('file')}::"):
            raise lr.LoopError(f"dispositions に書けるのは file が {prefix} で始まり key が「file::」で始まる行だけです: {e}")
        if e.get("action") not in ("keep", "fixed") or not e.get("reason"):
            raise lr.LoopError(f"dispositions の行には action（keep か fixed）と reason が要ります: {e}")
    kept = [e for e in data.get("entries", []) if not str(e.get("file", "")).startswith(prefix)]
    return {**data, "entries": kept + entries}


def update(day: int, patch: dict[str, Any], msg_file: Path | None, progress: Path | None = None, dispositions: Path | None = None) -> None:
    path = progress or lr.PROGRESS
    disp_path = dispositions or path.parent / "writing-lint-dispositions.json"
    with lr.repo_lock("commit"):
        data = json.loads(path.read_text(encoding="utf-8"))
        rest = {k: v for k, v in patch.items() if k != "dispositions"}
        data = apply_patch(data, day, rest)
        rels = [path.name]
        if "dispositions" in patch:
            disp = apply_dispositions(json.loads(disp_path.read_text(encoding="utf-8")), day, patch["dispositions"])
            disp_path.write_text(json.dumps(disp, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            rels.append(str(disp_path.resolve().relative_to(path.parent.resolve())))
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        if msg_file is not None:
            repo = path.parent
            subprocess.run(["git", "-C", str(repo), "add", "--", *rels], check=True)
            r = subprocess.run(["git", "-C", str(repo), "commit", "-q", "-F", str(msg_file.resolve()), "--only", "--", *rels], capture_output=True, text=True)
            if r.returncode != 0:
                raise lr.LoopError(f"progress.json の commit が rc={r.returncode}: {(r.stdout + r.stderr).strip()[-400:]}")


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--day", type=int, required=True)
    ap.add_argument("--patch", required=True)
    ap.add_argument("--commit-msg-file")
    args = ap.parse_args(argv[1:])
    try:
        patch = json.loads(Path(args.patch).read_text(encoding="utf-8"))
        update(args.day, patch, Path(args.commit_msg_file) if args.commit_msg_file else None)
    except (lr.LoopError, json.JSONDecodeError, subprocess.CalledProcessError) as e:
        print(f"❌ {e}")
        return 1
    print(f"✅ progress.json の Day {args.day:02d} を更新しました" + ("（commit 済み）" if args.commit_msg_file else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
