import assert from 'node:assert/strict';
import test from 'node:test';
import {
  markerFor,
  renderScanComment,
  SCAN_MARKER_PREFIX,
  scanText,
} from './content-scan.mjs';

// 実際の秘密値に見えないよう、検出対象の形は連結で組み立てる。
const PRIVATE_KEY_LINE = '-----BEGIN ' + 'PRIVATE KEY-----';
const GITHUB_TOKEN = 'ghp_' + 'a1b2c3d4e5f6a1b2c3d4'.slice(0, 20);
const DB_URL = 'postgres' + '://user:pass@db.internal:5432/appdb';
const PERSONAL_EMAIL = 'tanaka.taro' + '@' + 'gmail.com';

function ids(hits) {
  return hits.map((h) => h.id);
}

test('scan: 秘密鍵ブロックを検出する', () => {
  const hits = scanText(`説明文\n${PRIVATE_KEY_LINE}\n続き`);
  assert.ok(ids(hits).includes('private-key-block'));
  const hit = hits.find((h) => h.id === 'private-key-block');
  assert.deepEqual(hit.lines, [2]);
});

test('scan: 既知形式トークンを検出する', () => {
  const hits = scanText(`token = ${GITHUB_TOKEN}`);
  assert.ok(ids(hits).includes('known-token-shape'));
});

test('scan: Bearer トークンを検出する', () => {
  const hits = scanText('Authorization: Bearer abcdef0123456789XYZ');
  assert.ok(ids(hits).includes('bearer-token'));
});

test('scan: APIキー・パスワードの代入を検出する', () => {
  const hits = scanText('api_key: abcdef012345\npassword = "secret999"');
  const hit = hits.find((h) => h.id === 'secret-assignment');
  assert.ok(hit);
  assert.equal(hit.count, 2);
});

test('scan: DB接続文字列を検出する', () => {
  const hits = scanText(`接続先は ${DB_URL} です`);
  assert.ok(ids(hits).includes('db-connection-string'));
});

test('scan: 顧客名と金額の併記を検出する', () => {
  const hits = scanText('株式会社サンプル との契約は 1,200,000円 です');
  assert.ok(ids(hits).includes('customer-with-amount'));
});

test('scan: 金額だけ・社名だけでは検出しない', () => {
  assert.equal(
    ids(scanText('見積は 1,200,000円 です')).includes('customer-with-amount'),
    false,
  );
  assert.equal(
    ids(scanText('株式会社サンプル は取引先です')).includes('customer-with-amount'),
    false,
  );
});

test('scan: 組織外メールを検出し ritmo.co.jp は許容する', () => {
  const text = `連絡先: ${PERSONAL_EMAIL} / admin@ritmo.co.jp / 123+n@users.noreply.github.com`;
  const hits = scanText(text);
  const hit = hits.find((h) => h.id === 'personal-email');
  assert.ok(hit);
  assert.equal(hit.count, 1);
});

test('scan: 例示ドメインは検出しない', () => {
  assert.deepEqual(scanText('test@example.com に送る'), []);
});

test('scan: 普通の文章は検出しない（緑）', () => {
  const body = [
    '## (Why?)',
    '問い合わせ対応を減らすためです。',
    '手順は app/routes/login.py を見てください。',
  ].join('\n');
  assert.deepEqual(scanText(body), []);
});

test('scan: 複数行の違反は行番号を全部返す', () => {
  const body = `Bearer abcdef0123456789AAA\n安全な行\nBearer abcdef0123456789BBB`;
  const hit = scanText(body).find((h) => h.id === 'bearer-token');
  assert.deepEqual(hit.lines, [1, 3]);
  assert.equal(hit.count, 2);
});

test('render: 当たった文字列そのものはコメントに出さない', () => {
  const secret = 'abc' + 'def0123456789XYZ';
  const body = `Authorization: Bearer ${secret}\n${PRIVATE_KEY_LINE}`;
  const comment = renderScanComment({ target: 'issue', hits: scanText(body) });
  assert.ok(comment.includes(SCAN_MARKER_PREFIX));
  assert.ok(!comment.includes(secret));
  assert.ok(!comment.includes(PRIVATE_KEY_LINE));
  assert.ok(comment.includes('| 規則 | 行 | 件数 |'));
});

test('render: 検出なしは OK 文面で目印が対象ごとに変わる', () => {
  const a = renderScanComment({ target: 'issue', hits: [] });
  const b = renderScanComment({ target: 'comment-123', hits: [] });
  assert.ok(a.includes(markerFor('issue')));
  assert.ok(b.includes(markerFor('comment-123')));
  assert.notEqual(markerFor('issue'), markerFor('comment-123'));
});
