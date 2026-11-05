// PR #145 の画面の変更を、注釈バナーつきで録画する
// usage: node record.js <baseURL> <outDir> <headSha>
const { chromium } = require('/opt/node-tools/node_modules/playwright');
const fs = require('fs');
const path = require('path');

const BASE = process.argv[2];
const OUT = process.argv[3];
const HEAD = (process.argv[4] || '').slice(0, 7);
const RAW = path.join(OUT, '_raw');
fs.mkdirSync(RAW, { recursive: true });

const ADMIN = { email: 'admin@example.com', password: 'Admin123!' };
const USER1 = { email: 'user1@example.com', password: 'User123!' };
const results = [];

function esc(s) {
  return String(s).replace(/[&<>]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]));
}

async function setBanner(page, state) {
  page.__banner = state;
  await paint(page);
}

async function paint(page) {
  const st = page.__banner;
  if (!st) return;
  const html =
    `<div style="font-size:26px;font-weight:bold">${esc(st.title)}</div>` +
    `<div style="font-size:20px;margin-top:4px">${esc(st.body)}</div>` +
    (st.extra ? `<div style="font-size:17px;margin-top:4px;color:#7a3e00">${esc(st.extra)}</div>` : '') +
    `<div style="font-size:15px;margin-top:6px;font-family:monospace;color:#333">URL: ${esc(page.url())}　(head ${HEAD})</div>`;
  try {
    await page.evaluate((h) => {
      let d = document.getElementById('__evidence_banner');
      if (!d) {
        d = document.createElement('div');
        d.id = '__evidence_banner';
        d.style.cssText =
          'position:fixed;top:0;left:0;right:0;z-index:2147483647;background:#ffeb3b;color:#000;' +
          'padding:10px 18px;border-bottom:4px solid #f57f17;box-shadow:0 2px 6px rgba(0,0,0,.3);line-height:1.35';
        document.body.appendChild(d);
      }
      d.innerHTML = h;
      document.body.style.paddingTop = d.offsetHeight + 8 + 'px';
    }, html);
  } catch (e) {
    /* ページの遷移中は描けない。load で描き直す */
  }
}

async function newPage(browser, name) {
  const ctx = await browser.newContext({
    locale: 'ja-JP',
    viewport: { width: 1280, height: 720 },
    recordVideo: { dir: RAW, size: { width: 1280, height: 720 } },
  });
  const page = await ctx.newPage();
  page.on('load', () => paint(page));
  page.__name = name;
  return { ctx, page };
}

const pause = (page, ms = 1400) => page.waitForTimeout(ms);

async function finish(ctx, page, name) {
  await paint(page);
  await pause(page, 1500);
  await page.screenshot({ path: path.join(OUT, `${name}.png`) });
  const video = page.video();
  await ctx.close();
  await video.saveAs(path.join(OUT, `${name}.webm`));
  await video.delete();
}

async function login(page, cred, url) {
  await page.goto(url);
  await page.fill('input[name=email]', cred.email);
  await page.fill('input[name=password]', cred.password);
  await Promise.all([page.waitForLoadState('load'), page.click('button[type=submit]')]);
}

function record(name, step, ok, detail) {
  results.push({ name, step, ok, detail });
  console.log(`${ok ? 'OK ' : 'NG '} ${name} ${step}: ${detail}`);
}

