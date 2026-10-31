#!/usr/bin/env python3
"""写経ループ（Flask 版）: apply_day / verify_day / snapshot_day。

読者の手元を再現する作業ツリー reader-tree（build/reader-tree、独立した git リポジトリ）を Day ごとに進め、
その Day の終わりにアプリが動くかを機械で確かめる。差し込みは flask_snapshots（fence-spec の実装）に任せ、
ここでは同じエンジンを呼ぶだけにする。教材の Markdown が無い Day は、日割り（day-budget.json）から作った
フェンスで代わりに回せる（教材を書く前に、ループそのものを確かめるため）。

コマンド:
  init                          reader-tree を Day0（build-scaffold.sh の出力）で作り、tag day-00-end と bare の写しを作る
  apply N --tree DIR [--source auto|material|budget]
                                Day N のフェンスを DIR に当てる（reader-tree には当てない。作者が直接直すツリーに
                                当て直すと、同じ行が二重に入る）。日割りの kind: migrate の Step がある Day は flask db migrate も実行する
  step N K 説明                 reader-tree の変更を「day NN step K: 説明」で commit する（fence-spec §6 の照合の単位）
  replay N|--all                教材の Day N の Step のブロックを、reader-tree の Step の commit の親に当てて commit と比べる。
                                教材が書いていない変更と、規約に合わない commit も問題にする（Phase 4 の合格条件5）
  verify N                      Day N のツリーを写して、その Day 以下のテスト・空の DB からの flask db upgrade と
                                flask db check・アプリの起動・日割りの checks（DOM の確認ポイント）を見る
  snapshot N                    Day N の終わりの commit と tag day-NN-end。reader-tree なら bare の写しへ送り、progress.json を更新する
  fix-step N K --begin|--finish 過去の Day の Step を直す。--begin でその commit を取り出し、直した後 --finish で
                                commit を書き換え、後続の commit を rebase して retag する
  retag                         「day NN end」の commit に tag を打ち直し、bare の写しと progress.json を合わせる
  validate [--days 1-29]        reader-tree とは別の場所（build/loop-runner/validate）で、日割りだけから
                                apply → verify → snapshot を Day 順に回し、最後のツリーが app/ と一致するかを見る
  prebuild --days 6-30 [--no-verify]
                                reader-tree の Day を日割りだけから先に作る。日割りの Step ごとに1ファイルを当てて
                                「day NN step K: 題」で commit し（migrate の Step は flask db migrate）、verify → snapshot する。
                                Day のコードは日割りで決まっているので、教材を書く前にツリーを作っておけば Day を並行で書ける
  context N                     Day N の書き手が知っておくこと（前の Day の題・概念・Step・ファイルと、Day N の Step と commit の対応）
  free-port                     空いているポートを1つ出す（並行で flask run するときに 5000 を取り合わないため）

Flask の入った python を --python で渡す（reader-tree なら build/reader-tree/.venv/bin/python）。

並行で動かすときの決まり（scratchpad の p4/parallel-protocol.md）:
- reader-tree を変えるコマンド（step・snapshot・fix-step・retag・prebuild）と progress.json の書き込みは、
  build/locks/commit.lock の flock の中で行う。commit-lock.sh が同じファイルを使うので、本体の commit とも直列になる。
- verify は毎回別の作業フォルダ（build/loop-runner/verify/dayNN-XXXX）と空いているポートを使う。
"""

from __future__ import annotations

import argparse
import contextlib
import datetime
import fcntl
import html.parser
import http.cookiejar
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any, Iterator

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "scripts/curriculum-qa"))
import check_day_trees as cdt  # noqa: E402
import flask_snapshots as fs  # noqa: E402

READER = REPO / "build/reader-tree"
BACKUP = REPO / "build/reader-tree.git"
WORK = REPO / "build/loop-runner"
MATERIAL = REPO / "material/30days-curriculum"
PROGRESS = REPO / "material/_meta/progress.json"
GIT_ID = ["-c", "user.name=reader-tree", "-c", "user.email=reader-tree@example.invalid", "-c", "commit.gpgsign=false", "-c", "tag.gpgsign=false"]
PASSWORD = "testpass"
SECRET = "loop-runner-secret"


class LoopError(Exception):
    pass


# 自己テストは本物の書き手の lock と待ち合わないよう、LOOP_LOCK_DIR で別の置き場を使う
LOCK_DIR = Path(os.environ.get("LOOP_LOCK_DIR") or REPO / "build/locks")
LOCK_ENV = "COMMIT_LOCK_HELD"
_held: dict[str, int] = {}


@contextlib.contextmanager
def repo_lock(name: str = "commit", timeout: float = 900) -> Iterator[None]:
    """build/locks/<name>.lock の flock を取る。同じプロセスの中では入れ子にできる。

    commit-lock.sh の中から呼ばれたとき（環境変数 COMMIT_LOCK_HELD が同じファイルを指す）は、親がもう持っているので取らない。
    取らずに flock すると、同じファイルを2回開いた別々の記述子どうしで待ち合い、止まったままになる。"""
    path = LOCK_DIR / f"{name}.lock"
    if _held.get(name) or os.environ.get(LOCK_ENV) == str(path):
        _held[name] = _held.get(name, 0) + 1
        try:
            yield
        finally:
            _held[name] -= 1
        return
    LOCK_DIR.mkdir(parents=True, exist_ok=True)
    with path.open("a") as fh:
        deadline = time.monotonic() + timeout
        while True:
            try:
                fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except BlockingIOError:
                if time.monotonic() > deadline:
                    raise LoopError(f"{path} の lock を {timeout:.0f} 秒待っても取れません（別の書き手が commit 中のまま止まっている）") from None
                time.sleep(0.2)
        _held[name] = 1
        try:
            yield
        finally:
            _held[name] = 0
            fcntl.flock(fh, fcntl.LOCK_UN)


def locked(fn: Any) -> Any:
    """reader-tree と progress.json を変える関数を commit の lock の中で動かす（並行の書き手と直列にする）。"""

    def wrapper(*args: Any, **kwargs: Any) -> Any:
        with repo_lock("commit"):
            return fn(*args, **kwargs)

    wrapper.__name__, wrapper.__doc__ = fn.__name__, fn.__doc__
    return wrapper


