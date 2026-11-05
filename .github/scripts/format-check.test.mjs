import assert from 'node:assert/strict';
import test from 'node:test';
import {
  checkIssueBody,
  checkPrBody,
  FORMAT_MARKER,
  renderFormatComment,
} from './format-check.mjs';

const VALID_ISSUE = [
  '<aside>',
  '💡 エンジニアレベルの説明はHow To?に記載しましょう。',
  '</aside>',
  '',
  '## (Why?)なぜ、このタスクをやるのか？',
  'ユーザーの問い合わせが増えているためです。',
  '',
  '## (How To ?) やり方の指定があるか？',
  '- 該当ファイルパス： app/routes/login.py',
  '',
  '## (Complete!) 完成の定義(箇条書き)',
  '- [ ] 朝日ユーザーでログインできるようになっている',
  '',
  '## (Else) その他共有事項',
  'なし',
].join('\n');

// issue フォーム経由で 1 段深くなった形でも必須見出しを拾えること
const VALID_ISSUE_DEEP = VALID_ISSUE.replace(/^## /gm, '### ');

const VALID_PR = [
  '## Issue リンク / Link to Issue',
  'close #12',
  '',
  '### 概要',
  'ログイン周りのバグを直しました。',
  '',
  '### 変更内容',
  '- app/routes/login.py の判定を修正',
  '',
  '### 見て欲しいポイント',
  '- [ ] 認証ロジック',
  '',
  '### PR チェックポイント',
  '- [ ] タイトルに番号があるか',
].join('\n');

test('issue: 必須見出しがそろって記入あれば合格', () => {
  assert.deepEqual(checkIssueBody(VALID_ISSUE), []);
});

test('issue: 見出しが 1 段深い（フォーム由来）でも合格', () => {
  assert.deepEqual(checkIssueBody(VALID_ISSUE_DEEP), []);
});

test('issue: 必須見出しが無い本文は不合格', () => {
  const findings = checkIssueBody('よろしくお願いします。');
  assert.equal(findings.length, 3);
  assert.ok(findings.every((f) => f.check === 'issue-missing-section'));
});

test('issue: 見出しだけ・中身なしは不合格', () => {
  const body = [
    '## (Why?) なぜ',
    '## (How To ?) やり方',
    '- ',
    '## (Complete!) 定義',
    '[~ 埋めてください ~]',
  ].join('\n');
  const findings = checkIssueBody(body);
  assert.equal(findings.length, 3);
  assert.ok(findings.every((f) => f.check === 'issue-empty-section'));
});

test('issue: 一部だけ欠けた本文は欠けた分だけ指摘', () => {
  const body = [
    '## (Why?) なぜ',
    '理由です。',
    '## (Complete!) 定義',
    '- [ ] できること',
  ].join('\n');
  const findings = checkIssueBody(body);
  assert.equal(findings.length, 1);
  assert.equal(findings[0].label, '(How To ?)');
});

test('PR: 必須項目がそろえば合格', () => {
  assert.deepEqual(checkPrBody(VALID_PR), []);
});

test('PR: Refs #番号 でも合格', () => {
  const body = VALID_PR.replace('close #12', 'Refs #99');
  assert.deepEqual(checkPrBody(body), []);
});

test('PR: close # に番号が無いテンプレのままは不合格', () => {
  const body = VALID_PR.replace('close #12', 'close #');
  const findings = checkPrBody(body);
  assert.equal(findings.length, 1);
  assert.equal(findings[0].check, 'pr-missing-issue-link');
});

test('PR: 概要が空・変更内容なし・リンクなしは3件', () => {
  const body = [
    '## Issue リンク / Link to Issue',
    'close #',
    '### 概要',
    '<!-- 書いてください -->',
    '### 見て欲しいポイント',
    '- [ ]',
  ].join('\n');
  const findings = checkPrBody(body);
  assert.equal(findings.length, 3);
  const checks = findings.map((f) => f.check).sort();
  assert.deepEqual(checks, [
    'pr-empty-section',
    'pr-missing-issue-link',
    'pr-missing-section',
  ]);
});

test('renderFormatComment: 不合格は件数と項目を出し目印が入る', () => {
  const findings = checkIssueBody('本文のみ');
  const comment = renderFormatComment({ kind: 'issue', findings });
  assert.ok(comment.includes(FORMAT_MARKER));
  assert.ok(comment.includes('3 件'));
  assert.ok(comment.includes('(Why?)'));
});

test('renderFormatComment: 合格時は OK 文面', () => {
  const comment = renderFormatComment({ kind: 'pr', findings: [] });
  assert.ok(comment.includes(FORMAT_MARKER));
  assert.ok(comment.includes('✅'));
});
