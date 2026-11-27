#!/usr/bin/env node
// 教材（material/30days-curriculum の Day 01〜30 と付録 2 本）を PDF にして ZIP にまとめる。
//
//   node scripts/textbook/build_textbook.mjs                 # PDF を作って dist/redmine-clone-textbook.zip にする
//   node scripts/textbook/build_textbook.mjs --verify [ZIP]  # できた ZIP の中身を検査する（違えば ZIP を消して exit 1）
//
// 流れ: Markdown → pandoc で単体の HTML5（画像は埋め込み）→ Playwright の Chromium で開く →
//       ```mermaid のブロックを mermaid（node_modules から注入）で SVG にする → page.pdf()。
// 使う道具: Node 22、pandoc、Playwright の Chromium、日本語フォント（Noto Sans CJK JP）。
// --verify は poppler-utils（pdfinfo・pdftotext・pdffonts）と unzip が要る。手順は scripts/textbook/README.md。
//
// 次のどれかなら exit 1 で止まる: pandoc が無い・変換に失敗した・画像が無い・mermaid が SVG にならない（構文エラー含む）・
// 空の PDF。ZIP の検査でも、エントリが32個でない・ページが無い・Noto Sans CJK が埋め込まれていない・
// mermaid の生の記法が文字として残っている・Day の見出しが本文に無い、で止まる。

import { spawnSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const REPO = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', '..');
const CSS_PATH = path.join(REPO, 'scripts', 'textbook', 'print.css');
const MERMAID_JS = path.join(REPO, 'node_modules', 'mermaid', 'dist', 'mermaid.min.js');
const ZIP_NAME = 'redmine-clone-textbook.zip';
// zip の中の更新日時を固定する（同じ PDF なら同じ ZIP になるように）
const FIXED_MTIME = new Date('2026-01-01T00:00:00Z');
const DAYS = 30;
const APPENDICES = 2;
const MIN_PDF_BYTES = 10 * 1024;
const MERMAID_LINE_START = /^\s*(flowchart |sequenceDiagram|erDiagram|graph TD|classDiagram)/m;

class BuildError extends Error {}

function parseArgs(argv) {
  const opts = {
    verify: false,
    zip: null,
    courseDir: path.join(REPO, 'material', '30days-curriculum'),
    outDir: path.join(REPO, 'dist'),
    only: null,
    keepHtml: false,
  };
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a === '--verify') {
      opts.verify = true;
      if (argv[i + 1] && !argv[i + 1].startsWith('--')) opts.zip = path.resolve(argv[++i]);
    } else if (a === '--course-dir') opts.courseDir = path.resolve(argv[++i]);
    else if (a === '--out-dir') opts.outDir = path.resolve(argv[++i]);
    else if (a === '--only') opts.only = argv[++i]; // デバッグ用: 例 day04（ZIP は作らない）
    else if (a === '--keep-html') opts.keepHtml = true;
    else throw new BuildError(`知らない引数です: ${a}`);
  }
  return opts;
}

function run(cmd, args, options = {}) {
  const r = spawnSync(cmd, args, { encoding: 'utf8', maxBuffer: 256 * 1024 * 1024, ...options });
  if (r.error) {
    if (r.error.code === 'ENOENT') throw new BuildError(`${cmd} が見つかりません（インストールしてください）`);
    throw r.error;
  }
  return r;
}

// ---------------------------------------------------------------- 教材ファイルの一覧

// 出力の ASCII 名（ZIP の日本語名は Windows で文字化けするので使わない）と、元の Markdown の対応を返す
function listCourseFiles(courseDir) {
  const names = fs.readdirSync(courseDir).filter((n) => n.endsWith('.md'));
  const entries = [];
  for (let d = 1; d <= DAYS; d++) {
    const nn = String(d).padStart(2, '0');
    const hit = names.filter((n) => n.startsWith(`day${nn}_`));
    if (hit.length !== 1) throw new BuildError(`day${nn}_*.md が ${hit.length} 個あります（1個のはずです）`);
    entries.push({ id: `day${nn}`, src: path.join(courseDir, hit[0]) });
  }
  for (let a = 1; a <= APPENDICES; a++) {
    const nn = String(a).padStart(2, '0');
    const hit = names.filter((n) => n.startsWith(`appendix_${nn}_`));
    if (hit.length !== 1) throw new BuildError(`appendix_${nn}_*.md が ${hit.length} 個あります（1個のはずです）`);
    entries.push({ id: `appendix_${nn}`, src: path.join(courseDir, hit[0]) });
  }
  return entries;
}