// 1. ログインの next
async function flow1(browser) {
  const name = '01_login_next';
  const { ctx, page } = await newPage(browser, name);
  const locations = [];
  page.on('response', (r) => {
    if (r.request().method() === 'POST' && r.url().includes('/login') && r.status() >= 300 && r.status() < 400) {
      locations.push(r.headers()['location']);
    }
  });

  await page.goto(BASE + '/login?next=/profile');
  await setBanner(page, {
    title: '手順1a: /login?next=/profile からログインする',
    body: '期待: サイトの中のパス（/profile）なので、ログイン後に /profile へ移る',
  });
  await pause(page);
  await page.fill('input[name=email]', USER1.email);
  await page.fill('input[name=password]', USER1.password);
  await pause(page, 600);
  await Promise.all([page.waitForURL('**/profile'), page.click('button[type=submit]')]);
  const okA = new URL(page.url()).pathname === '/profile' && locations[0] === '/profile';
  record(name, '1a', okA, `url=${page.url()} Location=${locations[0]}`);
  await setBanner(page, {
    title: `手順1a の結果 ${okA ? '✅' : '❌'}: /profile に着いた`,
    body: `ログインの応答の Location ヘッダー: ${locations[0]}`,
  });
  await pause(page, 2200);

  await page.goto(BASE + '/logout');
  await page.goto(BASE + '/login?next=////evil.example/');
  await setBanner(page, {
    title: '手順1b: /login?next=////evil.example/ からログインする',
    body: '期待: / が4本の形はブラウザが別のサイトと読むので断られ、ログイン後は / （ホーム）へ移る',
  });
  await pause(page);
  await page.fill('input[name=email]', USER1.email);
  await page.fill('input[name=password]', USER1.password);
  await pause(page, 600);
  await Promise.all([page.waitForLoadState('load'), page.click('button[type=submit]')]);
  await page.waitForTimeout(500);
  const u = new URL(page.url());
  const okB = u.host === new URL(BASE).host && u.pathname === '/' && locations[1] === '/';
  record(name, '1b', okB, `url=${page.url()} Location=${locations[1]}`);
  await setBanner(page, {
    title: `手順1b の結果 ${okB ? '✅' : '❌'}: evil.example ではなく / に着いた`,
    body: `ログインの応答の Location ヘッダー: ${locations[1]}`,
    extra: `手順1c（page.on('response') で見た Location）: 1a → ${locations[0]} ／ 1b → ${locations[1]}`,
  });
  await finish(ctx, page, name);
}

// 2. プロフィール編集の長さ
async function flow2(browser) {
  const name = '02_profile_name_length';
  const { ctx, page } = await newPage(browser, name);
  await login(page, USER1, BASE + '/login');
  await page.goto(BASE + '/profile/edit');
  const before = await page.inputValue('#name');
  const longName = 'あ'.repeat(51);
  await setBanner(page, {
    title: '手順2: プロフィールの名前に51文字を入れて保存する',
    body: '期待: 「名前は50文字以内…」のエラーが出て、名前は変わらない',
    extra: `今の名前: ${before} ／ 入れる名前: 「あ」×51`,
  });
  await pause(page);
  await page.fill('#name', longName);
  await pause(page, 600);
  let status = 0;
  const [resp] = await Promise.all([
    page.waitForResponse((r) => r.url().includes('/profile/edit') && r.request().method() === 'POST'),
    page.click('button[type=submit]'),
  ]);
  status = resp.status();
  await page.waitForLoadState('load');
  const alertText = (await page.locator('.alert').allInnerTexts()).join(' / ');
  const okErr = status === 200 && alertText.includes('名前は50文字以内');
  await setBanner(page, {
    title: `手順2 の結果 ${okErr ? '✅' : '❌'}: エラーが出た（HTTP ${status}）`,
    body: `表示: ${alertText}`,
  });
  await pause(page, 2000);
  await page.goto(BASE + '/profile/edit');
  const after = await page.inputValue('#name');
  const okSame = after === before;
  record(name, '2', okErr && okSame, `status=${status} alert=${alertText} before=${before} after=${after}`);
  await setBanner(page, {
    title: `手順2 の確認 ${okSame ? '✅' : '❌'}: 読み直しても名前は「${after}」のまま`,
    body: `保存のときの表示: ${alertText}（HTTP ${status}）`,
  });
  await finish(ctx, page, name);
}

