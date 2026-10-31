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

使い方: python3 check_scaffold_zip_sync.py [--repo DIR]
"""

from __future__ import annotations

import argparse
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


def check(repo: Path) -> list[str]:
    errors: list[str] = []
    manifest, _, classes, manifest_errors = scaffold_manifest.load_all(repo)
    errors += [f"manifest: {e}" for e in manifest_errors]
    makefile = repo / "Makefile"
    sale_package.zip_command.cache_clear()
    try:
        words = sale_package.zip_command(makefile)
    except ValueError as exc:
        return errors + [str(exc)]
    recipe = sale_package._recipe(makefile.read_text(encoding="utf-8"), sale_package.TARGET)
    build_line = next((line for line in recipe if "scripts/build-scaffold.sh" in line), None)
    zip_line = next((line for line in recipe if "zip -r" in line), "")
    if build_line is None:
        errors.append("zip-export が scripts/build-scaffold.sh を呼んでいません（scaffold を作らずに固めています）")
    else:
        out_dir = shlex.split(build_line)[-1]
        zip_words = shlex.split(zip_line)
        if zip_words[:3] != ["cd", out_dir, "&&"]:
            errors.append(
                f"zip -r を scaffold の出力先（{out_dir}）の中で実行していません: {zip_line[:80]}"
                "（リポジトリ直下で固めると完成品の app/ と tests/ が入ります）"
            )
    if "." not in words:
        errors.append("zip -r の対象が「.」（scaffold の中身全部）になっていません")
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
