// 公開内容チェック（B）のスキャン本体。
// 検出した文字列そのものはコメントに書かず、「規則・行番号・件数」だけを返す。
import {
  AMOUNT_PATTERN,
  COMPANY_PATTERN,
  CUSTOM_WORDS,
  EMAIL_PATTERN,
  isAllowedEmail,
  PATTERN_RULES,
} from './content-rules.mjs';

// 目印コメントの識別子。対象ごとに suffix を付けて区別する
// （issue 本文・各コメント・PR 本文で別々の目印コメントを持つ）。
export const SCAN_MARKER_PREFIX = '<!-- public-content-scan:';

function lineNumberAt(text, index) {
  let n = 1;
  for (let i = 0; i < index; i++) {
    if (text.charCodeAt(i) === 10) n++;
  }
  return n;
}

function escapeRegExp(s) {
  return s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
}

// 戻り値: [{ id, label, lines: [1始まりの行番号…], count }]
export function scanText(text) {
  const body = text ?? '';
  const hits = new Map();
  const add = (rule, line) => {
    const entry = hits.get(rule.id) ?? { id: rule.id, label: rule.label, lines: [] };
    if (!entry.lines.includes(line)) entry.lines.push(line);
    hits.set(rule.id, entry);
  };

  for (const rule of PATTERN_RULES) {
    const re = new RegExp(rule.re.source, rule.re.flags + 'g');
    let m;
    while ((m = re.exec(body)) !== null) {
      add(rule, lineNumberAt(body, m.index));
      if (m.index === re.lastIndex) re.lastIndex++;
    }
  }

  // 顧客名＋金額の併記は行単位で判定する
  body.split('\n').forEach((line, i) => {
    if (COMPANY_PATTERN.test(line) && AMOUNT_PATTERN.test(line)) {
      add({ id: 'customer-with-amount', label: '顧客名と金額の併記' }, i + 1);
    }
  });

  // 許可ドメイン以外のメールアドレス
  const emailRe = new RegExp(EMAIL_PATTERN.source, 'g');
  let m;
  while ((m = emailRe.exec(body)) !== null) {
    if (!isAllowedEmail(m[0])) {
      add({ id: 'personal-email', label: '組織外メールアドレス' }, lineNumberAt(body, m.index));
    }
  }

  // 依頼元指定の禁止語
  for (const word of CUSTOM_WORDS) {
    const re = new RegExp(escapeRegExp(word), 'gi');
    while ((m = re.exec(body)) !== null) {
      add({ id: 'custom-word', label: '指定禁止語' }, lineNumberAt(body, m.index));
      if (m.index === re.lastIndex) re.lastIndex++;
    }
  }

  return [...hits.values()].map((h) => ({
    ...h,
    lines: h.lines.sort((a, b) => a - b),
    count: h.lines.length,
  }));
}

// 目印コメントの識別子を対象に合わせて組み立てる。
export function markerFor(target) {
  return `${SCAN_MARKER_PREFIX}${target} -->`;
}

// hits をコメント本文に変換する。当たった文字列そのものは出さない。
export function renderScanComment({ target, hits }) {
  const marker = markerFor(target);
  if (hits.length === 0) {
    return `${marker}\n✅ 公開内容チェックで問題は検出されませんでした。`;
  }
  const total = hits.reduce((n, h) => n + h.count, 0);
  const rows = hits.map(
    (h) => `| ${h.label} | ${h.lines.join(', ')} | ${h.count} |`,
  );
  return [
    marker,
    `⚠️ 公開内容チェックで ${total} 件検出しました（対象: ${target}）。`,
    '該当部分はリポジトリ外に出せない内容の可能性があります。本文を直すとこのコメントが更新されます。',
    '',
    '| 規則 | 行 | 件数 |',
    '| --- | --- | --- |',
    ...rows,
  ].join('\n');
}