def git(tree: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    r = subprocess.run(["git", "-C", str(tree), *GIT_ID, *args], capture_output=True, text=True, timeout=120)
    if check and r.returncode != 0:
        raise LoopError(f"git {' '.join(args)} が rc={r.returncode}: {r.stderr.strip()[-400:]}")
    return r


def tag_name(n: int) -> str:
    return f"day-{n:02d}-end"


def day_entry(plan: fs.Plan, n: int) -> dict[str, Any]:
    for d in plan.budget["days"]:
        if int(d["day"]) == n:
            return d
    raise LoopError(f"day-budget.json に Day {n} がありません")


def flask_env(db_file: Path | None) -> dict[str, str]:
    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "SECRET_KEY": SECRET, "FLASK_APP": "app"}
    env.pop("DATABASE_URL", None)
    if db_file is not None:
        env["DATABASE_URL"] = f"sqlite:///{db_file}"
    return env


def flask(python: str, tree: Path, env: dict[str, str], *args: str, timeout: int = 300) -> subprocess.CompletedProcess[str]:
    return subprocess.run([python, "-m", "flask", "--app", "app", *args], cwd=tree, env=env, capture_output=True, text=True, timeout=timeout)


# ---------------------------------------------------------------- apply_day


def day_fences(plan: fs.Plan, n: int, source: str, material: Path = MATERIAL) -> tuple[list[fs.Fence], str]:
    """Day N のフェンスと、その出どころ（教材のファイル名か「日割り」）。"""
    found = sorted(material.glob(f"day{n:02d}_*.md")) if material.is_dir() else []
    if len(found) > 1:
        raise LoopError(f"Day {n} の教材が2本以上あります: {[p.name for p in found]}")
    if source in ("auto", "material") and found:
        return fs.parse_fences(found[0].read_text(encoding="utf-8"), found[0].name), found[0].name
    if source == "material":
        raise LoopError(f"Day {n} の教材（{material}/day{n:02d}_*.md）がありません")
    md, _ = fs.generate_day(plan, n) if plan.day_paths(n) else ("", {})
    return fs.parse_fences(md, f"day{n:02d}（日割り）"), "日割り"


def has_migrate(plan: fs.Plan, n: int) -> bool:
    return any(s.get("kind") == "migrate" for s in day_entry(plan, n).get("steps", []))


def apply_day(plan: fs.Plan, n: int, tree: Path, python: str, source: str = "auto") -> dict[str, Any]:
    if tree.resolve() == READER.resolve():
        raise LoopError("reader-tree には apply しません。reader-tree は作者がコードを直して step で commit し、教材との一致は replay で見ます（fence-spec §6）")
    fences, label = day_fences(plan, n, source)
    changed = fs.apply_fences(tree, fences)
    result: dict[str, Any] = {"day": n, "source": label, "fences": len(fences), "changed": changed}
    if has_migrate(plan, n):
        result["migration"] = run_migrate(n, tree, python)
    return result


def run_migrate(n: int, tree: Path, python: str) -> str:
    """読者が打つ flask db init・migrate を実行する。版の id は作者のツリーでだけ dayNN に固定する（fence-spec §8）。"""
    with tempfile.TemporaryDirectory() as d:
        env = flask_env(Path(d) / "migrate.db")
        if not (tree / "migrations").exists():
            r = flask(python, tree, env, "db", "init")
            if r.returncode != 0:
                raise LoopError(f"Day {n}: flask db init が rc={r.returncode}: {r.stderr.strip()[-600:]}")
        r = flask(python, tree, env, "db", "upgrade")
        if r.returncode != 0:
            raise LoopError(f"Day {n}: 前の版までの flask db upgrade が rc={r.returncode}: {r.stderr.strip()[-600:]}")
        r = flask(python, tree, env, "db", "migrate", "-m", f"day {n:02d}", "--rev-id", f"day{n:02d}")
        if r.returncode != 0:
            raise LoopError(f"Day {n}: flask db migrate が rc={r.returncode}: {r.stderr.strip()[-600:]}")
    made = sorted((tree / "migrations/versions").glob(f"day{n:02d}_*.py"))
    if not made:
        raise LoopError(f"Day {n}: kind: migrate の Day なのに flask db migrate が版を作りませんでした（スキーマが変わっていない）")
    return str(made[0].relative_to(tree))


# ---------------------------------------------------------------- verify_day


class _Node:
    def __init__(self, tag: str, attrs: dict[str, str], parent: "_Node | None") -> None:
        self.tag, self.attrs, self.parent = tag, attrs, parent
        self.children: list[_Node] = []
        self.text: list[str] = []

    def all_text(self) -> str:
        parts = list(self.text)
        for c in self.children:
            parts.append(c.all_text())
        return " ".join(" ".join(parts).split())


VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}


