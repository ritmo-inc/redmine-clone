#!/usr/bin/env python3
"""scaffold-manifest.json を読み、tracked ファイルの区分と Day0 のツリー（scaffold）を決める。

配布・写経・除外の境界を1か所（material/_meta/scaffold-manifest.json）で決めるための読み手。
scripts/build-scaffold.sh（Day0 のツリーを作る）、check_scaffold_zip_sync.py（Makefile の -x との突き合わせ）、
sale_package.py（ZIP に何が入るかの予測）がこれを使う。区分の読み方を3か所に書き写すと、どれか1つだけが
古くなるため。

使い方:
  scaffold_manifest.py check [--repo DIR]            定義の検査だけ（exit 1 で失敗）
  scaffold_manifest.py build OUT [--repo DIR]        検査に通ったら OUT に Day0 のツリーを作る
  scaffold_manifest.py list [--repo DIR]             Day0 のツリーに入るファイルの一覧
  scaffold_manifest.py learner-file PATH [--repo DIR] 読者の版（learner_lines を当てた版）を標準出力へ
  scaffold_manifest.py verify-zip ZIP [--repo DIR]    ZIP の中身が Day0 のツリーと1バイトも違わないかを見る
                                                     （違えば ZIP を消して exit 1。make zip-export の最後に呼ぶ）

検査すること（どれか1つでも当たれば exit 1）:
  1. どのエントリにも当たらない tracked ファイル（区分の無いファイル）
  2. どの tracked ファイルにも当たらないエントリ（消えたファイルを指す古い行）
  3. 1つのファイルに path が2つ、または path の無いファイルに glob が2つ当たる（どちらの区分か決まらない）
  4. 区分・glob の書式の誤り
  5. day-budget.json との食い違い（Day が書くのに写経でない、写経なのにどの Day も書かない、
     stub の宣言と配布の骨組み（typed_lines）が合わない、distributed で配布・除外としたものと区分が違う）
  6. app-triage.md の「ルート直下」表の配布の区分との食い違い
  7. 配布のファイルの learner_edits（読者の版への書き換え）の from が、そのファイルの中で1か所に当たらない
  8. Day0 のツリーの中身に meta.forbidden_in_day0 の語（作者の個人情報・作者の道具の名前）が残っている

build はさらに、tracked ファイルに commit していない変更があれば止める。中身は作業ツリーから読むので、
commit 前の書きかけ（秘密の値を入れた .env.example など）がそのまま販売 ZIP に入るのを防ぐため。
"""

from __future__ import annotations

import argparse
import json
import zipfile
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_day_budget as cdb  # noqa: E402

REPO = Path(__file__).resolve().parents[2]
MANIFEST_REL = "material/_meta/scaffold-manifest.json"
BUDGET_REL = "material/_meta/day-budget.json"
TRIAGE_REL = "material/_meta/app-triage.md"
CATEGORIES = ("配布", "写経", "除外")
# zip の格納時刻を固定する（同じ入力から同じ ZIP を作るため）。2026-01-01 00:00:00 UTC
FIXED_MTIME = 1767225600


class ManifestError(Exception):
    pass


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _git(repo: Path, *args: str) -> str:
    try:
        return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True).stdout
    except (OSError, subprocess.CalledProcessError) as exc:
        detail = getattr(exc, "stderr", "") or str(exc)
        raise ManifestError(
            f"{repo} で git {' '.join(args)} が失敗しました（区分は git の tracked ファイルで決めるので、git のリポジトリの中で実行します）: "
            f"{detail.strip()[:200]}"
        ) from exc


def tracked_files(repo: Path) -> list[str]:
    return sorted(f for f in _git(repo, "ls-files", "-z").split("\0") if f)


def dirty_files(repo: Path) -> list[str]:
    """HEAD と違う tracked ファイル（索引に足しただけのものも含む）。"""
    return [line[3:] for line in _git(repo, "status", "--porcelain", "--untracked-files=no").splitlines() if line.strip()]


def _pattern(entry: dict[str, Any]) -> tuple[str, str]:
    """("path", 値) か ("glob", ディレクトリ) を返す。書式が違えば ManifestError。"""
    has_path, has_glob = "path" in entry, "glob" in entry
    if has_path == has_glob:
        raise ManifestError(f"path と glob のどちらか1つだけを書きます: {entry}")
    if has_path:
        value = entry["path"]
        if not value or value.startswith("/") or "*" in value or value.endswith("/"):
            raise ManifestError(f"path は1ファイルの相対パスです: {value!r}")
        return "path", value
    value = entry["glob"]
    if not value.endswith("/**") or "*" in value[:-3] or value.startswith("/"):
        raise ManifestError(f"glob は「ディレクトリ/**」の形だけを使います: {value!r}")
    return "glob", value[:-3]