// 3. 管理者のユーザー編集
async function flow3(browser) {
  const name = '03_admin_edit_duplicate_name';
  const { ctx, page } = await newPage(browser, name);
  await login(page, ADMIN, BASE + '/login');
  await page.goto(BASE + '/users');
  // user2 の編集画面を一覧から探す
  const href = await page.evaluate(() => {
    const rows = [...document.querySelectorAll('tr')].filter((tr) => tr.innerText.includes('user2@example.com'));
    const a = rows.length && [...rows[0].querySelectorAll('a')].find((x) => /edit/.test(x.getAttribute('href')));
    return a ? a.getAttribute('href') : null;
  });
  await page.goto(BASE + (href || '/user/3/edit'));
  const before = await page.inputValue('#name');
  await setBanner(page, {
    title: '手順3: 管理者が user2 の名前を、別の人の名前「user1」に変える',
    body: '期待: 「このユーザー名は既に使用されています。」が出る。500 にならない',
    extra: `編集する人の今の名前: ${before}（${page.url()}）`,
  });
  await pause(page);
  await page.fill('#name', 'user1');
  await pause(page, 600);
  const [resp] = await Promise.all([
    page.waitForResponse((r) => /\/edit$/.test(new URL(r.url()).pathname) && r.request().method() === 'POST'),
    page.click('button[type=submit]'),
  ]);
  const status = resp.status();
  await page.waitForLoadState('load');
  const alertText = (await page.locator('.alert').allInnerTexts()).join(' / ');
  const ok = status === 200 && alertText.includes('このユーザー名は既に使用されています。');
  await setBanner(page, {
    title: `手順3 の結果 ${ok ? '✅' : '❌'}: HTTP ${status}、エラーの表示が出た`,
    body: `表示: ${alertText}`,
  });
  await pause(page, 1500);
  await page.goto(BASE + (href || '/user/3/edit'));
  const after = await page.inputValue('#name');
  record(name, '3', ok && after === before, `status=${status} alert=${alertText} before=${before} after=${after}`);
  await setBanner(page, {
    title: `手順3 の確認 ${ok && after === before ? '✅' : '❌'}: 読み直しても user2 の名前は「${after}」のまま`,
    body: `保存のときの表示: ${alertText}（HTTP ${status}）`,
  });
  await finish(ctx, page, name);
}

// 4. 検索
async function flow4(browser) {
  const name = '04_search';
  const { ctx, page } = await newPage(browser, name);
  await login(page, ADMIN, BASE + '/login');
  const lines = [];

  await setBanner(page, {
    title: '手順4a: /search/?date_to=9999-12-31 を開く',
    body: '期待: 200 で検索画面が出る（500 にならない）',
  });
  await pause(page, 1000);
  let r = await page.goto(BASE + '/search/?date_to=9999-12-31');
  const s1 = r.status();
  const ok1 = s1 === 200 && (await page.locator('h1').innerText()).includes('検索');
  lines.push(`4a ${ok1 ? '✅' : '❌'} HTTP ${s1}`);
  record(name, '4a', ok1, `status=${s1}`);
  await setBanner(page, {
    title: `手順4a の結果 ${ok1 ? '✅' : '❌'}: HTTP ${s1}、検索画面が出た`,
    body: `本文: ${(await page.locator('.container p').allInnerTexts()).join(' / ') || '（件数の表示）'}`,
  });
  await pause(page, 2000);

  await setBanner(page, {
    title: '手順4b: /search/?keyword=タスク&priority=abc を開く',
    body: '期待: 優先度に無い値なので検索はしない。フォームが出て結果は無し、500 にならない',
  });
  await pause(page, 1000);
  r = await page.goto(BASE + '/search/?keyword=' + encodeURIComponent('タスク') + '&priority=abc');
  const s2 = r.status();
  const rows2 = await page.locator('table tbody tr').count();
  const form2 = await page.locator('.container form input[name=keyword]').count();
  const msg2 = (await page.locator('.container p').allInnerTexts()).join(' / ');
  const ok2 = s2 === 200 && rows2 === 0 && form2 === 1;
  lines.push(`4b ${ok2 ? '✅' : '❌'} HTTP ${s2} 結果${rows2}行`);
  record(name, '4b', ok2, `status=${s2} rows=${rows2} msg=${msg2}`);
  await setBanner(page, {
    title: `手順4b の結果 ${ok2 ? '✅' : '❌'}: HTTP ${s2}、フォームあり、タスクの結果 ${rows2} 行`,
    body: `表示: ${msg2}`,
  });
  await pause(page, 2000);

  await setBanner(page, {
    title: '手順4c: ふつうにキーワード「タスク」で検索する',
    body: '期待: シードのタスク（タスク1・タスク2）が結果に出る',
  });
  await pause(page, 1000);
  r = await page.goto(BASE + '/search/?keyword=' + encodeURIComponent('タスク'));
  const s3 = r.status();
  const rows3 = await page.locator('table tbody tr').count();
  const msg3 = (await page.locator('.container p strong').allInnerTexts()).join('');
  const ok3 = s3 === 200 && rows3 > 0;
  lines.push(`4c ${ok3 ? '✅' : '❌'} HTTP ${s3} タスク${rows3}行`);
  record(name, '4c', ok3, `status=${s3} rows=${rows3} total=${msg3}`);
  await setBanner(page, {
    title: `手順4c の結果 ${ok3 ? '✅' : '❌'}: HTTP ${s3}、${msg3} 件見つかった（タスク ${rows3} 行）`,
    body: `まとめ: ${lines.join(' ／ ')}`,
  });
  await finish(ctx, page, name);
}

