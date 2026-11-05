import assert from 'node:assert/strict';
import test from 'node:test';
import { demoteHeadings } from './headings.mjs';

test('demoteHeadings: ### を ## に、#### を ### に下げる', () => {
  const body = '### 項目A\n#### 項目B\n## 変わらない\n##### そのまま\n';
  assert.equal(
    demoteHeadings(body),
    '## 項目A\n### 項目B\n## 変わらない\n##### そのまま\n',
  );
});

test('demoteHeadings: 変化が無ければ null', () => {
  assert.equal(demoteHeadings('## 見出し\n本文\n'), null);
  assert.equal(demoteHeadings(''), null);
  assert.equal(demoteHeadings(null), null);
});

test('demoteHeadings: コードフェンス内の ### は触らない', () => {
  const body = '### 外\n```\n### コメント例\n```\n';
  assert.equal(demoteHeadings(body), '## 外\n```\n### コメント例\n```\n');
});

test('demoteHeadings: 行頭以外の ### は触らない', () => {
  const body = '説明 ### 内の文字\n### 見出し\n';
  assert.equal(demoteHeadings(body), '説明 ### 内の文字\n## 見出し\n');
});