def matches(entry: dict[str, Any], name: str) -> bool:
    kind, value = _pattern(entry)
    return name == value if kind == "path" else name.startswith(value + "/")


def zip_pattern(entry: dict[str, Any]) -> str:
    """Makefile の zip -x に書く形。zip の * は / もまたぐので「ディレクトリ/*」で配下全部になる。"""
    kind, value = _pattern(entry)
    return value if kind == "path" else value + "/*"


def classify(manifest: dict[str, Any], files: list[str]) -> tuple[dict[str, dict[str, Any]], list[str]]:
    """{ファイル: 当たったエントリ} と、誤りの一覧を返す。"""
    errors: list[str] = []
    entries = manifest.get("entries", [])
    for e in entries:
        try:
            _pattern(e)
        except ManifestError as exc:
            errors.append(str(exc))
            continue
        if e.get("category") not in CATEGORIES:
            errors.append(f"{e.get('path') or e.get('glob')}: category は {'/'.join(CATEGORIES)} のどれかです（{e.get('category')!r}）")
        if "day0" in e and (e.get("day0") != "stub" or e.get("category") != "写経"):
            errors.append(f"{e.get('path') or e.get('glob')}: day0 は写経のエントリに \"stub\" だけを書けます")
        if "learner_edits" in e:
            edits = e["learner_edits"]
            if "path" not in e or e.get("category") != "配布":
                errors.append(f"{e.get('path') or e.get('glob')}: learner_edits は配布の path のエントリにだけ書けます")
            elif not isinstance(edits, list) or not all(
                isinstance(x, dict) and isinstance(x.get("from"), str) and x["from"] and (x.get("to") is None or isinstance(x.get("to"), str))
                for x in edits
            ):
                errors.append(f"{e['path']}: learner_edits は {{\"from\": 行（複数行は \\n でつなぐ）, \"to\": 置き換える行か null}} の並びです")
    for e in manifest.get("untracked", []):
        try:
            _pattern(e)
        except ManifestError as exc:
            errors.append(f"untracked: {exc}")
    if errors:
        return {}, errors

    result: dict[str, dict[str, Any]] = {}
    used: set[int] = set()
    for f in files:
        exact = [i for i, e in enumerate(entries) if "path" in e and matches(e, f)]
        globs = [i for i, e in enumerate(entries) if "glob" in e and matches(e, f)]
        if len(exact) > 1:
            errors.append(f"{f}: path のエントリが {len(exact)} 個当たります（区分が決まりません）")
            continue
        if not exact and len(globs) > 1:
            names = ", ".join(entries[i]["glob"] for i in globs)
            errors.append(f"{f}: glob のエントリが {len(globs)} 個当たります（{names}。path で区分を書いてください）")
            continue
        hit = exact or globs
        if not hit:
            errors.append(f"{f}: scaffold-manifest.json のどのエントリにも当たりません（区分が無い tracked ファイル）")
            continue
        used.add(hit[0])
        used.update(globs)
        result[f] = entries[hit[0]]
    for i, e in enumerate(entries):
        if i not in used:
            errors.append(
                f"{e.get('path') or e.get('glob')}: どの tracked ファイルにも当たりません（消えたファイルを指す古いエントリ。"
                "git archive などから git add -A で索引を作り直したなら、.gitignore に当たる tracked ファイル（.vscode/ など）が落ちているので git add -f を使います）"
            )
    for e in manifest.get("untracked", []):
        hit = [f for f in files if matches(e, f)]
        if hit:
            errors.append(f"untracked の {e.get('path') or e.get('glob')} に tracked ファイルが当たります: {hit[:3]}")
    return result, errors


def _distributed_kind(entry: dict[str, Any]) -> str | None:
    kind = str(entry.get("kind", ""))
    if entry.get("typed_lines") is not None:
        return "stub"
    if kind.startswith("配布か"):
        return None
    if kind.startswith("配布"):
        return "配布"
    if kind.startswith(("除外", "コマンドで生成")):
        return "除外"
    return None


