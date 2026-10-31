#!/usr/bin/env python3
"""Makefile の zip-export と scaffold-manifest.json が食い違っていないかを見る。

販売 ZIP は `make zip-export` が作る。中身を決めるのは manifest（scripts/build-scaffold.sh が Day0 の
scaffold を作る）だが、zip-export の `-x` にも除外の一覧がある。片方だけを直すと、もう片方が古いまま
残り、次に ZIP の作り方を変えた人が古い側を信じる。生成ではなく突き合わせにしたのは、Makefile を人が
読める形のまま保ち、食い違いを CI で落とせば足りるため（qa-port-triage.md の「Phase 3.7」節）。

見ること（どれか1つでも当たれば exit 1）:
  1. manifest そのものの検査（区分の無い tracked ファイル・古いエントリ・day-budget・app-triage との食い違い）
  2. zip-export が scripts/build-scaffold.sh で scaffold を作り、その中で zip -r を実行していること
     （リポジトリ直下で zip -r を実行すると、完成品の app/ と tests/ が入る）
  3. `-x@FILE` を使っていないこと（.gitignore の書式は zip の一致規則と違い、`.env.example` を落としていた）
  4. `-x` の集合が、manifest の除外と untracked を zip の書式にした集合と同じであること（両方向）
  5. scaffold に入るファイルが `-x` に当たらないこと（配布のファイルを ZIP で落とさない）
  6. zip-export のレシピが決まった行だけでできていること。scaffold を作る・dist を作る・古い ZIP を消す・
     scaffold の中で `zip ... <ZIP> . -x ...` を1回・`scaffold_manifest.py verify-zip <ZIP>` で中身を確かめる・@echo。
     それ以外の行（scaffold に完成品を写す cp など）、zip の対象を「.」の他に足すこと、cd し直すことは落とす。
     最後の verify-zip が ZIP そのものを Day0 のツリーと比べるので、2〜6 は「その確かめを外していないか」の検査でもある

使い方: python3 check_scaffold_zip_sync.py [--repo DIR]
"""

from __future__ import annotations

import argparse
import posixpath
import re
import shlex
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sale_package  # noqa: E402
import scaffold_manifest  # noqa: E402


def expected_patterns(manifest: dict) -> list[str]:
    out = [scaffold_manifest.zip_pattern(e) for e in manifest.get("entries", []) if e.get("category") == "除外"]
    out += [scaffold_manifest.zip_pattern(e) for e in manifest.get("untracked", [])]
    return out


BUILD_CMD = ["bash", "scripts/build-scaffold.sh"]
VERIFY_CMD = ["python3", "scripts/curriculum-qa/scaffold_manifest.py", "verify-zip"]


def make_var(text: str, name: str) -> str | None:
    m = re.search(rf"^{re.escape(name)}\s*:?=\s*(\S+)\s*$", text, re.M)
    return m.group(1) if m else None


def check_recipe(recipe: list[str], scaffold_dir: str, zip_rel: str, want_dir: str) -> list[str]:
    """zip-export のレシピが決まった形だけでできているかを見る。"""
    errors: list[str] = []
    if scaffold_dir != want_dir:
        errors.append(f"SCAFFOLD_DIR が manifest の scaffold_dir_default（{want_dir}）ではありません: {scaffold_dir}")
    var = "$(SCAFFOLD_DIR)"
    seen: list[str] = []
    for line in recipe:
        if line.startswith("@echo"):
            continue
        words = shlex.split(line)
        if words == BUILD_CMD + [var]:
            seen.append("build")
        elif words == ["mkdir", "-p", posixpath.dirname(zip_rel)]:
            seen.append("mkdir")
        elif words == ["rm", "-f", zip_rel]:
            seen.append("rm")
        elif words == VERIFY_CMD + [zip_rel]:
            seen.append("verify")
        elif "zip" in words:
            seen.append("zip")
            errors += check_zip_words(words, scaffold_dir, zip_rel)
        else:
            errors.append(f"zip-export に決まった形でない行があります（scaffold に別のファイルを写すなど）: {line[:100]}")
    want = ["build", "mkdir", "rm", "zip", "verify"]
    if seen != want:
        errors.append(f"zip-export の行の並びが {want} ではありません: {seen}")
    return errors