// フェンス（``` と ~~~）の外の行だけを返す
function* linesOutsideFences(text) {
  let fence = null;
  for (const line of text.split(/\r?\n/)) {
    const m = /^\s{0,3}(`{3,}|~{3,})/.exec(line);
    if (m) {
      if (!fence) fence = m[1][0].repeat(m[1].length);
      else if (m[1][0] === fence[0] && m[1].length >= fence.length) fence = null;
      continue;
    }
    if (!fence) yield line;
  }
}

function h1Title(mdPath) {
  for (const line of linesOutsideFences(fs.readFileSync(mdPath, 'utf8'))) {
    const m = /^# (.+?)\s*#*$/.exec(line);
    if (m) return m[1].replace(/`/g, '').replace(/\*\*/g, '').trim();
  }
  throw new BuildError(`${path.basename(mdPath)} に H1 見出しがありません`);
}

function mermaidBlockCount(mdPath) {
  let n = 0;
  for (const line of fs.readFileSync(mdPath, 'utf8').split(/\r?\n/)) {
    if (/^\s{0,3}(`{3,}|~{3,})\s*mermaid\b/.test(line)) n++;
  }
  return n;
}

// 参照している画像がディスクに在るか（フェンスの外の ![](…) と <img src>）
function checkImagesExist(mdPath) {
  const dir = path.dirname(mdPath);
  const missing = [];
  const refs = [];
  for (const line of linesOutsideFences(fs.readFileSync(mdPath, 'utf8'))) {
    for (const m of line.matchAll(/!\[[^\]]*\]\(\s*<?([^)\s>]+)/g)) refs.push(m[1]);
    for (const m of line.matchAll(/<img\b[^>]*\bsrc=["']([^"']+)["']/gi)) refs.push(m[1]);
  }
  for (const ref of refs) {
    if (/^(https?:|data:)/i.test(ref)) continue;
    const rel = decodeURI(ref.split('#')[0].split('?')[0]);
    if (!fs.existsSync(path.resolve(dir, rel))) missing.push(ref);
  }
  if (missing.length) {
    throw new BuildError(`${path.basename(mdPath)} が参照する画像が在りません: ${missing.join(', ')}`);
  }
  return refs.length;
}

// ---------------------------------------------------------------- pandoc

function checkPandoc() {
  const r = run('pandoc', ['--version']);
  if (r.status !== 0) throw new BuildError('pandoc が動きません');
  return r.stdout.split('\n')[0];
}

function checkJapaneseFont() {
  // fc-list が無い環境（macOS など）では確かめない。入っていなければ --verify の pdffonts が止める
  const r = spawnSync('fc-list', [':family=Noto Sans CJK JP'], { encoding: 'utf8' });
  if (r.error || r.status !== 0) return;
  if (!r.stdout.trim()) {
    throw new BuildError(
      'フォント "Noto Sans CJK JP" が見つかりません（Ubuntu は fonts-noto-cjk。scripts/textbook/README.md を参照）',
    );
  }
}

function mdToHtml(entry, title, workDir) {
  const out = path.join(workDir, `${entry.id}.html`);
  const r = run('pandoc', [
    '--from', 'gfm',
    '--to', 'html5',
    '--standalone',
    '--embed-resources',
    '--resource-path', path.dirname(entry.src),
    '--css', CSS_PATH,
    '--metadata', `pagetitle=${title}`,
    '--wrap=none',
    '--fail-if-warnings',
    '--output', out,
    entry.src,
  ], { cwd: path.dirname(entry.src) });
  if (r.status !== 0) {
    throw new BuildError(`pandoc が ${path.basename(entry.src)} の変換に失敗しました:\n${r.stderr || r.stdout}`);
  }
  return out;
}

// ---------------------------------------------------------------- Chromium

async function launchBrowser() {
  let chromium;
  try {
    ({ chromium } = await import('playwright'));
  } catch (e) {
    throw new BuildError(`playwright を読み込めません（npm ci を実行してください）: ${e.message}`);
  }
  const opts = { headless: true };
  // CI では npx playwright install chromium の物を使う。手元で別の Chromium を使うときだけ環境変数で指す
  if (process.env.TEXTBOOK_CHROMIUM) opts.executablePath = process.env.TEXTBOOK_CHROMIUM;
  // root（コンテナ）ではサンドボックスが使えない
  if (typeof process.getuid === 'function' && process.getuid() === 0) opts.args = ['--no-sandbox'];
  try {
    return await chromium.launch(opts);
  } catch (e) {
    throw new BuildError(
      `Chromium を起動できません（npx playwright install --with-deps chromium を実行してください）: ${e.message}`,
    );
  }
}

const FOOTER = `
<div style="width:100%; font-size:8px; font-family:'Noto Sans CJK JP', sans-serif; color:#52606d; text-align:center;">
  <span class="pageNumber"></span> / <span class="totalPages"></span>
</div>`;

async function renderPdf(browser, htmlPath, pdfPath, expectedMermaid, label) {
  const page = await browser.newPage();
  const problems = [];
  page.on('pageerror', (e) => problems.push(`ページ内の例外: ${e.message}`));
  page.on('console', (m) => {
    if (m.type() === 'error') problems.push(`console.error: ${m.text()}`);
  });
  try {
    await page.goto(pathToFileURL(htmlPath).href, { waitUntil: 'load' });

    // pandoc は ```mermaid を <pre class="mermaid"><code>…</code></pre> にする。mermaid には本文だけを渡す
    const { blocks, quoted } = await page.evaluate(() => {
      // pandoc の lang=ja は翻訳ファイルが無く警告になるので、ここで日本語の字形を指す
      document.documentElement.lang = 'ja';
      const pres = [...document.querySelectorAll('pre.mermaid')];
      let quoted = 0;
      for (const pre of pres) {
        // 辺のラベルに丸括弧を書くときは "…" で囲む決まりで、囲んでいないと mermaid の構文エラーになる
        // （例: C -->|validate()| D）。教材の記法の直しは別の作業なので、PDF にするときだけ囲む。
        // 構文エラーの他の原因は直さず、下の mermaid.run が失敗として止める
        const src = pre.textContent.replace(/(-->|---|-\.->|==>)\|([^"|\n]*[()][^"|\n]*)\|/g, (_, arrow, label) => {
          quoted++;
          return `${arrow}|"${label}"|`;
        });
        pre.textContent = src;
      }
      return { blocks: pres.length, quoted };
    });
    if (quoted > 0) {
      console.warn(`⚠️  ${label}: 辺ラベルの丸括弧を ${quoted} 個、"…" で囲んで描画しました（教材の mermaid の記法を直すと、この警告は消えます）`);
    }
    if (blocks !== expectedMermaid) {
      throw new BuildError(`${label}: mermaid のブロックが Markdown に ${expectedMermaid} 個、HTML に ${blocks} 個あります`);
    }

    if (blocks > 0) {
      await page.addScriptTag({ path: MERMAID_JS });
      const errorText = await page.evaluate(async () => {
        const font = '"Noto Sans CJK JP", "Noto Sans JP", sans-serif';
        window.mermaid.initialize({
          startOnLoad: false,
          securityLevel: 'strict',
          theme: 'default',
          fontFamily: font,
          themeVariables: { fontFamily: font },
        });
        try {
          await window.mermaid.run({ querySelector: 'pre.mermaid', suppressErrors: false });
          return '';
        } catch (e) {
          return String((e && e.message) || e);
        }
      });
      if (errorText) throw new BuildError(`${label}: mermaid が構文エラーを返しました: ${errorText}`);
      const rendered = await page.evaluate(() => ({
        total: document.querySelectorAll('pre.mermaid').length,
        svg: document.querySelectorAll('pre.mermaid > svg').length,
        errText: /Syntax error in text/.test(document.body.innerText),
      }));
      if (rendered.svg !== blocks || rendered.errText) {
        throw new BuildError(
          `${label}: mermaid の図が SVG になっていません（図 ${blocks} 個のうち SVG ${rendered.svg} 個、エラー表示 ${rendered.errText ? 'あり' : 'なし'}）`,
        );
      }
    }

    // 画像とフォントが揃うまで待つ。壊れた画像があれば止める
    const broken = await page.evaluate(async () => {
      await document.fonts.ready;
      await Promise.all(
        [...document.images].map((img) =>
          img.complete ? null : new Promise((res) => { img.onload = img.onerror = res; }),
        ),
      );
      return [...document.images].filter((i) => !i.complete || i.naturalWidth === 0).map((i) => (i.alt || i.src).slice(0, 60));
    });
    if (broken.length) throw new BuildError(`${label}: 読み込めない画像があります: ${broken.join(' / ')}`);

    // mermaid の parse エラーは console.error か pageerror にも出る。握りつぶさない
    if (problems.length) throw new BuildError(`${label}: ブラウザがエラーを出しました:\n  ${problems.join('\n  ')}`);

    await page.pdf({
      path: pdfPath,
      format: 'A4',
      printBackground: true,
      margin: { top: '18mm', bottom: '20mm', left: '16mm', right: '16mm' },
      displayHeaderFooter: true,
      headerTemplate: '<div></div>',
      footerTemplate: FOOTER,
    });
  } finally {
    await page.close();
  }
  const stat = fs.existsSync(pdfPath) ? fs.statSync(pdfPath) : null;
  if (!stat || stat.size < MIN_PDF_BYTES) {
    throw new BuildError(`${label}: PDF が空です（${stat ? stat.size : 0} バイト）`);
  }
  const head = fs.readFileSync(pdfPath).subarray(0, 5).toString('latin1');
  if (head !== '%PDF-') throw new BuildError(`${label}: PDF の形式ではありません`);
}

// ---------------------------------------------------------------- ZIP

function buildZip(pdfDir, zipPath, ids) {
  const files = ids.map((id) => `${id}.pdf`).sort();
  for (const f of files) fs.utimesSync(path.join(pdfDir, f), FIXED_MTIME, FIXED_MTIME);
  fs.mkdirSync(path.dirname(zipPath), { recursive: true });
  fs.rmSync(zipPath, { force: true });
  const r = run('zip', ['-X', '-q', zipPath, ...files], { cwd: pdfDir, env: { ...process.env, TZ: 'UTC' } });
  if (r.status !== 0) throw new BuildError(`zip に失敗しました: ${r.stderr}`);
}

// ---------------------------------------------------------------- 検査（--verify）

function expectedNames() {
  const names = [];
  for (let d = 1; d <= DAYS; d++) names.push(`day${String(d).padStart(2, '0')}.pdf`);
  for (let a = 1; a <= APPENDICES; a++) names.push(`appendix_${String(a).padStart(2, '0')}.pdf`);
  return names;
}

function verifyZip(zipPath, courseDir) {
  const errors = [];
  if (!fs.existsSync(zipPath)) throw new BuildError(`${zipPath} がありません`);
  const entries = listCourseFiles(courseDir);
  const titles = Object.fromEntries(entries.map((e) => [`${e.id}.pdf`, h1Title(e.src)]));

  const list = run('unzip', ['-Z1', zipPath]);
  if (list.status !== 0) throw new BuildError(`ZIP を開けません: ${list.stderr}`);
  const got = list.stdout.split('\n').filter(Boolean);
  const want = expectedNames();
  const missing = want.filter((n) => !got.includes(n));
  const extra = got.filter((n) => !want.includes(n));
  if (got.length !== want.length || missing.length || extra.length) {
    errors.push(`エントリが ${want.length} 個ではありません（実際 ${got.length} 個。不足: ${missing.join(',') || 'なし'}、余分: ${extra.join(',') || 'なし'}）`);
  }

  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'textbook-verify-'));
  try {
    const x = run('unzip', ['-q', zipPath, '-d', tmp]);
    if (x.status !== 0) throw new BuildError(`ZIP を展開できません: ${x.stderr}`);
    const report = [];
    for (const name of want.filter((n) => got.includes(n))) {
      const pdf = path.join(tmp, name);
      const info = run('pdfinfo', [pdf]);
      const pages = Number((/^Pages:\s+(\d+)/m.exec(info.stdout) || [])[1] || 0);
      if (info.status !== 0 || pages < 1) {
        errors.push(`${name}: ページが読めません（pdfinfo の Pages=${pages}）`);
        continue;
      }
      const fonts = run('pdffonts', [pdf]);
      const cjk = fonts.stdout.split('\n').filter((l) => /NotoSansCJK/.test(l));
      if (!cjk.length || !cjk.some((l) => /\syes\s+(yes|no)\s+(yes|no)\s/.test(l))) {
        errors.push(`${name}: Noto Sans CJK のフォントが埋め込まれていません`);
      }
      const text = run('pdftotext', ['-enc', 'UTF-8', pdf, '-']).stdout;
      const raw = MERMAID_LINE_START.exec(text);
      if (raw) errors.push(`${name}: mermaid の生の記法が本文に残っています: 「${raw[0].trim()}」`);
      const squash = (s) => s.replace(/\s+/g, '');
      if (!squash(text).includes(squash(titles[name]))) {
        errors.push(`${name}: 見出し「${titles[name]}」が本文にありません`);
      }
      report.push(`${name}\t${pages}`);
    }
    console.log('ページ数:\n' + report.join('\n'));
  } finally {
    fs.rmSync(tmp, { recursive: true, force: true });
  }

  const size = fs.statSync(zipPath).size;
  if (errors.length) {
    for (const e of errors) console.error(`❌ ${e}`);
    fs.rmSync(zipPath, { force: true });
    throw new BuildError(`❌ ${path.basename(zipPath)} の検査に失敗しました（${errors.length} 件）。ZIP を削除しました`);
  }
  console.log(`✅ ${path.basename(zipPath)}: ${got.length} 個の PDF、${(size / 1024 / 1024).toFixed(1)} MiB。検査に通りました`);
}

