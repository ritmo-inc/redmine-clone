import assert from 'node:assert/strict';
import test from 'node:test';
import {
  fenceMask,
  findSection,
  isMeaningfulLine,
  isSectionFilled,
  splitSections,
} from './markdown.mjs';

test('splitSections: 見出しごとに本文行をまとめる', () => {
  const body = [
    '前置き',
    '## (Why?) なぜ',
    '理由です',
    '### 詳細',
    '- 項目',
    '## (Else) その他',
    '共有です',
  ].join('\n');
  const sections = splitSections(body);
  // 深い見出しも自分のセクションを持ち、かつ浅いセクションの本文にも残る
  assert.equal(sections.length, 3);
  assert.equal(sections[0].title, '(Why?) なぜ');
  assert.equal(sections[0].headingLine, 2);
  assert.deepEqual(
    sections[0].body.map((l) => l.text),
    ['理由です', '### 詳細', '- 項目'],
  );
  assert.equal(sections[1].title, '詳細');
  assert.deepEqual(
    sections[1].body.map((l) => l.text),
    ['- 項目'],
  );
  assert.equal(sections[2].title, '(Else) その他');
});

test('isMeaningfulLine: 空・コメント・プレースホルダ・記号だけは未記入', () => {
  assert.equal(isMeaningfulLine('').meaningful, false);
  assert.equal(isMeaningfulLine('   ').meaningful, false);
  assert.equal(isMeaningfulLine('<!-- コメント -->').meaningful, false);
  assert.equal(isMeaningfulLine('[~ 理由がはっきりすれば質が上がる ~]').meaningful, false);
  assert.equal(isMeaningfulLine('-').meaningful, false);
  assert.equal(isMeaningfulLine('- [ ]').meaningful, false);
  assert.equal(isMeaningfulLine('- [x]  ').meaningful, false);
  assert.equal(isMeaningfulLine('- [ ] 完了の定義').meaningful, true);
  assert.equal(isMeaningfulLine('本文です').meaningful, true);
});

test('isMeaningfulLine: 見出し行とラベルだけの箇条書きは未記入', () => {
  assert.equal(isMeaningfulLine('### 発生した事象の説明').meaningful, false);
  assert.equal(isMeaningfulLine('- 期待される挙動：').meaningful, false);
  assert.equal(isMeaningfulLine('- 画面URL： 🔗').meaningful, false);
  assert.equal(isMeaningfulLine('- 該当ファイルパス： app/x.py').meaningful, true);
  assert.equal(isMeaningfulLine('- 朝日ユーザーでログインできる').meaningful, true);
});

test('isSectionFilled: 複数行 HTML コメントだけのセクションは未記入', () => {
  const [section] = splitSections('## 概要\n<!--\nコメント\n-->\n');
  assert.equal(isSectionFilled(section), false);
});

test('isSectionFilled: プレースホルダだけのセクションは未記入', () => {
  const [section] = splitSections('## (Why?)\n[~ 埋めてね ~]\n- \n');
  assert.equal(isSectionFilled(section), false);
});

test('isSectionFilled: 1行でも実質行があれば記入済み', () => {
  const [section] = splitSections('## 概要\n- [ ] 定義A\n');
  assert.equal(isSectionFilled(section), true);
});

test('findSection: 見出しレベルが違っても見出し名で拾う', () => {
  const sections = splitSections('### (Why?) なぜ\n本文\n');
  const found = findSection(sections, /\(Why\s*\?\)/i);
  assert.equal(found.title, '(Why?) なぜ');
});

test('fenceMask: コードフェンス内を true にする', () => {
  const lines = ['前', '```', 'code', '```', '後'];
  assert.deepEqual(fenceMask(lines), [false, true, true, true, false]);
});