// 5. プロジェクトの削除
async function flow5(browser) {
  const name = '05_project_delete';
  const { ctx, page } = await newPage(browser, name);
  await login(page, ADMIN, BASE + '/login');
  await page.goto(BASE + '/projects/');
  const href = await page
    .locator('table a', { hasText: 'テストプロジェクト1' })
    .first()
    .getAttribute('href');
  await page.goto(BASE + href);
  const taskRows = await page.locator('table tbody tr').count();
  let dialogText = null;
  let accept = false;
  page.on('dialog', async (d) => {
    dialogText = d.message();
    if (accept) await d.accept();
    else await d.dismiss();
  });
  await setBanner(page, {
    title: '手順5: タスクのあるテストプロジェクト1の詳細で「削除」を押す（1回目はキャンセル）',
    body: '期待: 「このプロジェクトを、中のタスクも一緒に削除します。取り消せません。」の確かめが出る',
    extra: `このプロジェクトのタスク一覧: ${taskRows} 行`,
  });
  await pause(page);
  await page.click('form[action$="/delete/"] button');
  await page.waitForTimeout(800);
  const firstText = dialogText;
  const stayed = /\/projects\/\d+/.test(new URL(page.url()).pathname);
  await setBanner(page, {
    title: `手順5: 確かめのダイアログが出た ${firstText ? '✅' : '❌'}（キャンセルしたので詳細画面のまま: ${stayed ? '✅' : '❌'}）`,
    body: `ダイアログの文: ${firstText}`,
    extra: 'つぎに、もう一度「削除」を押して OK する。期待: プロジェクトとタスクが消える',
  });
  await pause(page, 2600);
  accept = true;
  await Promise.all([
    page.waitForURL((u) => /\/projects\/?$/.test(new URL(u).pathname), { timeout: 15000 }),
    page.click('form[action$="/delete/"] button'),
  ]);
  const okDialog = dialogText === 'このプロジェクトを、中のタスクも一緒に削除します。取り消せません。';
  const alertText = (await page.locator('.alert').allInnerTexts()).join(' / ');
  const stillListed = await page.locator('table a', { hasText: 'テストプロジェクト1' }).count();
  await setBanner(page, {
    title: `手順5 の結果 ${okDialog && stillListed === 0 ? '✅' : '❌'}: 一覧からテストプロジェクト1が消えた`,
    body: `ダイアログの文: ${dialogText}`,
    extra: `表示: ${alertText} ／ 一覧に残った数: ${stillListed}`,
  });
  await pause(page, 2200);
  const r = await page.goto(BASE + '/search/?keyword=' + encodeURIComponent('タスク'));
  const rows = await page.locator('table tbody tr').count();
  const t1 = await page.locator('table', { hasText: 'タスク1' }).count();
  const ok = okDialog && stillListed === 0 && r.status() === 200 && rows === 0;
  record(name, '5', ok, `dialog=${dialogText} alert=${alertText} listed=${stillListed} searchRows=${rows} t1=${t1}`);
  await setBanner(page, {
    title: `手順5 の確認 ${ok ? '✅' : '❌'}: 「タスク」で検索しても、消したプロジェクトのタスクは出ない（${rows} 行）`,
    body: `ダイアログの文: ${dialogText}`,
    extra: `削除前は手順4c で タスク1・タスク2 が出ていた。プロジェクト一覧にも残っていない（${stillListed}）`,
  });
  await finish(ctx, page, name);
}