// ---------------------------------------------------------------- main

async function build(opts) {
  console.log(checkPandoc());
  checkJapaneseFont();
  for (const f of [CSS_PATH, MERMAID_JS]) {
    if (!fs.existsSync(f)) throw new BuildError(`${path.relative(REPO, f)} がありません（npm ci を実行してください）`);
  }
  let entries = listCourseFiles(opts.courseDir);
  if (opts.only) {
    entries = entries.filter((e) => e.id === opts.only);
    if (!entries.length) throw new BuildError(`--only ${opts.only} に当たる教材がありません`);
  }

  const pdfDir = path.join(opts.outDir, 'textbook');
  fs.rmSync(pdfDir, { recursive: true, force: true });
  fs.mkdirSync(pdfDir, { recursive: true });
  const workDir = fs.mkdtempSync(path.join(os.tmpdir(), 'textbook-html-'));

  const browser = await launchBrowser();
  try {
    for (const entry of entries) {
      const label = path.basename(entry.src);
      const title = h1Title(entry.src);
      const images = checkImagesExist(entry.src);
      const html = mdToHtml(entry, title, workDir);
      const pdf = path.join(pdfDir, `${entry.id}.pdf`);
      const diagrams = mermaidBlockCount(entry.src);
      await renderPdf(browser, html, pdf, diagrams, label);
      console.log(`${entry.id}.pdf  図 ${diagrams}・画像 ${images}  ${(fs.statSync(pdf).size / 1024).toFixed(0)} KiB`);
    }
  } finally {
    await browser.close();
    if (opts.keepHtml) console.log(`HTML: ${workDir}`);
    else fs.rmSync(workDir, { recursive: true, force: true });
  }

  if (opts.only) {
    console.log(`--only のため ZIP は作りません。PDF は ${path.relative(REPO, pdfDir)}/ にあります`);
    return;
  }
  const zipPath = path.join(opts.outDir, ZIP_NAME);
  buildZip(pdfDir, zipPath, entries.map((e) => e.id));
  console.log(`${path.relative(REPO, zipPath)} を作成しました`);
}

async function main() {
  const opts = parseArgs(process.argv.slice(2));
  if (opts.verify) {
    verifyZip(opts.zip || path.join(opts.outDir, ZIP_NAME), opts.courseDir);
  } else {
    await build(opts);
  }
}

main().catch((e) => {
  if (e instanceof BuildError) console.error(e.message.startsWith('❌') ? e.message : `❌ ${e.message}`);
  else console.error(e);
  process.exit(1);
});