class _Tree(html.parser.HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.root = _Node("#root", {}, None)
        self.cur = self.root
        self.nodes: list[_Node] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        node = _Node(tag, {k: v or "" for k, v in attrs}, self.cur)
        self.cur.children.append(node)
        self.nodes.append(node)
        if tag not in VOID:
            self.cur = node

    def handle_endtag(self, tag: str) -> None:
        n: _Node | None = self.cur
        while n is not None and n.tag != tag:
            n = n.parent
        if n is not None and n.parent is not None:
            self.cur = n.parent

    def handle_data(self, data: str) -> None:
        self.cur.text.append(data)


_SIMPLE = re.compile(r"^(?P<tag>[a-z0-9]+)?(?P<rest>(?:[.#][\w-]+|\[[\w-]+(?:=[^\]]*)?\])*)$")


def _match_simple(node: _Node, sel: str) -> bool:
    m = _SIMPLE.match(sel)
    if not m:
        raise LoopError(f"checks の css が読めません: {sel!r}（tag・.class・#id・[attr=値] とその子孫の並びだけ）")
    if m.group("tag") and node.tag != m.group("tag"):
        return False
    for part in re.findall(r"[.#][\w-]+|\[[^\]]+\]", m.group("rest")):
        if part[0] == "." and part[1:] not in node.attrs.get("class", "").split():
            return False
        if part[0] == "#" and node.attrs.get("id") != part[1:]:
            return False
        if part[0] == "[":
            k, _, v = part[1:-1].partition("=")
            if k not in node.attrs or (v and node.attrs[k] != v.strip("'\"")):
                return False
    return True


def select(root: _Tree, css: str) -> list[_Node]:
    """子孫の並び（空白区切り）だけの小さな CSS セレクタ。"""
    parts = css.split()
    out = []
    for node in root.nodes:
        if not _match_simple(node, parts[-1]):
            continue
        anc, k = node.parent, len(parts) - 2
        while anc is not None and k >= 0:
            if _match_simple(anc, parts[k]):
                k -= 1
            anc = anc.parent
        if k < 0:
            out.append(node)
    return out


def dom_check(body: str, items: list[dict[str, Any]]) -> list[str]:
    tree = _Tree()
    tree.feed(body)
    problems = []
    for it in items:
        found = select(tree, it["css"])
        if "text" in it:
            found = [x for x in found if it["text"] in x.all_text()]
        want = it.get("count")
        if want is None and not found:
            problems.append(f"{it['css']}{'（' + it['text'] + '）' if 'text' in it else ''} がありません")
        elif want is not None and len(found) != want:
            problems.append(f"{it['css']}{'（' + it['text'] + '）' if 'text' in it else ''} が {len(found)} 個（期待 {want}）")
    return problems


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def start_flask(python: str, work: Path, env: dict[str, str], log_path: Path, tries: int = 5) -> tuple[subprocess.Popen[bytes], int, Any]:
    """空いているポートで flask run を起動し、受け付けるまで待つ。

    free_port で選んでから flask が bind するまでの間に、別の書き手の flask が同じ番号を取ることがある。
    loop-runner どうしは port の lock で選ぶところから受け付けるまでを直列にし、外のプロセスと重なったとき
    （ログに Address already in use）は別の番号で起動し直す。"""
    for attempt in range(tries):
        with repo_lock("port", timeout=300):
            port = free_port()
            log = log_path.open("w", encoding="utf-8")
            proc = subprocess.Popen(
                [python, "-m", "flask", "--app", "app", "run", "--debug", "--no-reload", "--port", str(port)],
                cwd=work, env=env, stdout=log, stderr=subprocess.STDOUT,
            )
            for _ in range(150):
                if proc.poll() is not None:
                    break
                try:
                    with socket.create_connection(("127.0.0.1", port), timeout=0.5):
                        break
                except OSError:
                    time.sleep(0.2)
            # つながった相手が別のプロセスで、この flask は bind に失敗して終わる途中、という場合を見分ける
            time.sleep(0.3)
        if proc.poll() is None:
            return proc, port, log
        log.flush()
        if "Address already in use" in log_path.read_text(encoding="utf-8") and attempt + 1 < tries:
            log.close()
            continue
        return proc, port, log
    raise LoopError("flask run の起動を繰り返しても空いているポートが取れません")


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args: Any, **kwargs: Any) -> None:
        return None


class Client:
    def __init__(self, base: str) -> None:
        self.base = base
        self.jar = http.cookiejar.CookieJar()
        self.opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self.jar), _NoRedirect)

    def request(self, path: str, data: dict[str, str] | None = None, follow: bool = True) -> tuple[int, str, str]:
        url = urllib.parse.urljoin(self.base, path)
        for _ in range(6):
            body = urllib.parse.urlencode(data).encode() if data is not None else None
            try:
                with self.opener.open(urllib.request.Request(url, data=body), timeout=20) as r:
                    return r.status, r.read().decode("utf-8", "replace"), url
            except urllib.error.HTTPError as e:
                if e.code in (301, 302, 303, 307, 308) and follow:
                    url = urllib.parse.urljoin(url, e.headers.get("Location", "/"))
                    data = None
                    continue
                return e.code, e.read().decode("utf-8", "replace"), url
        raise LoopError(f"{path}: リダイレクトが続きます")

    def login(self, email: str) -> None:
        status, body, _ = self.request("/login")
        m = re.search(r'name="csrf_token"[^>]*value="([^"]+)"', body) or re.search(r'value="([^"]+)"[^>]*name="csrf_token"', body)
        form = {"email": email, "password": PASSWORD}
        if m:
            form["csrf_token"] = m.group(1)
        status, body, url = self.request("/login", form)
        if urllib.parse.urlparse(url).path == "/login":
            raise LoopError(f"{email} でログインできません（status {status}）")


def expected_tables(tree: Path) -> set[str]:
    out: set[str] = set()
    for f in sorted((tree / "app/models").glob("*.py")):
        src = f.read_text(encoding="utf-8")
        out |= set(re.findall(r'__tablename__\s*=\s*["\'](\w+)', src))
        out |= set(re.findall(r'db\.Table\(\s*["\'](\w+)', src))
    return out


SEED = cdt.DATA + r'''
import json, sys
import app as pkg

application = pkg.create_app()
problems = []
with application.app_context():
    ids, users = make_data(pkg.db, lambda where, err: problems.append(f"{where}: {err}"))
print("SEED " + json.dumps({"ids": ids, "users": users, "problems": problems}))
'''