def check_budget(classes: dict[str, dict[str, Any]], budget: dict[str, Any], repo: Path) -> list[str]:
    errors: list[str] = []
    typed: dict[str, int] = {}
    first_mode: dict[str, str] = {}
    for d in budget.get("days", []):
        for f in d.get("files", []):
            typed.setdefault(f["path"], int(d["day"]))
            first_mode.setdefault(f["path"], str(f.get("mode", "whole")))
    _, first = cdb.line_owner(budget, repo)
    for p, day in sorted(typed.items()):
        if p not in classes:
            errors.append(f"{p}: Day{day} が書くのに tracked でないか、区分がありません")
        elif classes[p]["category"] != "写経":
            errors.append(f"{p}: Day{day} が書くのに区分が {classes[p]['category']} です（写経にします）")
    for p, e in sorted(classes.items()):
        if e["category"] == "写経" and p not in typed:
            errors.append(f"{p}: 写経なのに day-budget.json のどの Day も書きません")
        stub = e.get("day0") == "stub"
        if e["category"] == "写経" and p in typed and first_mode[p] != "whole" and not stub:
            errors.append(f"{p}: 最初の Day{typed[p]} は既にあるファイルに足す（mode {first_mode[p]}）のに、Day0 のツリーにありません")
        if e["category"] == "写経" and p in typed and stub != (first.get(p) == 0):
            want = "stub（配布の骨組み）" if first.get(p) == 0 else "無し（最初の Day に打つ）"
            errors.append(f"{p}: day-budget では Day0 の形が {want} なのに、manifest の day0 は {e.get('day0')!r} です")
    patterns = cdb.distributed_patterns(budget)
    for p, e in sorted(classes.items()):
        dist = cdb.match_distributed(p, patterns)
        if dist is None:
            continue
        want = _distributed_kind(dist)
        got = "stub" if e.get("day0") == "stub" else e["category"]
        if want is not None and want != got:
            errors.append(f"{p}: day-budget の distributed は {dist.get('kind')!r} なのに、manifest は {got} です")
    return errors


def triage_root_rows(text: str) -> dict[str, str]:
    m = re.search(r"<!-- root-triage:begin -->\n(.*?)<!-- root-triage:end -->", text, re.S)
    if not m:
        raise ManifestError("app-triage.md に root-triage の印がありません")
    rows: dict[str, str] = {}
    for line in m.group(1).splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 6 or cells[0] in ("対象", "---") or set(cells[0]) <= {"-"}:
            continue
        rows[cells[0].strip("`")] = cells[-1]
    return rows


def check_triage(classes: dict[str, dict[str, Any]], triage_text: str) -> list[str]:
    errors: list[str] = []
    try:
        rows = triage_root_rows(triage_text)
    except ManifestError as exc:
        return [str(exc)]
    for p, e in sorted(classes.items()):
        if "/" in p and not p.startswith("/"):
            continue
        kind = rows.get(p)
        if kind is None:
            errors.append(f"{p}: app-triage.md の「ルート直下」表に行がありません")
        elif kind != e["category"]:
            errors.append(f"{p}: app-triage.md の配布の区分は {kind} なのに、manifest は {e['category']} です")
    return errors


def check_day0_content(repo: Path, manifest: dict[str, Any], budget: dict[str, Any], classes: dict[str, dict[str, Any]]) -> list[str]:
    """Day0 のツリーの中身を作ってみて、learner_edits が当たるか、禁止の語が残っていないかを見る。"""
    errors: list[str] = []
    owner, _ = cdb.line_owner(budget, repo)
    words = [str(w) for w in manifest.get("meta", {}).get("forbidden_in_day0", [])]
    for p in day0_files(classes):
        try:
            data = day0_content(repo, p, classes[p], owner)
        except ManifestError as exc:
            errors.append(str(exc))
            continue
        try:
            text = data.decode("utf-8")
        except UnicodeDecodeError:
            continue
        for n, line in enumerate(text.splitlines(), 1):
            hit = [w for w in words if w.lower() in line.lower()]
            if hit:
                errors.append(f"{p}:{n}: Day0 のツリーに {hit} が残っています（learner_edits で読者の版から外します）: {line.strip()[:80]}")
    return errors