// 6. プロジェクト一覧（/projects/）の「削除」
async function flow6(browser) {
  const name = '06_project_list_delete';
  const { ctx, page } = await newPage(browser, name);
  // テストプロジェクト2 は user1 が作り、タスク3 を持つ。一覧は自分がメンバーのプロジェクトだけを出すので user1 で入る
  await login(page, USER1, BASE + '/login');
  let r = await page.goto(BASE + '/search/?keyword=' + encodeURIComponent('タスク3'));
  const beforeRows = await page.locator('table tbody tr').count();
  const taskHref = await page.locator('table a', { hasText: 'タスク3' }).first().getAttribute('href').catch(() => null);
  await setBanner(page, {
    title: `手順6 の準備: 削除の前は「タスク3」で検索すると ${beforeRows} 行出る`,
    body: 'タスク3 はテストプロジェクト2 の中のタスク',
    extra: `タスク3 の URL: ${taskHref}`,
  });
  await pause(page, 1800);
  await page.goto(BASE + '/projects/');
  const row = page.locator('table tbody tr', { hasText: 'テストプロジェクト2' });
  let dialogText = null;
  let accept = false;
  page.on('dialog', async (d) => {
    dialogText = d.message();
    if (accept) await d.accept();
    else await d.dismiss();
  });
  await setBanner(page, {
    title: '手順6: プロジェクト一覧で、テストプロジェクト2 の行の「削除」を押す（1回目はキャンセル）',
    body: '期待: 「このプロジェクトを、中のタスクも一緒に削除します。取り消せません。」の確かめが出る',
  });
  await pause(page);
  await row.locator('form[action$="/delete/"] button').click();
  await page.waitForTimeout(800);
  const firstText = dialogText;
  const stayed = /\/projects\/?$/.test(new URL(page.url()).pathname) && (await row.count()) === 1;
  await setBanner(page, {
    title: `手順6: 確かめのダイアログが出た ${firstText ? '✅' : '❌'}（キャンセルしたので一覧に残っている: ${stayed ? '✅' : '❌'}）`,
    body: `ダイアログの文: ${firstText}`,
    extra: 'つぎに、もう一度「削除」を押して OK する。期待: プロジェクトとタスクが消える',
  });
  await pause(page, 2600);
  accept = true;
  await Promise.all([
    page.waitForResponse((x) => x.request().method() === 'POST' && x.url().includes('/delete/')),
    row.locator('form[action$="/delete/"] button').click(),
  ]);
  await page.waitForLoadState('load');
  const okDialog = dialogText === 'このプロジェクトを、中のタスクも一緒に削除します。取り消せません。';
  const alertText = (await page.locator('.alert').allInnerTexts()).join(' / ');
  const stillListed = await page.locator('table a', { hasText: 'テストプロジェクト2' }).count();
  await setBanner(page, {
    title: `手順6 の結果 ${okDialog && stillListed === 0 ? '✅' : '❌'}: 一覧からテストプロジェクト2 が消えた`,
    body: `ダイアログの文: ${dialogText}`,
    extra: `表示: ${alertText} ／ 一覧に残った数: ${stillListed}`,
  });
  await pause(page, 2200);
  r = await page.goto(BASE + '/search/?keyword=' + encodeURIComponent('タスク3'));
  const afterRows = await page.locator('table tbody tr').count();
  let taskStatus = null;
  if (taskHref) {
    const tr = await page.request.get(BASE + taskHref, { maxRedirects: 0 });
    taskStatus = tr.status();
  }
  const ok = okDialog && firstText === dialogText && stayed && stillListed === 0 && beforeRows > 0 && afterRows === 0 && taskStatus === 404;
  record(name, '6', ok, `dialog=${dialogText} alert=${alertText} listed=${stillListed} before=${beforeRows} after=${afterRows} task=${taskHref}:${taskStatus}`);
  await setBanner(page, {
    title: `手順6 の確認 ${ok ? '✅' : '❌'}: 「タスク3」で検索しても出ない（前 ${beforeRows} 行 → 今 ${afterRows} 行）`,
    body: `タスク3 の URL（${taskHref}）を開くと HTTP ${taskStatus}`,
    extra: `ダイアログの文: ${dialogText}`,
  });
  await finish(ctx, page, name);
}

// 07〜09 で使う。長い文字列をバナーで読める形にする
const desc = (s) => {
  const m = /^(.)\1*/.exec(s);
  const run = m ? m[0].length : 0;
  return run > 3 ? `「${s[0]}」×${run}${s.slice(run)}（${s.length}文字）` : `${s}（${s.length}文字）`;
};
const LEN_MSG = '名前は50文字以内、メールアドレスは120文字以内で入力してください。';

async function submitAndRead(page, pathRe) {
  const [resp] = await Promise.all([
    page.waitForResponse((r) => pathRe.test(new URL(r.url()).pathname) && r.request().method() === 'POST'),
    page.click('button[type=submit]'),
  ]);
  await page.waitForLoadState('load');
  const alertText = (await page.locator('.alert').allInnerTexts()).join(' / ');
  return { status: resp.status(), alertText };
}