def verify_day(plan: fs.Plan, n: int, tree: Path, python: str, out: Path | None = None) -> list[str]:
    """Day N のツリーを確かめ、問題の一覧を返す（空なら緑）。"""
    if out is None:
        # 並行で verify しても作業フォルダ・DB・instance・サーバーのログが重ならないよう、毎回別のフォルダにする
        (WORK / "verify").mkdir(parents=True, exist_ok=True)
        work = Path(tempfile.mkdtemp(prefix=f"day{n:02d}-", dir=WORK / "verify"))
        work.rmdir()
    else:
        work = out
    if work.exists():
        shutil.rmtree(work)
    print(f"    作業フォルダ: {work}")
    shutil.copytree(tree, work, ignore=shutil.ignore_patterns(".git", ".venv", "instance", "__pycache__", "*.pyc", "*.db"))
    # テストは読者に配らない（scaffold-manifest で除外）。作者の検証のときだけ横に置く
    shutil.copytree(REPO / "tests", work / "tests", ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copy2(REPO / "pytest.ini", work / "pytest.ini")
    plugin = work.parent / f"{work.name}-plugin"
    plugin.mkdir(parents=True, exist_ok=True)
    (plugin / "day_tree_filter.py").write_text(cdt.DAYFILTER, encoding="utf-8")
    migrate_days = [int(d["day"]) for d in plan.budget["days"] if any(s.get("kind") == "migrate" for s in d.get("steps", []))]
    first_migrate = min(migrate_days) if migrate_days else 0
    has_tests = any(d <= n for d in cdt.tested_days(REPO))
    problems, tail = cdt.run_day(work, n, python, plugin, n >= first_migrate, has_tests)
    problems = [f"巡回・pytest: {p}" for p in problems]
    print(f"    pytest（Day {n} 以下のマーカー）: {tail}")

    db_file: Path | None = None
    upgraded = False
    if (work / "migrations").is_dir():
        db_file = work / "verify.db"
        r = flask(python, work, flask_env(db_file), "db", "upgrade")
        if r.returncode != 0:
            problems.append(f"空の DB からの flask db upgrade が rc={r.returncode}: {r.stderr.strip()[-300:]}")
        else:
            import sqlite3  # noqa: PLC0415

            with sqlite3.connect(db_file) as con:
                have = {row[0] for row in con.execute("select name from sqlite_master where type='table'")}
            upgraded = True
            missing = sorted(expected_tables(work) - have)
            if missing:
                problems.append(f"flask db upgrade の後に表 {missing} がありません（migration が足りない）")
            print(f"    flask db upgrade（空の DB）: rc=0、表 {len(have - {'alembic_version'})} 個")
            # 表の名前だけでは、列の型や nullable の食い違い（モデルと migration のずれ）を見落とす
            r = flask(python, work, flask_env(db_file), "db", "check")
            if r.returncode != 0:
                detail = (r.stdout + r.stderr).strip().splitlines()
                problems.append(f"flask db check がモデルと migration のずれを出しました: {' / '.join(detail[-3:])[-300:]}")
            else:
                print("    flask db check: モデルと migration にずれなし")
    elif n >= first_migrate:
        problems.append(f"Day {n} は flask db migrate の Day {first_migrate} 以降なのに migrations/ がありません")
    else:
        print(f"    flask db upgrade: Day {first_migrate} から（この Day はまだ migrations が無い）")

    ids: dict[str, int] = {}
    # 巡回や pytest が落ちていても、起動して確認ポイントを見る（どこまで動くかを一度に出すため）
    if upgraded and db_file is not None:
        r = subprocess.run([python, "-c", SEED], cwd=work, env=flask_env(db_file), capture_output=True, text=True, timeout=120)
        line = next((x for x in r.stdout.splitlines() if x.startswith("SEED ")), None)
        if r.returncode != 0 or line is None:
            problems.append(f"確認用のデータを入れられません: {r.stderr.strip()[-300:]}")
        else:
            seeded = json.loads(line[5:])
            ids = seeded["ids"]
            problems += [f"確認用のデータ: {p}" for p in seeded["problems"]]
    problems += run_app_checks(day_entry(plan, n).get("checks", []), work, python, db_file, ids)
    if out is None and not problems:
        shutil.rmtree(work, ignore_errors=True)
        shutil.rmtree(plugin, ignore_errors=True)
        (work.parent / f"{work.name}-server.log").unlink(missing_ok=True)
    elif problems:
        print(f"    調べるときの作業フォルダ（消していません）: {work}")
    return problems


@contextlib.contextmanager
def verify_source(n: int, tree: Path, worktree: bool) -> Iterator[tuple[Path, str]]:
    """verify N が見るツリー。tag day-NN-end があり、作業ツリーがその tag と違えば tag の中身を取り出して見る。

    reader-tree の作業ツリーは prebuild の後 day-30-end にある。作業ツリーのまま verify N をすると、Day N の pytest と
    確認ポイントを Day 30 のコードに当てることになり、Day N のツリーが壊れていても通る。"""
    tags = _day_tags(tree) if (tree / ".git").exists() else {}
    if worktree or n not in tags:
        yield tree, "作業ツリー" + ("" if worktree else f"（{tag_name(n)} がまだ無い）")
        return
    at_tag = git(tree, "rev-parse", "HEAD").stdout.strip() == git(tree, "rev-parse", f"{tag_name(n)}^{{commit}}").stdout.strip()
    if at_tag and not git(tree, "status", "--porcelain").stdout.strip():
        yield tree, f"作業ツリー（= {tag_name(n)}）"
        return
    (WORK / "verify").mkdir(parents=True, exist_ok=True)
    src = Path(tempfile.mkdtemp(prefix=f"src-day{n:02d}-", dir=WORK / "verify"))
    try:
        archive = subprocess.run(["git", "-C", str(tree), "archive", "--format=tar", tag_name(n)], capture_output=True, check=True, timeout=120)
        subprocess.run(["tar", "-x", "-C", str(src)], input=archive.stdout, check=True, timeout=120)
        yield src, f"{tag_name(n)} を取り出したもの（作業ツリーは別の commit）"
    finally:
        shutil.rmtree(src, ignore_errors=True)


def run_app_checks(checks: list[dict[str, Any]], work: Path, python: str, db_file: Path | None, ids: dict[str, int]) -> list[str]:
    """アプリを flask run で起動し、checks（その Day の確認ポイント）を HTTP と DOM で見る。"""
    log_path = work.parent / f"{work.name}-server.log"
    proc, port, log = start_flask(python, work, flask_env(db_file), log_path)
    problems: list[str] = []
    base = f"http://127.0.0.1:{port}"
    try:
        if proc.poll() is not None:
            log.flush()
            tail = log_path.read_text(encoding="utf-8").strip().splitlines()[-3:]
            return [f"flask run が起動しません（rc={proc.returncode}）: {tail}"]
        print(f"    flask run: {base} で起動")
        clients: dict[str, Client] = {}
        for c in checks:
            who = c.get("as", "anonymous")
            path = c["path"]
            for k, v in ids.items():
                path = path.replace(f"<{k}>", str(v))
            if "<" in path:
                problems.append(f"{who} {c['path']}: id を埋められません（データが無い）")
                continue
            try:
                if who not in clients:
                    clients[who] = Client(base)
                    if who != "anonymous":
                        clients[who].login(f"{who}@example.com")
                status, body, url = clients[who].request(path)
            except LoopError as e:
                problems.append(f"{who} GET {path}: {e}")
                continue
            want = c.get("status", 200)
            if status != want:
                problems.append(f"{who} GET {path}: status {status}（期待 {want}）")
                continue
            got = dom_check(body, c.get("dom", []))
            problems += [f"{who} GET {path}: {p}" for p in got]
            print(f"    {'✅' if not got else '❌'} {who} GET {path} → {status}（DOM {len(c.get('dom', [])) - len(got)}/{len(c.get('dom', []))}）")
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()
        log.close()
    return problems


# ---------------------------------------------------------------- snapshot_day と reader-tree


def _day_tags(tree: Path) -> dict[int, str]:
    out: dict[int, str] = {}
    for line in git(tree, "tag", "--list", "day-*-end").stdout.split():
        m = re.fullmatch(r"day-(\d{2})-end", line)
        if m:
            out[int(m.group(1))] = line
    return out


@locked
def step_commit(n: int, k: str, what: str, tree: Path) -> str:
    """作者が reader-tree で直したコードを、Step の commit にする（照合の単位。fence-spec §6）。"""
    tags = _day_tags(tree)
    if n in tags or any(d > n for d in tags):
        raise LoopError(f"Day {n} は snapshot 済みです。過去の Step を直すときは fix-step {n} {k} --begin を使います")
    if n - 1 not in tags or git(tree, "merge-base", "--is-ancestor", tag_name(n - 1), "HEAD", check=False).returncode != 0:
        raise LoopError(f"{tag_name(n - 1)} が HEAD の祖先にありません（前の Day を snapshot してから Step を commit します）")
    if not re.fullmatch(r"[\d.]+", k):
        raise LoopError(f"Step の番号が読めません: {k!r}（教材の見出し「## Step {k}: …」の番号）")
    subject = fs.step_subject(n, k, what)
    if any(fs.STEP_SUBJECT.match(x) and fs.STEP_SUBJECT.match(x).group(2) == k for x in git(tree, "log", "--format=%s", f"{tag_name(n - 1)}..HEAD").stdout.splitlines()):  # type: ignore[union-attr]
        raise LoopError(f"Day {n} の Step {k} の commit は既にあります。同じ Step を2本にすると照合先が決まりません")
    git(tree, "add", "-A")
    if not git(tree, "diff", "--cached", "--name-only").stdout.strip():
        raise LoopError("commit する変更がありません")
    git(tree, "commit", "-q", "-m", subject)
    return git(tree, "rev-parse", "HEAD").stdout.strip()


@locked
def snapshot_day(n: int, tree: Path, backup: bool = True) -> str:
    tags = _day_tags(tree)
    if n in tags:
        raise LoopError(f"tag {tag_name(n)} は既にあります。過去の Day を直すときは fix-step と retag を使います（fence-spec §6）")
    later = sorted(d for d in tags if d > n)
    if later:
        raise LoopError(f"後の Day の tag（{tag_name(later[0])}）があります。HEAD が Day {n} の終わりでないので snapshot しません")
    if n > 0 and (n - 1 not in tags or git(tree, "merge-base", "--is-ancestor", tag_name(n - 1), "HEAD", check=False).returncode != 0):
        raise LoopError(f"{tag_name(n - 1)} が HEAD の祖先にありません")
    git(tree, "add", "-A")
    git(tree, "commit", "--allow-empty", "-q", "-m", f"day {n:02d} end")
    head = git(tree, "rev-parse", "HEAD").stdout.strip()
    git(tree, "tag", tag_name(n))
    if backup and tree.resolve() == READER.resolve():
        record_progress(n, head)
        push_backup(tree)
    return head


@locked
def retag(tree: Path, backup: bool = True) -> list[str]:
    """main の first-parent の「day NN end」の commit に tag を打ち直す。rebase の後に古い commit を指す tag を残さないため。"""
    want: dict[int, str] = {}
    for line in git(tree, "log", "--first-parent", "--format=%H%x00%s", "main").stdout.splitlines():
        sha, subject = line.split("\0", 1)
        m = fs.END_SUBJECT.match(subject)
        if not m:
            continue
        n = int(m.group(1))
        if n in want:
            raise LoopError(f"main に Day {n} の終わりの commit が2本あります（{want[n][:10]} と {sha[:10]}）")
        want[n] = sha
    moved: list[str] = []
    for n, sha in sorted(want.items()):
        t = tag_name(n)
        cur = git(tree, "rev-parse", "-q", "--verify", f"refs/tags/{t}^{{commit}}", check=False).stdout.strip()
        if cur != sha:
            git(tree, "tag", "-f", t, sha)
            moved.append(t)
    stale = [t for d, t in _day_tags(tree).items() if d not in want]
    if stale:
        raise LoopError(f"main に「day NN end」の commit が無い tag があります: {stale}（消すかどうかは人が決めます）")
    if backup and tree.resolve() == READER.resolve():
        for t in moved:
            record_progress(int(t[4:6]), want[int(t[4:6])])
        push_backup(tree, retagged=moved)
    return moved


FIX_STATE = "loop-runner-fix.json"


@locked
def fix_step(n: int, k: str, tree: Path, phase: str) -> str:
    """過去の Step の commit を1本のまま直す。直した commit を足すのではなく書き換えるのは、古い版の commit が
    照合先の範囲に残ると、直す前の教材がそのまま通ってしまうため（fence-spec §6）。"""
    state_file = tree / ".git" / FIX_STATE
    if phase == "begin":
        if git(tree, "status", "--porcelain").stdout.strip():
            raise LoopError("reader-tree に commit していない変更があります")
        if state_file.exists():
            raise LoopError(f"直している途中の Step があります（{state_file}）。--finish で終えます")
        rng = f"{tag_name(n - 1)}..{tag_name(n)}"
        hits = [x.split("\0", 1)[0] for x in git(tree, "log", "--first-parent", "--format=%H%x00%s", rng).stdout.splitlines() if x.split("\0", 1)[1].startswith(f"day {n:02d} step {k}:")]
        if len(hits) != 1:
            raise LoopError(f"{rng} に「day {n:02d} step {k}:」の commit が {len(hits)} 本あります（1本のときだけ直せます）")
        main = git(tree, "rev-parse", "main").stdout.strip()
        state_file.write_text(json.dumps({"day": n, "step": k, "commit": hits[0], "main": main}), encoding="utf-8")
        git(tree, "checkout", "-q", "--detach", hits[0])
        return hits[0]
    if not state_file.exists():
        raise LoopError("fix-step --begin をしていません")
    st = json.loads(state_file.read_text(encoding="utf-8"))
    git(tree, "add", "-A")
    git(tree, "commit", "-q", "--amend", "--no-edit")
    fixed = git(tree, "rev-parse", "HEAD").stdout.strip()
    r = git(tree, "rebase", "-q", "--onto", fixed, st["commit"], "main", check=False)
    state_file.unlink()
    if r.returncode != 0:
        raise LoopError(
            "後続の commit の rebase が衝突しました。reader-tree で衝突を直して `git -C build/reader-tree add -A && "
            "git -C build/reader-tree rebase --continue` を終えてから、loop_runner.py retag を実行します: " + r.stderr.strip()[-300:]
        )
    retag(tree)
    return fixed


@locked
def push_backup(tree: Path, retagged: list[str] | None = None) -> None:
    """bare の写し（build/reader-tree.git）へ送る。fix-step の rebase の後は main が早送りにならないので、
    写しが前回送った位置のままのときだけ上書きする（--force-with-lease）。打ち直した tag は名指しで上書きする。"""
    if not BACKUP.exists():
        raise LoopError(f"{BACKUP} がありません（init で作ります）")
    git(tree, "push", "-q", "--force-with-lease", "backup", "main")
    for t in retagged or []:
        git(tree, "push", "-q", "backup", f"+refs/tags/{t}:refs/tags/{t}")
    git(tree, "push", "-q", "backup", "--tags")


@locked
def record_progress(n: int, head: str) -> None:
    data = json.loads(PROGRESS.read_text(encoding="utf-8"))
    days = data.setdefault("reader_tree", {}).setdefault("days", {})
    days[f"{n:02d}"] = {
        "tag": tag_name(n),
        "reader_commit": head,
        "material_commit": days.get(f"{n:02d}", {}).get("material_commit"),
        "at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
    }
    data["reader_tree"]["last_tag"] = tag_name(max(int(k) for k in days))
    PROGRESS.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def replay(n: int, tree: Path, material: Path = MATERIAL) -> list[str]:
    """教材の Day N を reader-tree の Step の commit に当てて比べ、問題の一覧を返す（fence-spec §6）。"""
    found = sorted(material.glob(f"day{n:02d}_*.md")) if material.is_dir() else []
    if len(found) != 1:
        return [f"Day {n} の教材が {len(found)} 本です（1本のときだけ照合します）"]
    verdicts, problems = fs.judge_material(found[0].read_text(encoding="utf-8"), n, fs.ReaderTree(tree), found[0].name, complete=True)
    return [f"{found[0].name}:{v.start} Step {v.step} {v.target}: {v.why}" for v in verdicts if not v.ok] + problems


def replay_appendix(tree: Path, material: Path = MATERIAL) -> list[str]:
    """付録のブロックを、注記の Day の終わり（day-NN-end）と比べる（fence-spec §6 の付録）。過去の Day を fix-step で直すと
    tag が動くので、直す前の版を写した付録はここで落ちる。"""
    out: list[str] = []
    for f in sorted(material.glob("appendix_*.md")) if material.is_dir() else []:
        verdicts = fs.judge_appendix(f.read_text(encoding="utf-8"), fs.ReaderTree(tree), f.name)
        out += [f"{f.name}:{v.start} {v.target}: {v.why}" for v in verdicts if not v.ok]
    return out


def init_reader_tree() -> int:
    import scaffold_manifest  # noqa: PLC0415

    if (READER / ".git").exists() or BACKUP.exists():
        raise LoopError(f"{READER} か {BACKUP} が既にあります。作り直すときは、中身を確かめてから手で片付けます（消してよいかは人が決める）")
    rc = scaffold_manifest.build(REPO, READER)
    if rc != 0:
        raise LoopError(f"build-scaffold が rc={rc}")
    git(READER, "init", "-q", "-b", "main")
    git(READER, "add", "-A")
    git(READER, "commit", "-q", "-m", "day 00: scaffold（scripts/build-scaffold.sh の出力）")
    git(READER, "tag", tag_name(0))
    subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(BACKUP)], check=True, capture_output=True, text=True)
    git(READER, "remote", "add", "backup", str(BACKUP))
    push_backup(READER)
    head = git(READER, "rev-parse", "HEAD").stdout.strip()
    record_progress(0, head)
    print(f"✅ reader-tree を作りました: {READER}（{tag_name(0)} = {head[:12]}）、bare の写し {BACKUP}")
    return 0


