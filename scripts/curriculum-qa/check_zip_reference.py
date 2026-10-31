#!/usr/bin/env python3
"""配布用 ZIP に入らないものと「見比べて確認してください」と書いていないかを見る。

移植元（姉妹教材）で見つかった最も重い1件。8箇所が「このリポジトリの ◯◯ と見比べて
確認してください」と書いていた。ZIP にはその照合先が入っておらず、買った人は自分のファイルを照合できない。

判定は「照合を指示する語」と「ZIP に入らない置き場」の同居に絞る。置き場を挙げる
だけの文は対象にしない。フォルダを作る指示や、ファイルを作る手順表は正しい記述である。
照合先として挙げているかどうかが分かれ目になる。

ZIP に何が入るかは `sale_package` が scaffold-manifest.json と `Makefile` の `zip-export` から読む。梱包内容を変えたら
この判定も一緒に動く。置き場として拾う名前も、リポジトリの tracked ファイルから作る
（直下のディレクトリ名と直下のファイル名）。
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

from markdown_scan import paragraph_line, paragraph_text, paragraphs
from sale_package import not_in_zip as _not_in_zip
from sale_package import tracked_files

# 「手元の物と突き合わせろ」と読者に言う語。
COMPARE = re.compile(r"見比べ|見くらべ|照合|突き合わせ|突合|比較して(?:確認|見)|と比べて(?:確認|み)")


def _location_names() -> tuple[str, str]:
    """(直下のディレクトリ名の選択肢, 直下のファイル名の選択肢) を正規表現の断片で返す。"""
    files = tracked_files()
    dirs = sorted({f.split("/")[0] for f in files if "/" in f}, key=len, reverse=True)
    roots = sorted({f for f in files if "/" not in f}, key=len, reverse=True)
    return "|".join(map(re.escape, dirs)), "|".join(map(re.escape, roots))


_DIRS, _ROOTS = _location_names()
# 文中に現れる置き場。バッククォート内でも地の文でも拾いたいので、
# インラインコードは潰さずに走査する。`app/` だけの言及は置き場を指さないので取らない。
#
# 教材はリポジトリ直下からの相対でも同じ置き場を書く（`./app/routes/task.py`、
# `/app/routes/task.py`、`redmine-clone/app/routes/task.py`）。前置きを取らずに直前の文字だけを
# 見ていると、`.` や `/` に続く形が全部この判定の外へ出る。前置きを剥がしてから同じ判定へ掛ける。
REPO_PREFIX = r"(?:\.{1,2}/|/|redmine-clone/)?"
LOCATION = re.compile(
    rf"(?<![\w/.-]){REPO_PREFIX}"
    rf"((?:{_DIRS})/[\w.\[\]-]+(?:/[\w.\[\]-]+)*|(?:{_ROOTS})(?![\w.-]))"
)
# 断りの及ぶ範囲を決めるために拾う語。LOCATION と違い、末尾の階層が無い
# `prompt/` のようなディレクトリも取る。断り書きは個別のファイルではなく
# 「`prompt/` は入っていません」と大きく書くのが普通なので、
# ここを取らないと断りがどのファイルにも結び付かない。
DISCLAIM_SCOPE = re.compile(
    rf"(?<![\w/.-]){REPO_PREFIX}"
    rf"((?:{_DIRS})/(?:[\w.\[\]-]+(?:/[\w.\[\]-]+)*)?|(?:{_ROOTS})(?![\w.-]))"
)
# 「ZIP には入っていません」と断ってある文は、読者を存在しない物へ送らない。
# 移植元の修正はこの断りを添える形で入れたので、断りごと赤くしては直した意味が消える。
DISCLAIMED = re.compile(r"ZIP\s*(?:に|には)[^。]{0,40}(?:入って?い?ません|入りません|含まれ(?:て?い?)?ません)")
# 断りの効く範囲を切る区切り。段落まるごとを免除にすると、
# 「`prompt/a.md` は ZIP に入っていません。一方 `prompt/b.md` と見比べてください。」の
# 後半まで一緒に免除され、実害のある指示が黙って通る。
SENTENCE_END = "。"
# 照合を指示する文が、自分で照合先を名指ししているかを見るための語。ZIP に入るか
# どうかは問わない。名指ししていれば、段落の他の文が挙げた置き場は照合先ではない。
# 名指ししていなければ照合先は前の文にある（「…と同じです。手元のコードと見比べて
# ください。」）ので、段落全体から探す。
# 拡張子だけで判定すると `Flask-Login.` のような地の文の語まで照合先になるので、
# インラインコードの中に在る形か、`/` を含む形に絞る。URL は照合先ではないので外す。
INLINE_CODE = re.compile(r"`+([^`]+)`+")
URL = re.compile(r"https?://\S+")
NAMED_FILE = re.compile(r"[\w.\[\]-]+\.[A-Za-z0-9]{1,6}\b")
NAMED_PATH = re.compile(r"[\w.\[\]-]+/[\w./\[\]-]*")
# 照合を打ち消す語。「`prompt/prompt.md` と見比べる必要はありません」は、読者を
# 存在しない照合先へ送らないための正しい案内である。照合の語だけで一致を取ると、
# この案内ごと赤くなる。語の直後に続く形だけを見る。
NEGATED = re.compile(
    r"\n?(?:する|し|せ|る|す|て|た)?[はをも]?\n?"
    r"(?:必要(?:は)?(?:あり|ござい)?ませ[んぬ]|必要(?:は)?な(?:い|く)|不要"
    r"|ないで|なくて|ずに|ません)"
)


def not_in_zip(location: str) -> bool:
    """その置き場が配布用 ZIP に入らないなら True（判定は sale_package）。"""
    return _not_in_zip(location)


def _demands_compare(joined: str) -> bool:
    """その文が照合を指示しているなら True。打ち消しで続く言い回しは数えない。"""
    return any(not NEGATED.match(joined, m.end()) for m in COMPARE.finditer(joined))


def _names_target(sentence: str) -> bool:
    """その文が照合先を自分で名指ししているなら True。"""
    without_url = URL.sub(" ", sentence)
    if NAMED_PATH.search(without_url):
        return True
    return any(NAMED_FILE.search(m.group(1)) for m in INLINE_CODE.finditer(without_url))


def _sentences(joined: str) -> list[tuple[int, str]]:
    """段落を句点で切る。(段落内の開始位置, 文) を返す。切れ目の句点は前の文に残す。

    開始位置を添えるのは、文の中で見つけた位置を段落全体の位置へ戻して
    行番号を引くためである。
    """
    out: list[tuple[int, str]] = []
    start = 0
    while True:
        i = joined.find(SENTENCE_END, start)
        if i < 0:
            break
        out.append((start, joined[start : i + 1]))
        start = i + 1
    if joined[start:]:
        out.append((start, joined[start:]))
    return out


def disclaimed_locations(joined: str) -> set[str]:
    """断りが効いている置き場を返す。

    断りは、それを書いた文が名指ししている置き場にだけ効かせる。段落まるごとを
    免除にすると、断った置き場の隣に並んだ別の置き場まで一緒に免除される。

    断り書きは個別のファイル名ではなく「`prompt/` は入っていません」と
    大きく書くことが多い。末尾が `/` の語はその配下すべてを指す断りとして扱う。
    """
    out: set[str] = set()
    for _, sentence in _sentences(joined):
        if not DISCLAIMED.search(sentence):
            continue
        out.update(m.group(1) for m in DISCLAIM_SCOPE.finditer(sentence))
    return out


def _is_disclaimed(location: str, disclaimed: set[str]) -> bool:
    return any(
        location == d or (d.endswith("/") and location.startswith(d)) for d in disclaimed
    )


def find_refs(paths: list[Path]) -> list[tuple[str, int, str, str]]:
    """(ファイル名, 行番号, 置き場, 該当行) を返す。

    照合の指示は、それを書いた文が名指ししている置き場にだけ結び付ける。段落まるごとを
    照合先の範囲にすると、「`prompt/missing.md` を作ります。次に `README.md` と
    見比べて確認してください。」の作成の指示まで照合先として挙がる。照合されているのは
    ZIP に入る `README.md` だけなので、これは誤検知である。

    照合を指示する文が照合先を名指ししていないときだけ、段落全体を照合先の範囲にする。
    「…`prompt/x.md` と同じです。手元のコードと見比べてください。」は照合先が前の文に
    在るので、文だけを見ると実害のある指示を落とす。

    断りの範囲は段落全体のままにする。断り書きは照合を指示する文とは別の文に
    置かれるのが普通である。
    """
    hits: list[tuple[str, int, str, str]] = []
    for path in paths:
        for para in paragraphs(path.read_text(encoding="utf-8")):
            joined = paragraph_text(para)
            disclaimed = disclaimed_locations(joined)
            seen: set[str] = set()
            for start, sentence in _sentences(joined):
                if not _demands_compare(sentence):
                    continue
                scope, base = (sentence, start) if _names_target(sentence) else (joined, 0)
                for m in LOCATION.finditer(scope):
                    loc = m.group(1)
                    if loc in seen or not not_in_zip(loc) or _is_disclaimed(loc, disclaimed):
                        continue
                    seen.add(loc)
                    lineno, line = paragraph_line(para, base + m.start())
                    hits.append((path.name, lineno, loc, line.strip()))
    return hits


def main(argv: list[str]) -> int:
    args = argv[1:] or ["material/30days-curriculum"]
    targets: list[Path] = []
    for a in args:
        p = Path(a)
        if p.is_dir():
            targets.extend(sorted(p.glob("*.md")))
        elif p.is_file():
            targets.append(p)
        else:
            print(f"❌ 見つかりません: {a}", file=sys.stderr)
            return 2
    if not targets:
        print("❌ 対象ファイルがありません", file=sys.stderr)
        return 2

    findings = find_refs(targets)
    if findings:
        print(f"❌ 配布用 ZIP に無いものとの照合を指示している {len(findings)} 件")
        for name, lineno, loc, line in findings:
            print(f"  {name}:{lineno} [{loc}] {line[:70]}")
        print("  買った人の手元にその照合先はありません。ZIP に入らない旨を添えてください。")
        return 1

    print(f"✅ 照合先 OK（{len(targets)} ファイル）")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