def check_zip_words(words: list[str], scaffold_dir: str, zip_rel: str) -> list[str]:
    """`cd $(SCAFFOLD_DIR) && [VAR=値 ...] zip -オプション... <ZIP> . (-x パターン)...` だけを通す。"""
    bad = f"zip の行が `cd $(SCAFFOLD_DIR) && TZ=UTC zip -r -X -q <ZIP> . -x ...` の形ではありません: {' '.join(words)[:120]}"
    if words[:3] != ["cd", "$(SCAFFOLD_DIR)", "&&"]:
        return [f"zip -r を scaffold の出力先（$(SCAFFOLD_DIR)）の中で実行していません（リポジトリ直下で固めると完成品の app/ と tests/ が入ります）。{bad}"]
    i = 3
    while i < len(words) and re.fullmatch(r"[A-Z_]+=\S*", words[i]):
        i += 1
    if i >= len(words) or words[i] != "zip":
        return [bad]
    i += 1
    while i < len(words) and words[i].startswith("-") and words[i] != "-x" and not words[i].startswith(("-x@", "-i", "-@")):
        i += 1
    if i + 1 >= len(words):
        return [bad]
    errors: list[str] = []
    if posixpath.normpath(posixpath.join(scaffold_dir, words[i])) != zip_rel:
        errors.append(f"zip の出力先が manifest の zip（{zip_rel}）ではありません: {words[i]}")
    if words[i + 1] != ".":
        errors.append("zip -r の対象が「.」（scaffold の中身全部）になっていません")
    rest = words[i + 2 :]
    pairs_ok = len(rest) % 2 == 0 and all(
        rest[k] == "-x" and not rest[k + 1].startswith("-") and "$" not in rest[k + 1] and rest[k + 1] not in ("&&", ";", "|")
        for k in range(0, len(rest), 2)
    )
    if not pairs_ok:
        errors.append(f"zip の対象「.」の後ろは `-x パターン` の並びだけにします（対象を足す・cd し直す・別のコマンドをつなぐのは不可）。{bad}")
    return errors


def check(repo: Path) -> list[str]:
    errors: list[str] = []
    manifest, _, classes, manifest_errors = scaffold_manifest.load_all(repo)
    errors += [f"manifest: {e}" for e in manifest_errors]
    makefile = repo / "Makefile"
    sale_package.zip_command.cache_clear()
    try:
        sale_package.zip_command(makefile)
    except ValueError as exc:
        return errors + [str(exc)]
    text = makefile.read_text(encoding="utf-8")
    recipe = sale_package._recipe(text, sale_package.TARGET)
    meta = manifest.get("meta", {})
    if not any("scripts/build-scaffold.sh" in line for line in recipe):
        errors.append("zip-export が scripts/build-scaffold.sh を呼んでいません（scaffold を作らずに固めています）")
    if not any("verify-zip" in line for line in recipe):
        errors.append("zip-export が scaffold_manifest.py verify-zip で ZIP の中身を確かめていません")
    errors += check_recipe(
        recipe,
        make_var(text, "SCAFFOLD_DIR") or "",
        str(meta.get("zip", "")),
        str(meta.get("scaffold_dir_default", "")),
    )
    files = sale_package.zip_exclude_files(makefile)
    if files:
        errors.append(f"-x@FILE は使いません（{files}）。除外は manifest に書き、-x に1つずつ並べます")
    actual = list(sale_package.zip_exclude_patterns(makefile))
    want = expected_patterns(manifest)
    for p in sorted(set(want) - set(actual)):
        errors.append(f"manifest では除外なのに Makefile の -x にありません: {p}")
    for p in sorted(set(actual) - set(want)):
        errors.append(f"Makefile の -x にあるのに manifest の除外・untracked にありません: {p}")
    for p in sorted({p for p in actual if actual.count(p) > 1}):
        errors.append(f"Makefile の -x が重複しています: {p}")
    if not manifest_errors:
        for name in scaffold_manifest.day0_files(classes):
            if not sale_package.is_in_zip(name, tuple(actual)):
                errors.append(f"scaffold に入る {name} が Makefile の -x に当たって ZIP から落ちます")
    return errors


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--repo", default=str(scaffold_manifest.REPO))
    args = ap.parse_args(argv[1:])
    errors = check(Path(args.repo).resolve())
    for e in errors:
        print(f"❌ {e}")
    if errors:
        print(f"❌ check_scaffold_zip_sync: {len(errors)} 件")
        return 1
    print("✅ check_scaffold_zip_sync: Makefile の zip-export の -x と manifest の除外・untracked が一致")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
