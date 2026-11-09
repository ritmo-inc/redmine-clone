// 本番と同じ起動（gunicorn + Postgres）の主要 URL を、ブラウザで開いて DOM を確かめる。
// 使い方: NODE_PATH=/opt/node22/lib/node_modules node dom_check.js <base URL> <出力 JSON>
// 各ページで: HTTP ステータス、要素（CSS セレクタ）、テキスト（seed のデータ）を assert する。スクリーンショットは撮らない。
const { chromium } = require("playwright");

const [base, out] = process.argv.slice(2);
const anon = [
  { path: "/health", json: { status: "ok" } },
  { path: "/login", title: "ログイン", selectors: ['input[name="email"]', 'input[name="password"]', 'input[name="csrf_token"]'] },
  { path: "/register", title: "登録", selectors: ['input[name="email"]', 'input[name="csrf_token"]'] },
];
const admin = [
  { path: "/", selectors: ['a[href="/logout"]'] },
  { path: "/dashboard/", title: "ダッシュボード", selectors: ['a[href="/logout"]'] },
  { path: "/projects/", title: "プロジェクト一覧", texts: ["テストプロジェクト1"] },
  { path: "/projects/1", texts: ["テストプロジェクト1"] },
  { path: "/projects/1/members/", texts: ["テストプロジェクト1"] },
  { path: "/projects/create/", selectors: ['input[name="name"]', 'input[name="csrf_token"]'] },
  { path: "/tasks/", texts: ["タスク1", "タスク2", "タスク3"] },
  { path: "/tasks/my_tasks/", selectors: ['a[href="/logout"]'] },
  { path: "/tasks/1/", texts: ["タスク1"] },
  { path: "/tasks/create/", selectors: ['input[name="title"]', 'input[name="csrf_token"]'] },
  { path: "/tasks/1/edit/", inputValue: ['input[name="title"]', "タスク1"] },
  { path: "/tasks/1/time-tracking", selectors: ['input[name="csrf_token"]'] },
  { path: "/search/?keyword=" + encodeURIComponent("タスク"), title: "検索", texts: ["タスク1"] },
  { path: "/report/", title: "作業レポート" },
  { path: "/report/weekly", title: "今週のレポート" },
  { path: "/profile", title: "プロフィール", texts: ["admin@example.com"] },
  { path: "/profile/edit", title: "プロフィールの編集", selectors: ['input[name="email"]'] },
  { path: "/users", title: "ユーザー一覧", texts: ["user1@example.com", "user2@example.com"] },
  { path: "/user/1", texts: ["admin@example.com"] },
  { path: "/change_password", selectors: ['input[type="password"]'] },
];

async function checkPage(page, spec, who, results) {
  const r = { who, path: spec.path, checks: [], ok: true };
  const consoleErrors = [];
  const onConsole = (m) => m.type() === "error" && consoleErrors.push(m.text());
  page.on("console", onConsole);
  const resp = await page.goto(base + spec.path, { waitUntil: "domcontentloaded" });
  r.status = resp ? resp.status() : null;
  r.final_path = new URL(page.url()).pathname;
  const add = (name, pass, detail) => {
    r.checks.push({ name, pass, detail });
    if (!pass) r.ok = false;
  };
  add("status 200", r.status === 200, String(r.status));
  if (spec.json) {
    const body = JSON.parse(await page.locator("body").innerText());
    add("json " + JSON.stringify(spec.json), Object.entries(spec.json).every(([k, v]) => body[k] === v), JSON.stringify(body));
  } else {
    const title = await page.title();
    r.title = title;
    if (spec.title) add(`title に「${spec.title}」`, title.includes(spec.title), title);
    const bodyText = await page.locator("body").innerText();
    add("Traceback・Internal Server Error が無い", !/Traceback|Internal Server Error/.test(bodyText), "");
    for (const sel of spec.selectors || []) add(`要素 ${sel}`, (await page.locator(sel).count()) > 0, String(await page.locator(sel).count()));
    for (const t of spec.texts || []) add(`テキスト「${t}」`, bodyText.includes(t), "");
    if (spec.inputValue) {
      const [sel, v] = spec.inputValue;
      const got = await page.locator(sel).first().inputValue();
      add(`${sel} の値が「${v}」`, got === v, got);
    }
    r.h1 = (await page.locator("h1, h2").allInnerTexts()).slice(0, 3);
  }
  page.off("console", onConsole);
  r.console_errors = consoleErrors;
  results.push(r);
}

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage();
  const results = [];
  for (const spec of anon) await checkPage(page, spec, "anonymous", results);

  await page.goto(base + "/login");
  await page.fill('input[name="email"]', "admin@example.com");
  await page.fill('input[name="password"]', "Admin123!");
  await Promise.all([page.waitForNavigation(), page.locator('form button[type="submit"], form input[type="submit"]').first().click()]);
  const login = { who: "admin", path: "UI ログイン", final_path: new URL(page.url()).pathname, checks: [], ok: true };
  const hasLogout = (await page.locator('a[href="/logout"]').count()) > 0;
  login.checks.push({ name: "ログイン後に /login 以外へ移り、ログアウトのリンクがある", pass: login.final_path !== "/login" && hasLogout, detail: login.final_path });
  login.ok = login.checks[0].pass;
  results.push(login);
  if (login.ok) for (const spec of admin) await checkPage(page, spec, "admin", results);
  await browser.close();

  const summary = { base, checked_at: new Date().toISOString(), pages: results.length, failed: results.filter((r) => !r.ok).length };
  require("fs").writeFileSync(out, JSON.stringify({ summary, results }, null, 1));
  console.log(`DOM: ${results.length} 件中 失敗 ${summary.failed} 件`);
  for (const r of results) {
    const bad = r.checks.filter((c) => !c.pass).map((c) => `${c.name}（${c.detail}）`);
    console.log(`  ${r.ok ? "OK " : "NG "} ${r.status ?? "-"} ${r.who} ${r.path}${bad.length ? "  ✗ " + bad.join(" / ") : ""}`);
  }
  process.exit(summary.failed ? 1 : 0);
})();
