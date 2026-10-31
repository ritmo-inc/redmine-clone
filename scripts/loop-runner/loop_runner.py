#!/usr/bin/env python3
"""写経ループ（Flask 版）: apply_day / verify_day / snapshot_day。

読者の手元を再現する作業ツリー reader-tree（build/reader-tree、独立した git リポジトリ）を Day ごとに進め、
その Day の終わりにアプリが動くかを機械で確かめる。差し込みは flask_snapshots（fence-spec の実装）に任せ、
ここでは同じエンジンを呼ぶだけにする。教材の Markdown が無い Day は、日割り（day-budget.json）から作った
フェンスで代わりに回せる（教材を書く前に、ループそのものを確かめるため）。

コマンド:
  init                          reader-tree を Day0（build-scaffold.sh の出力）で作り、tag day-00-end と bare の写しを作る
  apply N [--source auto|material|budget]
                                Day N のフェンスを当てる。日割りの kind: migrate の Step がある Day は flask db migrate も実行する
  verify N                      Day N のツリーを写して、その Day 以下のテスト・空の DB からの flask db upgrade・
                                アプリの起動・日割りの checks（DOM の確認ポイント）を見る
  snapshot N [--retag]          git add -A・commit・tag day-NN-end。reader-tree なら bare の写しへ送り、progress.json を更新する
  validate [--days 1-29]        reader-tree とは別の場所（build/loop-runner/validate）で、日割りだけから
                                apply → verify → snapshot を Day 順に回し、最後のツリーが app/ と一致するかを見る

Flask の入った python を --python で渡す（reader-tree なら build/reader-tree/.venv/bin/python）。
"""

from __future__ import annotations

import argparse
import datetime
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
from typing import Any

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
    work = out or WORK / "verify" / f"day{n:02d}"
    if work.exists():
        shutil.rmtree(work)
    shutil.copytree(tree, work, ignore=shutil.ignore_patterns(".git", ".venv", "instance", "__pycache__", "*.pyc", "*.db"))
    # テストは読者に配らない（scaffold-manifest で除外）。作者の検証のときだけ横に置く
    shutil.copytree(REPO / "tests", work / "tests", ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copy2(REPO / "pytest.ini", work / "pytest.ini")
    plugin = work.parent / f"_plugin-day{n:02d}"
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
    return problems


def run_app_checks(checks: list[dict[str, Any]], work: Path, python: str, db_file: Path | None, ids: dict[str, int]) -> list[str]:
    """アプリを flask run で起動し、checks（その Day の確認ポイント）を HTTP と DOM で見る。"""
    port = free_port()
    env = flask_env(db_file)
    log = (work.parent / f"{work.name}-server.log").open("w", encoding="utf-8")
    proc = subprocess.Popen(
        [python, "-m", "flask", "--app", "app", "run", "--debug", "--no-reload", "--port", str(port)],
        cwd=work, env=env, stdout=log, stderr=subprocess.STDOUT,
    )
    problems: list[str] = []
    base = f"http://127.0.0.1:{port}"
    try:
        for _ in range(100):
            if proc.poll() is not None:
                break
            try:
                with socket.create_connection(("127.0.0.1", port), timeout=0.5):
                    break
            except OSError:
                time.sleep(0.2)
        if proc.poll() is not None:
            log.flush()
            tail = (work.parent / f"{work.name}-server.log").read_text(encoding="utf-8").strip().splitlines()[-3:]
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


def snapshot_day(n: int, tree: Path, retag: bool = False, backup: bool = True) -> str:
    git(tree, "add", "-A")
    git(tree, "commit", "--allow-empty", "-q", "-m", f"day {n:02d} end")
    head = git(tree, "rev-parse", "HEAD").stdout.strip()
    tag = tag_name(n)
    exists = git(tree, "rev-parse", "-q", "--verify", f"refs/tags/{tag}", check=False).returncode == 0
    if exists and not retag:
        raise LoopError(f"tag {tag} は既にあります。過去の Day を直したときだけ --retag で打ち直します（fence-spec §6）")
    git(tree, "tag", "-f", tag) if exists else git(tree, "tag", tag)
    if backup and tree.resolve() == READER.resolve():
        push_backup(tree, retagged=[tag] if exists else [])
        record_progress(n, head)
    return head


def push_backup(tree: Path, retagged: list[str] | None = None) -> None:
    """bare の写し（build/reader-tree.git）へ送る。打ち直した tag だけ、その tag を名指しで上書きする。"""
    if not BACKUP.exists():
        raise LoopError(f"{BACKUP} がありません（init で作ります）")
    git(tree, "push", "-q", "backup", "main")
    for t in retagged or []:
        git(tree, "push", "-q", "backup", f"+refs/tags/{t}:refs/tags/{t}")
    git(tree, "push", "-q", "backup", "--tags")


def record_progress(n: int, head: str) -> None:
    data = json.loads(PROGRESS.read_text(encoding="utf-8"))
    days = data.setdefault("reader_tree", {}).setdefault("days", {})
    days[f"{n:02d}"] = {
        "tag": tag_name(n),
        "reader_commit": head,
        "material_commit": days.get(f"{n:02d}", {}).get("material_commit"),
        "at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
    }
    data["reader_tree"]["last_tag"] = tag_name(n)
    PROGRESS.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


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
        diff = [p for p in sorted(plan.owner) if (out / p).read_bytes() != (REPO / p).read_bytes()]
        for p in diff:
            print(f"    ❌ FATAL [loop] 最後のツリーが作業ツリーと違う: {p}")
        total += len(diff)
    if total:
        print(f"❌ loop-runner validate: FATAL {total} 件")
        return 1
    tail = "、最後のツリーが app/ と一致しました" if days[-1] == plan.coding_days()[-1] else "（最後の Day まで回していないので app/ との一致は見ていません）"
    print(f"✅ loop-runner validate: Day {days[0]}〜{days[-1]} を日割りだけで apply・verify・snapshot しました{tail}")
    return 0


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
    s = sub.add_parser("snapshot")
    s.add_argument("day", type=int)
    s.add_argument("--retag", action="store_true")
    va = sub.add_parser("validate")
    va.add_argument("--days")
    va.add_argument("--out", default=str(WORK / "validate"))
    args = ap.parse_args(argv[1:])
    # サブプロセスは Day のツリーを cwd にして動かすので、相対パスの python は絶対パスにしておく
    if os.sep in args.python:
        args.python = str(Path(args.python).absolute())
    tree = Path(args.tree)
    try:
        if args.cmd == "init":
            return init_reader_tree()
        plan = fs.Plan.load(REPO)
        if args.cmd == "apply":
            print(json.dumps(apply_day(plan, args.day, tree, args.python, args.source), ensure_ascii=False))
            return 0
        if args.cmd == "verify":
            if not plan.day_paths(args.day):
                # Day1〜3 と Day30 は写経が無く、読者の手元にまだ app が無い（または増えない）ので、起動して見るものが無い
                print(f"✅ verify Day {args.day:02d}: 写経の無い Day なので見るものがありません")
                return 0
            problems = verify_day(plan, args.day, tree, args.python)
            for p in problems:
                print(f"    ❌ FATAL [loop] Day {args.day}: {p}")
            print(f"{'✅' if not problems else '❌'} verify Day {args.day:02d}: 問題 {len(problems)} 件")
            return 1 if problems else 0
        if args.cmd == "snapshot":
            head = snapshot_day(args.day, tree, retag=args.retag)
            print(f"✅ {tag_name(args.day)} = {head[:12]}")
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