// 7. プロフィール編集のメールと名前の長さ（ちょうどの長さは通り、1文字多いと断られる）
async function flow7(browser) {
  const name = '07_profile_email_length';
  const { ctx, page } = await newPage(browser, name);
  await login(page, USER1, BASE + '/login');
  const steps = [];
  const email120 = 'a'.repeat(108) + '@example.com';
  const email121 = 'a'.repeat(109) + '@example.com';
  const name50 = 'あ'.repeat(50);
  const name51 = 'あ'.repeat(51);

  async function trySave(step, field, value, expectOk, otherNote) {
    await page.goto(BASE + '/profile/edit');
    const before = await page.inputValue(field);
    await setBanner(page, {
      title: `手順${step}: プロフィールの${field === '#email' ? 'メールアドレス' : '名前'}に ${value.length} 文字を入れて保存する`,
      body: expectOk ? '期待: ちょうど上限なので保存され「プロフィールを更新しました。」が出る' : `期待: 1文字多いので「…${LEN_MSG.slice(-22)}」が出て、値は変わらない`,
      extra: `入れる値: ${desc(value)}${otherNote ? ' ／ ' + otherNote : ''}`,
    });
    await pause(page, 1100);
    await page.fill(field, value);
    await pause(page, 500);
    const { status, alertText } = await submitAndRead(page, /\/profile\/edit$/);
    const shown = expectOk
      ? alertText.includes('プロフィールを更新しました。') && new URL(page.url()).pathname === '/profile'
      : status === 200 && alertText.includes(LEN_MSG);
    await setBanner(page, {
      title: `手順${step} の結果 ${shown ? '✅' : '❌'}: HTTP ${status}（今は ${new URL(page.url()).pathname}）`,
      body: `表示: ${alertText}`,
    });
    await pause(page, 1500);
    await page.goto(BASE + '/profile/edit');
    const after = await page.inputValue(field);
    const okAfter = expectOk ? after === value : after === before;
    const ok = shown && okAfter;
    record(name, step, ok, `status=${status} alert=${alertText} sent=${value.length} before=${before.length} after=${after.length}`);
    steps.push(`${step} ${ok ? '✅' : '❌'}`);
    await setBanner(page, {
      title: `手順${step} の確認 ${ok ? '✅' : '❌'}: 読み直した${field === '#email' ? 'メールアドレス' : '名前'}は ${desc(after)}`,
      body: expectOk ? `送った値（${value.length}文字）と同じ` : `保存の前（${before.length}文字）のまま。送った ${value.length} 文字は入っていない`,
    });
    await pause(page, 1500);
  }

  await trySave('7a', '#email', email120, true);
  await trySave('7b', '#email', email121, false);
  await trySave('7c', '#name', name50, true);
  await trySave('7d', '#name', name51, false);
  await setBanner(page, {
    title: `手順7 のまとめ: ${steps.join(' ／ ')}`,
    body: `今のプロフィール: 名前 ${desc(await page.inputValue('#name'))}`,
    extra: `メールアドレス ${desc(await page.inputValue('#email'))}`,
  });
  await finish(ctx, page, name);
}