# ---------------------------------------------------------------- validate


def validate(plan: fs.Plan, python: str, days: list[int], out: Path) -> int:
    """Day1 から days の最後まで当て、days に入る Day だけ verify する（ツリーは Day0 から積むしかないため）。"""
    if out.exists():
        shutil.rmtree(out)
    fs.build_day0(REPO, out)
    git(out, "init", "-q", "-b", "main")
    git(out, "add", "-A")
    git(out, "commit", "-q", "-m", "day 00")
    git(out, "tag", tag_name(0))
    total = 0
    for n in range(1, days[-1] + 1):
        res = apply_day(plan, n, out, python, source="budget")
        drift = [p for p in plan.owner if plan.text(p, n) != ((out / p).read_text(encoding="utf-8") if (out / p).is_file() else None)]
        print(f"Day {n:02d}: フェンス {res['fences']} 本（{res['source']}）・変えたファイル {len(res['changed'])}" + (f"・{res['migration']}" if "migration" in res else ""))
        problems = [f"Day {n} のツリーと違う: {p}" for p in drift]
        if plan.day_paths(n) and n in days:
            problems += verify_day(plan, n, out, python)
        snapshot_day(n, out, backup=False)
        total += len(problems)
        for p in problems:
            print(f"    ❌ FATAL [loop] Day {n}: {p}")
        print(f"  {'✅' if not problems else '❌'} Day {n:02d}: 問題 {len(problems)} 件")
    if days and days[-1] == plan.coding_days()[-1]:
        diff = [p for p in sorted(plan.owner) if (out / p).read_bytes() != plan.final_text(p).encode("utf-8")]
        for p in diff:
            print(f"    ❌ FATAL [loop] 最後のツリーが作業ツリーと違う: {p}")
        total += len(diff)
    if total:
        print(f"❌ loop-runner validate: FATAL {total} 件")
        return 1
    tail = "、最後のツリーが app/ と一致しました" if days[-1] == plan.coding_days()[-1] else "（最後の Day まで回していないので app/ との一致は見ていません）"
    print(f"✅ loop-runner validate: Day {days[0]}〜{days[-1]} を日割りだけで apply・verify・snapshot しました{tail}")
    return 0