def load_all(repo: Path) -> tuple[dict[str, Any], dict[str, Any], dict[str, dict[str, Any]], list[str]]:
    manifest = load_json(repo / MANIFEST_REL)
    budget = load_json(repo / BUDGET_REL)
    files = tracked_files(repo)
    classes, errors = classify(manifest, files)
    if not errors:
        errors += check_budget(classes, budget, repo)
        triage = repo / TRIAGE_REL
        if triage.is_file():
            errors += check_triage(classes, triage.read_text(encoding="utf-8"))
        else:
            errors.append(f"{TRIAGE_REL} がありません")
    if not errors:
        errors += check_day0_content(repo, manifest, budget, classes)
    return manifest, budget, classes, errors


def day0_files(classes: dict[str, dict[str, Any]]) -> list[str]:
    return sorted(p for p, e in classes.items() if e["category"] == "配布" or e.get("day0") == "stub")


def apply_learner_edits(path: str, text: str, edits: list[dict[str, Any]]) -> str:
    """from の行の並びを to に置き換える（to が null なら消す）。from が1か所に当たらなければ ManifestError。

    行番号ではなく行の中身で当てるのは、本体のファイルを直したときに、ずれた行を黙って書き換えないため。
    """
    lines = text.split("\n")
    for edit in edits:
        want = edit["from"].split("\n")
        at = [i for i in range(len(lines) - len(want) + 1) if lines[i : i + len(want)] == want]
        if len(at) != 1:
            raise ManifestError(
                f"{path}: learner_edits の from が {len(at)} か所に当たります（1か所だけに当てます。本体を直したなら manifest も直します）: {edit['from'][:60]!r}"
            )
        new = [] if edit.get("to") is None else edit["to"].split("\n")
        lines[at[0] : at[0] + len(want)] = new
    return "\n".join(lines)


def day0_content(repo: Path, path: str, entry: dict[str, Any], owner: dict[str, dict[int, int]]) -> bytes:
    """Day0 の中身。stub は check_day_trees.build_tree と同じ規則（空行と Day0 の行だけ残す）で作る。

    配布のファイルに learner_edits があれば、作者の道具だけに要る行や作者の個人情報を外した読者の版にする。
    """
    if entry.get("day0") != "stub":
        data = (repo / path).read_bytes()
        if entry.get("learner_edits"):
            data = apply_learner_edits(path, data.decode("utf-8"), entry["learner_edits"]).encode("utf-8")
        return data
    lines = cdb.read_lines(repo / path) or []
    own = owner.get(path, {})
    keep = [line for i, line in enumerate(lines, 1) if not line.strip() or own.get(i, 0) <= 0]
    return ("\n".join(keep) + "\n").encode("utf-8")


def learner_file(repo: Path, budget: dict[str, Any], path: str) -> str:
    lines = cdb.read_lines(repo / path)
    if lines is None:
        raise ManifestError(f"{path} がありません")
    found = False
    for d in budget.get("days", []):
        for f in d.get("files", []):
            if f["path"] == path and f.get("learner_lines"):
                found = True
                for k, v in f["learner_lines"].items():
                    lines[int(k) - 1] = v
    if not found:
        raise ManifestError(f"{path}: day-budget.json に learner_lines がありません")
    return "\n".join(lines) + "\n"


def _safe_out(out: Path, repo: Path, names: list[str]) -> str | None:
    """消してよい出力先か。消してはいけない場所なら理由を返す。

    中身を消して作り直すので、リポジトリの build/ の下か、空か、前回の scaffold と同じ名前のファイルしか
    無い場所だけを使う（読者が poetry install した .venv などが入っていたら消さない）。
    """
    out = out.resolve()
    if out == Path(out.anchor) or out == Path.home().resolve():
        return f"{out} は消せません"
    if out == repo or out in repo.parents:
        return f"{out} はリポジトリそのものかその親です"
    if (out / ".git").exists():
        return f"{out} に .git があります"
    if out.exists() and any(out.iterdir()):
        build = (repo / "build").resolve()
        extra = sorted(str(f.relative_to(out)) for f in out.rglob("*") if not f.is_dir() and str(f.relative_to(out)) not in names)
        if build not in out.parents and extra:
            return f"{out} に scaffold 以外のファイルがあり、リポジトリの build/ の下でもありません（{extra[:3]}）"
    return None


