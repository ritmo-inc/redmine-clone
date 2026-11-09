// 教材の画面の画像を、Day N の終わりの reader-tree（tag day-NN-end）で撮り直す。
// usage: node scripts/screenshots/shoot.js scripts/screenshots/scenarios/<名前>.js [画像のパスの一部で絞り込み]
// 前提: build/reader-tree.git（loop_runner.py で作る）と build/reader-tree/.venv。作業の置き場は SHOT_WORK（既定 build/shots）
// scenario.js は配列を export する。1 要素 = 画像 1 枚:
//   { out: 'material/30days-curriculum/screenshots/day13/profile.png',  // リポジトリからの相対パス
//     day: 13,                         // どの Day の終わりのコードで撮るか
//     size: [1100, 520],               // 画像の大きさ（元の画像と同じにする）
//     setup: `python のコード`,         // app context の中で exec する（db・モデルは自分で import）。最後に commit される
//     run: async (page, h) => {},      // 撮る直前までの操作。h.url(path)・h.login(email, pw)・h.base
//     fullPage: false,                 // true なら縦に伸ばして全体を撮る（size の高さは最小）
//     patch: [['app/static/tokens.css', '#dc2626', '#0f766e']] }  // 任意。ツリーの写しのファイルに文字の置き換えを当ててから撮る（Day30 の着せ替えの画像）
const { chromium } = require('playwright');
const { execFileSync, spawn } = require('child_process');
const fs = require('fs');
const path = require('path');
const net = require('net');

const REPO = path.resolve(__dirname, '..', '..');
const S = process.env.SHOT_WORK || path.join(REPO, 'build', 'shots');
const PY = process.env.SHOT_PYTHON || path.join(REPO, 'build', 'reader-tree', '.venv', 'bin', 'python');

function tree(day) {
  const dir = path.join(S, 'trees', `day${String(day).padStart(2, '0')}`);
  if (!fs.existsSync(path.join(dir, 'app'))) {
    fs.mkdirSync(dir, { recursive: true });
    const tag = `day-${String(day).padStart(2, '0')}-end`;
    const tar = execFileSync('git', ['--git-dir', REPO + '/build/reader-tree.git', 'archive', tag]);
    execFileSync('tar', ['-x', '-C', dir], { input: tar });
  }
  return dir;
}

function freePort() {
  return new Promise((res) => { const s = net.createServer(); s.listen(0, '127.0.0.1', () => { const p = s.address().port; s.close(() => res(p)); }); });
}

async function waitPort(port, ms = 20000) {
  const end = Date.now() + ms;
  while (Date.now() < end) {
    const ok = await new Promise((r) => { const c = net.connect(port, '127.0.0.1', () => { c.end(); r(true); }); c.on('error', () => r(false)); });
    if (ok) return;
    await new Promise((r) => setTimeout(r, 200));
  }
  throw new Error('flask が起動しません: ' + port);
}

function patchedTree(day, patch) {
  const src = tree(day);
  const key = Buffer.from(JSON.stringify(patch)).toString('hex').slice(0, 24);
  const dir = path.join(S, 'trees-patched', `day${String(day).padStart(2, '0')}-${key}`);
  fs.rmSync(dir, { recursive: true, force: true });
  fs.cpSync(src, dir, { recursive: true });
  for (const [file, from, to] of patch) {
    const f = path.join(dir, file);
    const text = fs.readFileSync(f, 'utf-8');
    if (!text.includes(from)) throw new Error(`patch: ${file} に ${from} がありません`);
    fs.writeFileSync(f, text.split(from).join(to));
  }
  return dir;
}

async function shootOne(browser, sc) {
  const dir = sc.patch ? patchedTree(sc.day, sc.patch) : tree(sc.day);
  const work = fs.mkdtempSync(path.join(S, 'shootdb-'));
  const env = { ...process.env, DATABASE_URL: `sqlite:///${work}/site.db`, SECRET_KEY: 'screenshot-secret', FLASK_APP: 'app', PYTHONDONTWRITEBYTECODE: '1' };
  delete env.FLASK_DEBUG;
  const run = (args, input) => execFileSync(PY, args, { cwd: dir, env, input, stdio: ['pipe', 'pipe', 'pipe'] });
  if (fs.existsSync(path.join(dir, 'migrations', 'versions')) && fs.readdirSync(path.join(dir, 'migrations', 'versions')).some((f) => f.endsWith('.py'))) {
    run(['-m', 'flask', 'db', 'upgrade']);
  }
  if (sc.setup) {
    const f = path.join(work, 'setup.py');
    fs.writeFileSync(f, sc.setup);
    const runner = `import runpy\nfrom app import create_app, db\napp = create_app()\nwith app.app_context():\n    exec(open(${JSON.stringify(f)}, encoding="utf-8").read())\n    db.session.commit()\n`;
    try { run(['-c', runner]); } catch (e) { throw new Error('setup に失敗: ' + (e.stderr || '').toString().slice(-1500)); }
  }
  const port = await freePort();
  const srv = spawn(PY, ['-m', 'flask', 'run', '--port', String(port)], { cwd: dir, env, stdio: ['ignore', 'pipe', 'pipe'] });
  let log = '';
  srv.stdout.on('data', (d) => (log += d)); srv.stderr.on('data', (d) => (log += d));
  try {
    await waitPort(port);
    const base = `http://127.0.0.1:${port}`;
    const ctx = await browser.newContext({ viewport: { width: sc.size[0], height: sc.size[1] }, colorScheme: 'light', locale: 'ja-JP', timezoneId: 'Asia/Tokyo' });
    const page = await ctx.newPage();
    const h = {
      base,
      url: (p) => base + p,
      login: async (email, pw) => {
        await page.goto(base + '/login');
        await page.fill('input[name=email]', email);
        await page.fill('input[name=password]', pw);
        await Promise.all([page.waitForLoadState(), page.click('button[type=submit]')]);
      },
    };
    await sc.run(page, h);
    await page.waitForLoadState('networkidle').catch(() => {});
    const out = path.resolve(REPO, sc.out);
    fs.mkdirSync(path.dirname(out), { recursive: true });
    await page.screenshot({ path: out, fullPage: !!sc.fullPage });
    await ctx.close();
    console.log('✅', sc.out);
  } catch (e) {
    console.log('❌', sc.out, e.message, '\n', log.slice(-1500));
    process.exitCode = 1;
  } finally {
    srv.kill('SIGTERM');
    fs.rmSync(work, { recursive: true, force: true });
  }
}

(async () => {
  const list = require(path.resolve(process.argv[2]));
  const only = process.argv[3];
  const browser = await chromium.launch();
  for (const sc of list) {
    if (only && !sc.out.includes(only)) continue;
    try { await shootOne(browser, sc); } catch (e) { console.log('❌', sc.out, e.message); process.exitCode = 1; }
  }
  await browser.close();
})();