# ---------------------------------------------------------------- prebuild（並行で書くための先回り）

# 日割りの Step のうち、ファイルを変えない Step の題の書き出し（ブラウザで見る・flask shell で試す）
NO_FILE_PREFIX = ("flask run で画面を開いて確かめる", "flask shell")


def step_plan(plan: fs.Plan, n: int) -> list[tuple[str, str, str | None]]:
    """Day N の日割りの Step のうち commit になるもの: (Step の番号, 題, 当てるファイル)。

    ファイルの Step と日割りの files は同じ順に1対1で並ぶ（Day6〜29 で確かめた）。migrate の Step はファイルが None。
    数が合わない Day は、どの Step にどのファイルを当てるかが決まらないのでエラーにする。"""
    d = day_entry(plan, n)
    files = [f["path"] for f in d["files"]]
    if not files:
        # 写経の無い Day（Day30 など）は Step の commit を作らず day-NN-end だけ打つ（fence-spec §9）
        return []
    out: list[tuple[str, str, str | None]] = []
    i = 0
    for k, s in enumerate(d.get("steps", []), 1):
        kind = s.get("kind")
        if kind == "migrate":
            out.append((str(k), s["title"], None))
        elif kind or s["title"].startswith(NO_FILE_PREFIX):
            continue
        else:
            if i >= len(files):
                raise LoopError(f"Day {n} の Step {k}（{s['title']}）に当てるファイルが日割りの files に残っていません")
            out.append((str(k), s["title"], files[i]))
            i += 1
    if i != len(files):
        raise LoopError(f"Day {n}: ファイルの Step が {i} 個なのに日割りの files が {len(files)} 本あります（Step とファイルの対応が決まりません）")
    return out