// 8. 管理者が別の人を編集するときの長さ
async function flow8(browser) {
  const name = '08_admin_edit_length';
  const { ctx, page } = await newPage(browser, name);
  await login(page, ADMIN, BASE + '/login');
  await page.goto(BASE + '/users');
  const href = await page.evaluate(() => {
    const rows = [...document.querySelectorAll('tr')].filter((tr) => tr.innerText.includes('user2@example.com'));
    const a = rows.length && [...rows[0].querySelectorAll('a')].find((x) => /edit/.test(x.getAttribute('href')));
    return a ? a.getAttribute('href') : null;
  });
  const editUrl = BASE + (href || '/user/3/edit');
  const steps = [];
  // 07 で user1 のメールを "a"×108+@example.com にしたので、重複の検査に当たらないよう c を使う
  const email120 = 'c'.repeat(108) + '@example.com';
  const email121 = 'c'.repeat(109) + '@example.com';
  const name50 = 'い'.repeat(50);
  const name51 = 'い'.repeat(51);

  async function trySave(step, values, expectOk) {
    await page.goto(editUrl);
    const before = { name: await page.inputValue('#name'), email: await page.inputValue('#email') };
    const what = Object.entries(values).map(([k, v]) => `${k === 'name' ? '名前' : 'メール'} ${desc(v)}`).join(' ／ ');
    await setBanner(page, {
      title: `手順${step}: 管理者が user2 を編集し、${Object.entries(values).map(([k, v]) => `${k === 'name' ? '名前' : 'メール'}に${v.length}文字`).join('・')}を入れて保存する`,
      body: expectOk ? '期待: ちょうど上限なので保存され「ユーザー情報を更新しました。」が出る' : `期待: 「${LEN_MSG}」が出て、値は変わらない`,
      extra: `入れる値: ${what}`,
    });
    await pause(page, 1100);
    for (const [k, v] of Object.entries(values)) await page.fill('#' + k, v);
    await pause(page, 500);
    const { status, alertText } = await submitAndRead(page, /\/edit$/);
    const shown = expectOk
      ? alertText.includes('ユーザー情報を更新しました。') && /^\/user\/\d+$/.test(new URL(page.url()).pathname)
      : status === 200 && alertText.includes(LEN_MSG);
    await setBanner(page, {
      title: `手順${step} の結果 ${shown ? '✅' : '❌'}: HTTP ${status}（今は ${new URL(page.url()).pathname}）`,
      body: `表示: ${alertText}`,
    });
    await pause(page, 1400);
    await page.goto(editUrl);
    const after = { name: await page.inputValue('#name'), email: await page.inputValue('#email') };
    const okAfter = expectOk
      ? Object.entries(values).every(([k, v]) => after[k] === v)
      : after.name === before.name && after.email === before.email;
    const ok = shown && okAfter;
    record(name, step, ok, `status=${status} alert=${alertText} after.name=${after.name}(${after.name.length}) after.email=${after.email.length}chars`);
    steps.push(`${step} ${ok ? '✅' : '❌'}`);
    await setBanner(page, {
      title: `手順${step} の確認 ${ok ? '✅' : '❌'}: 読み直すと ${expectOk ? '送った値が入っている' : '前の値のまま'}`,
      body: `名前 ${desc(after.name)}`,
      extra: `メール ${desc(after.email)}`,
    });
    await pause(page, 1400);
  }

  await trySave('8a', { name: name51 }, false);
  await trySave('8b', { email: email121 }, false);
  await trySave('8c', { name: name50, email: email120 }, true);
  await setBanner(page, {
    title: `手順8 のまとめ: ${steps.join(' ／ ')}`,
    body: `user2 の今の名前: ${desc(await page.inputValue('#name'))}`,
    extra: `メール: ${desc(await page.inputValue('#email'))}（${page.url()}）`,
  });
  await finish(ctx, page, name);
}