def build(repo: Path, out: Path) -> int:
    dirty = dirty_files(repo)
    if dirty:
        print(f"❌ commit していない tracked ファイルの変更があります（{len(dirty)} 件: {dirty[:5]}）。scaffold は作業ツリーから作るので、commit してから作ります")
        return 1
    manifest, budget, classes, errors = load_all(repo)
    if errors:
        for e in errors:
            print(f"❌ {e}")
        print(f"❌ scaffold-manifest の検査に失敗しました（{len(errors)} 件）。scaffold は作りません")
        return 1
    names = day0_files(classes)
    reason = _safe_out(out, repo, names)
    if reason:
        print(f"❌ 出力先: {reason}")
        return 2
    owner, _ = cdb.line_owner(budget, repo)
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    for p in names:
        target = out / p
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(day0_content(repo, p, classes[p], owner))
        target.chmod(0o644)
    # 子から先に時刻をそろえる（ファイルを書くと親ディレクトリの時刻が動くため）
    for path in sorted(out.rglob("*"), key=lambda x: len(x.parts), reverse=True) + [out]:
        os.utime(path, (FIXED_MTIME, FIXED_MTIME))
        if path.is_dir():
            path.chmod(0o755)
    counts = {c: sum(1 for e in classes.values() if e["category"] == c) for c in CATEGORIES}
    print(
        f"✅ scaffold を {out} に作りました（{len(names)} ファイル。tracked {len(classes)} 件 = "
        f"配布 {counts['配布']}・写経 {counts['写経']}・除外 {counts['除外']}）"
    )
    return 0


def verify_zip(repo: Path, zip_path: Path) -> int:
    """ZIP の中身（ファイルの一覧と各ファイルのバイト列）が Day0 のツリーと同じかを見る。違えば ZIP を消す。

    Makefile の zip-export の書き方がどう崩れても（zip の対象を足す・scaffold に完成品を写す・cd し直す）、
    できた ZIP そのものを manifest から作った正解と比べれば、完成品の入った ZIP が dist/ に残らない。
    """
    manifest, budget, classes, errors = load_all(repo)
    if not errors:
        owner, _ = cdb.line_owner(budget, repo)
        want = {p: day0_content(repo, p, classes[p], owner) for p in day0_files(classes)}
        try:
            with zipfile.ZipFile(zip_path) as z:
                got = {i.filename: z.read(i) for i in z.infolist() if not i.is_dir()}
        except (OSError, zipfile.BadZipFile) as exc:
            got = {}
            errors.append(f"{zip_path} を開けません: {exc}")
        extra = sorted(set(got) - set(want))
        missing = sorted(set(want) - set(got)) if got else []
        if extra:
            errors.append(f"Day0 のツリーに無いファイルが ZIP に {len(extra)} 件入っています: {extra[:8]}")
        if missing:
            errors.append(f"Day0 のツリーのファイルが ZIP に {len(missing)} 件ありません: {missing[:8]}")
        changed = sorted(p for p in set(want) & set(got) if want[p] != got[p])
        if changed:
            errors.append(f"Day0 のツリーと中身が違うファイルが ZIP に入っています: {changed[:8]}")
    if errors:
        for e in errors:
            print(f"❌ {e}")
        if zip_path.exists():
            zip_path.unlink()
            print(f"❌ {zip_path} を消しました（Day0 のツリーと違う ZIP を配らないため）")
        return 1
    print(f"✅ {zip_path} は Day0 のツリー（{len(want)} ファイル）と1バイトも違いません")
    return 0


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("command", choices=("check", "build", "list", "learner-file", "verify-zip"))
    ap.add_argument("arg", nargs="?")
    ap.add_argument("--repo", default=str(REPO))
    args = ap.parse_args(argv[1:])
    repo = Path(args.repo).resolve()
    try:
        if args.command == "build":
            return build(repo, Path(args.arg or repo / load_json(repo / MANIFEST_REL)["meta"]["scaffold_dir_default"]))
        if args.command == "verify-zip":
            return verify_zip(repo, Path(args.arg or repo / load_json(repo / MANIFEST_REL)["meta"]["zip"]))
        manifest, budget, classes, errors = load_all(repo)
        if args.command == "learner-file":
            if not args.arg:
                print("❌ learner-file にはパスを渡します", file=sys.stderr)
                return 2
            sys.stdout.write(learner_file(repo, budget, args.arg))
            return 0
        if errors:
            for e in errors:
                print(f"❌ {e}")
            print(f"❌ scaffold-manifest の検査に失敗しました（{len(errors)} 件）")
            return 1
        if args.command == "list":
            for p in day0_files(classes):
                print(p)
            return 0
        print(f"✅ scaffold-manifest: tracked {len(classes)} 件がすべて1つの区分に入り、古いエントリは 0 件")
        return 0
    except ManifestError as exc:
        print(f"❌ {exc}")
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