def prebuild_day(plan: fs.Plan, n: int, python: str, tree: Path, verify: bool = True) -> list[str]:
    """reader-tree の Day N を日割りだけから作る（Step ごとの commit → verify → snapshot）。問題の一覧を返す。"""
    tags = _day_tags(tree)
    if n in tags:
        raise LoopError(f"{tag_name(n)} は既にあります")
    if git(tree, "status", "--porcelain").stdout.strip():
        raise LoopError("reader-tree に commit していない変更があります")
    head = git(tree, "rev-parse", "HEAD").stdout.strip()
    if n - 1 not in tags or git(tree, "rev-parse", f"{tag_name(n - 1)}^{{commit}}").stdout.strip() != head:
        raise LoopError(f"HEAD が {tag_name(n - 1)} ではありません（prebuild は前の Day の終わりから始めます）")
    for k, title, path in step_plan(plan, n):
        if path is None:
            made = run_migrate(n, tree, python)
            print(f"  Day {n:02d} step {k}: {made}")
        else:
            md = fs.render_fence(path, fs.generate_file(plan, path, n))
            fs.apply_fences(tree, fs.parse_fences(md, f"day{n:02d}（日割り）"))
            got = (tree / path).read_text(encoding="utf-8") if (tree / path).is_file() else None
            if got != plan.text(path, n):
                raise LoopError(f"Day {n} の Step {k}: {path} を当てた結果が Day {n} のツリーと違います")
            print(f"  Day {n:02d} step {k}: {path}")
        step_commit(n, k, title, tree)
    problems = verify_day(plan, n, tree, python) if verify and plan.day_paths(n) else []
    if problems:
        return problems
    head = snapshot_day(n, tree)
    print(f"  ✅ {tag_name(n)} = {head[:12]}")
    return []


