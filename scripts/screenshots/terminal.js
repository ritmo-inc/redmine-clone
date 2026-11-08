// ターミナルの出力を、教材の他のターミナル画像と同じ見た目で PNG に描く（作者用）。
// usage: node scripts/screenshots/terminal.js <spec.json>
// spec: { "out": "material/.../x.png", "width": 1100, "style": "plain" | "window", "title": "flask shell",
//         "lines": [["$ ", "git status", "prompt"], ["On branch main"], ["        app/forms/", "red"], ...] }
//   各行は [文字, 色の種類]。色の種類: なし=既定、"cmd"=打った命令（plain は「$ 」を緑、window は全体を緑）、
//   "red"・"yellow"・"green"。plain の命令は ["$ ", "git status", "prompt"] の形で、1つ目を緑・2つ目を既定の色で出す。
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const REPO = path.resolve(__dirname, '..', '..');
const spec = JSON.parse(fs.readFileSync(process.argv[2], 'utf-8'));
const esc = (t) => t.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
const COLORS = { red: '#f14c4c', yellow: '#e5e510', green: '#23d18b', cmd: '#7ee787' };

function line(l) {
  if (l[2] === 'prompt') return `<div><span style="color:${COLORS.green}">${esc(l[0])}</span>${esc(l[1])}</div>`;
  const c = l[1] ? COLORS[l[1]] : null;
  return `<div${c ? ` style="color:${c}"` : ''}>${esc(l[0]) || '&nbsp;'}</div>`;
}

const body = spec.lines.map(line).join('');
const font = `font:15px/1.75 'DejaVu Sans Mono', Menlo, Consolas, monospace;white-space:pre`;
const html = spec.style === 'window'
  ? `<body style="margin:0;background:#0d1117;padding:16px"><div style="border:1px solid #30363d;border-radius:10px;overflow:hidden;background:#161b22">
     <div style="height:34px;display:flex;align-items:center;gap:8px;padding:0 14px;background:#21262d;color:#c9d1d9;font:13px monospace">
     <span style="width:12px;height:12px;border-radius:50%;background:#ff5f56"></span><span style="width:12px;height:12px;border-radius:50%;background:#ffbd2e"></span>
     <span style="width:12px;height:12px;border-radius:50%;background:#27c93f"></span><span style="margin-left:8px">${esc(spec.title || '')}</span></div>
     <div style="padding:14px 18px;color:#e6edf3;${font}">${body}</div></div></body>`
  : `<body style="margin:0;background:#1e1e1e"><div style="padding:22px 28px;color:#d4d4d4;${font}">${body}</div></body>`;

(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: spec.width || 1100, height: 100 } });
  await p.setContent(html);
  const out = path.resolve(REPO, spec.out);
  await p.screenshot({ path: out, fullPage: true });
  await b.close();
  console.log('✅', spec.out);
})();