// 9. 登録画面のメールの長さ（RegistrationForm の Length(max=120)）
async function flow9(browser) {
  const name = '09_register_email_length';
  const { ctx, page } = await newPage(browser, name);
  // 07 で user1 のメールを "a"×108+@example.com にしたので、重複の検査に当たらないよう b を使う
  const email121 = 'b'.repeat(109) + '@example.com';
  const email120 = 'b'.repeat(108) + '@example.com';
  const pw = 'Regist123!';

  async function fillRegister(nm, em) {
    await page.fill('#name', nm);
    await page.fill('#email', em);
    await page.fill('#password', pw);
    await page.fill('#password_confirm', pw);
  }
  async function tryLogin(em) {
    await page.goto(BASE + '/login');
    await page.fill('input[name=email]', em);
    await page.fill('input[name=password]', pw);
    await Promise.all([page.waitForLoadState('load'), page.click('button[type=submit]')]);
    await page.waitForTimeout(300);
    return { path: new URL(page.url()).pathname, alert: (await page.locator('.alert').allInnerTexts()).join(' / ') };
  }

  await page.goto(BASE + '/register');
  await setBanner(page, {
    title: '手順9a: /register でメールアドレスに121文字を入れて登録する',
    body: '期待: 登録画面のまま、メールの欄に WTForms の長さのエラーが出る。ユーザーは作られない',
    extra: `名前: reg121 ／ メール: ${desc(email121)}`,
  });
  await pause(page, 1100);
  // メールの欄には Length(max=120) から maxlength="120" が付くので、ブラウザは121文字目を入れさせない。
  // サーバーの検査を見るため、欄の maxlength を外してから入れる（ブラウザを通さずに送るのと同じ）
  const maxlen = await page.getAttribute('#email', 'maxlength');
  await page.fill('#email', email121);
  const clipped = (await page.inputValue('#email')).length;
  await setBanner(page, {
    title: `手順9a の前置き: メールの欄は maxlength="${maxlen}" なので、ブラウザでは ${clipped} 文字で止まる`,
    body: 'サーバーの検査を見るため、欄の maxlength を外して121文字を入れる（ブラウザを通さずに送るのと同じ）',
    extra: `名前: reg121 ／ メール: ${desc(email121)}`,
  });
  await pause(page, 2000);
  await page.evaluate(() => document.getElementById('email').removeAttribute('maxlength'));
  await fillRegister('reg121', email121);
  const sentLen = (await page.inputValue('#email')).length;
  await pause(page, 500);
  let { status } = await submitAndRead(page, /\/register$/);
  const err = (await page.locator('#email ~ .text-danger').allInnerTexts()).join(' / ');
  const stayed = new URL(page.url()).pathname === '/register';
  const okA1 = status === 200 && stayed && err.length > 0;
  await setBanner(page, {
    title: `手順9a の結果 ${okA1 ? '✅' : '❌'}: HTTP ${status}、登録画面のまま（${new URL(page.url()).pathname}）`,
    body: `メールの欄のエラー: ${err}`,
    extra: `送ったメールは ${sentLen} 文字（ブラウザの maxlength="${maxlen}" では ${clipped} 文字で止まる）`,
  });
  await page.locator('#email').scrollIntoViewIfNeeded();
  await pause(page, 2200);
  const l1 = await tryLogin(email121);
  const okA2 = l1.path === '/login' && l1.alert.includes('正しくありません');
  record(name, '9a', okA1 && okA2 && clipped === 120 && sentLen === 121, `maxlength=${maxlen} clipped=${clipped} sent=${sentLen} status=${status} path=${stayed ? '/register' : page.url()} error=${err} login121=${l1.path} ${l1.alert}`);
  await setBanner(page, {
    title: `手順9a の確認 ${okA2 ? '✅' : '❌'}: その121文字のメールでログインすると断られる（ユーザーが作られていない）`,
    body: `表示: ${l1.alert}`,
  });
  await pause(page, 2000);

  await page.goto(BASE + '/register');
  await setBanner(page, {
    title: '手順9b: /register でメールアドレスに120文字を入れて登録する',
    body: '期待: 登録できて /login へ移り「アカウントが正常に作成されました。ログインしてください。」が出る',
    extra: `名前: reg120 ／ メール: ${desc(email120)}`,
  });
  await pause(page, 1100);
  await fillRegister('reg120', email120);
  await pause(page, 500);
  await Promise.all([page.waitForURL('**/login'), page.click('button[type=submit]')]);
  const flashB = (await page.locator('.alert').allInnerTexts()).join(' / ');
  const okB1 = new URL(page.url()).pathname === '/login' && flashB.includes('アカウントが正常に作成されました。');
  await setBanner(page, {
    title: `手順9b の結果 ${okB1 ? '✅' : '❌'}: /login へ移った`,
    body: `表示: ${flashB}`,
  });
  await pause(page, 2000);
  const l2 = await tryLogin(email120);
  const okB2 = l2.path === '/';
  record(name, '9b', okB1 && okB2, `flash=${flashB} login120=${l2.path} ${l2.alert}`);
  await setBanner(page, {
    title: `手順9b の確認 ${okB2 ? '✅' : '❌'}: その120文字のメールでログインできた（${l2.path}）`,
    body: `表示: ${l2.alert}`,
    extra: `9a ${okA1 && okA2 ? '✅' : '❌'}（121文字は作られない） ／ 9b ${okB1 && okB2 ? '✅' : '❌'}（120文字は作られる）`,
  });
  await finish(ctx, page, name);
}

(async () => {
  const browser = await chromium.launch();
  try {
    for (const f of [flow1, flow2, flow3, flow4, flow5, flow6, flow7, flow8, flow9]) await f(browser);
  } finally {
    await browser.close();
    fs.rmSync(RAW, { recursive: true, force: true });
    fs.writeFileSync(path.join(OUT, '..', 'results.json'), JSON.stringify(results, null, 2));
  }
})();