def context(plan: fs.Plan, n: int, tree: Path) -> str:
    """Day N の書き手が知っておくこと: 前の Day の題・概念・Step・ファイル（本文がまだ無くても日割りから分かる）と、
    Day N の Step と reader-tree の commit の対応。"""
    names = plan.budget.get("concepts", {})
    out = [f"# Day {n} の前に教えてあること（日割りから。前の Day の本文がまだ無くても、これを前提に書く）"]
    for d in plan.budget["days"]:
        m = int(d["day"])
        if m >= n:
            continue
        out.append(f"\n## Day {m}: {d['title']}")
        for c in d.get("concepts", []):
            out.append(f"- 概念 {c}: {names.get(c, {}).get('name', '?')}")
        for k, s in enumerate(d.get("steps", []), 1):
            out.append(f"- Step {k}: {s['title']}")
        for f in d.get("files", []):
            out.append(f"- ファイル {f['path']}（{f.get('anchor') or f.get('mode')}）")
    me = day_entry(plan, n)
    out.append(f"\n# Day {n}: {me['title']}")
    for c in me.get("concepts", []):
        out.append(f"- 今日の概念 {c}: {names.get(c, {}).get('name', '?')}")
    commits: dict[str, str] = {}
    if n - 1 in _day_tags(tree) and n in _day_tags(tree):
        for line in git(tree, "log", "--reverse", "--format=%h %s", f"{tag_name(n - 1)}..{tag_name(n)}").stdout.splitlines():
            m2 = fs.STEP_SUBJECT.match(line.split(" ", 1)[1])
            if m2:
                commits[m2.group(2)] = line.split(" ", 1)[0]
    for k, s in enumerate(me.get("steps", []), 1):
        key = str(k)
        if key in commits:
            changed = git(tree, "diff-tree", "--no-commit-id", "--name-only", "-r", commits[key]).stdout.split()
            shown = ", ".join(changed[:3]) + (f" ほか {len(changed) - 3} 本" if len(changed) > 3 else "")
            where = f"commit {commits[key]}（{shown}）"
        else:
            where = "commit なし（ファイルを変えない Step）"
        out.append(f"- Step {k}: {s['title']} → {where}")
    return "\n".join(out)


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--python", default=sys.executable, help="Flask の入った python")
    ap.add_argument("--tree", default=str(READER))
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("init")
    a = sub.add_parser("apply")
    a.add_argument("day", type=int)
    a.add_argument("--source", choices=("auto", "material", "budget"), default="auto")
    v = sub.add_parser("verify")
    v.add_argument("day", type=int)
    v.add_argument("--worktree", action="store_true", help="tag day-NN-end ではなく作業ツリーをそのまま見る（fix-step の途中など）")
    s = sub.add_parser("snapshot")
    s.add_argument("day", type=int)
    st = sub.add_parser("step")
    st.add_argument("day", type=int)
    st.add_argument("step")
    st.add_argument("what")
    rp = sub.add_parser("replay")
    rp.add_argument("day", type=int, nargs="?")
    rp.add_argument("--all", action="store_true", help="教材のある Day を全部")
    fx = sub.add_parser("fix-step")
    fx.add_argument("day", type=int)
    fx.add_argument("step")
    g = fx.add_mutually_exclusive_group(required=True)
    g.add_argument("--begin", action="store_true")
    g.add_argument("--finish", action="store_true")
    sub.add_parser("retag")
    va = sub.add_parser("validate")
    va.add_argument("--days")
    va.add_argument("--out", default=str(WORK / "validate"))
    pb = sub.add_parser("prebuild")
    pb.add_argument("--days", required=True, help="作る Day の範囲（例 6-30）")
    pb.add_argument("--no-verify", action="store_true")
    sub.add_parser("free-port")
    cx = sub.add_parser("context")
    cx.add_argument("day", type=int)
    args = ap.parse_args(argv[1:])
    # サブプロセスは Day のツリーを cwd にして動かすので、相対パスの python は絶対パスにしておく
    if os.sep in args.python:
        args.python = str(Path(args.python).absolute())
    tree = Path(args.tree)
    try:
        if args.cmd == "init":
            return init_reader_tree()
        if args.cmd == "step":
            head = step_commit(args.day, args.step, args.what, tree)
            print(f"✅ {fs.step_subject(args.day, args.step, args.what)} = {head[:12]}")
            return 0
        if args.cmd == "replay":
            days = sorted({int(m.group(1)) for f in MATERIAL.glob("day*_*.md") if (m := re.match(r"day(\d{2})_", f.name))}) if args.all else [args.day]
            if None in days:
                raise LoopError("replay には Day の番号か --all を渡します")
            total = 0
            for n in days:
                problems = replay(n, tree)
                total += len(problems)
                for p in problems:
                    print(f"    ❌ FATAL [replay] Day {n}: {p}")
                print(f"  {'✅' if not problems else '❌'} replay Day {n:02d}: 問題 {len(problems)} 件")
            if not days:
                print("✅ replay: 教材の Day ファイルがまだありません")
            if args.all:
                problems = replay_appendix(tree)
                total += len(problems)
                for p in problems:
                    print(f"    ❌ FATAL [replay] 付録: {p}")
                print(f"  {'✅' if not problems else '❌'} replay 付録: 問題 {len(problems)} 件")
            return 1 if total else 0
        if args.cmd == "fix-step":
            sha = fix_step(args.day, args.step, tree, "begin" if args.begin else "finish")
            print(f"✅ fix-step {'begin' if args.begin else 'finish'}: {sha[:12]}" + ("（ここで直してから --finish）" if args.begin else "（後続を rebase し、retag しました）"))
            return 0
        if args.cmd == "free-port":
            print(free_port())
            return 0
        if args.cmd == "retag":
            moved = retag(tree)
            print(f"✅ retag: 打ち直した tag {moved or 'なし'}")
            return 0
        plan = fs.Plan.load(REPO)
        if args.cmd == "apply":
            print(json.dumps(apply_day(plan, args.day, tree, args.python, args.source), ensure_ascii=False))
            return 0
        if args.cmd == "verify":
            if not plan.day_paths(args.day):
                # Day1〜3 と Day30 は写経が無く、読者の手元にまだ app が無い（または増えない）ので、起動して見るものが無い
                print(f"✅ verify Day {args.day:02d}: 写経の無い Day なので見るものがありません")
                return 0
            with verify_source(args.day, tree, args.worktree) as (src, what):
                print(f"    見るツリー: {what}")
                problems = verify_day(plan, args.day, src, args.python)
            for p in problems:
                print(f"    ❌ FATAL [loop] Day {args.day}: {p}")
            print(f"{'✅' if not problems else '❌'} verify Day {args.day:02d}: 問題 {len(problems)} 件")
            return 1 if problems else 0
        if args.cmd == "snapshot":
            head = snapshot_day(args.day, tree)
            print(f"✅ {tag_name(args.day)} = {head[:12]}")
            return 0
        if args.cmd == "context":
            print(context(plan, args.day, tree))
            return 0
        if args.cmd == "prebuild":
            lo, _, hi = args.days.partition("-")
            for n in range(int(lo), int(hi or lo) + 1):
                with repo_lock("commit"):
                    problems = prebuild_day(plan, n, args.python, tree, verify=not args.no_verify)
                for p in problems:
                    print(f"    ❌ FATAL [prebuild] Day {n}: {p}")
                if problems:
                    print(f"❌ prebuild: Day {n} の verify に問題 {len(problems)} 件。Step の commit は残し、snapshot はしていません")
                    return 1
            print(f"✅ prebuild: Day {lo}〜{hi or lo} を作りました")
            return 0
        if args.cmd == "validate":
            last = plan.coding_days()[-1]
            if args.days and "-" in args.days:
                lo, hi = (int(x) for x in args.days.split("-", 1))
                days = list(range(lo, hi + 1))
            else:
                days = list(range(1, last + 1))
            return validate(plan, args.python, days, Path(args.out))
    except (LoopError, fs.FenceError) as e:
        print(f"❌ {e}")
        return 1
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
