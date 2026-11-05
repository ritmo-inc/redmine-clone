// issue / PR 本文の書き方チェック（A）。
// 判定は文字規則のみ。AI も外部サービスも使わない。
import { findSection, isSectionFilled, splitSections } from './markdown.mjs';

// 目印コメントの識別子。同じコメントを探して更新するために使う。
export const FORMAT_MARKER = '<!-- writing-format-check -->';

// 機械が自動で作る issue を検査対象から外すためのラベル。
// アラート連携などを将来入れたらここに足す。
export const SKIP_ISSUE_LABELS = ['dependencies'];

// issue テンプレート（.github/ISSUE_TEMPLATE/*.md）の必須見出し。
// (Else) は任意なので含めない。
export const ISSUE_REQUIRED_SECTIONS = [
  { id: 'why', label: '(Why?)', pattern: /\(Why\s*\?\)/i },
  { id: 'how-to', label: '(How To ?)', pattern: /\(How\s*To\s*\?\)/i },
  { id: 'complete', label: '(Complete!)', pattern: /\(Complete\s*!\)/i },
];

// PR テンプレート（.github/pull_request_template.md）の必須見出し。
export const PR_REQUIRED_SECTIONS = [
  { id: 'summary', label: '概要', pattern: /概要/ },
  { id: 'changes', label: '変更内容', pattern: /変更内容/ },
];

// 「関連Issue」は見出しではなく Closes #番号 / Refs #番号 の記法で判定する。
export const ISSUE_LINK_PATTERN =
  /\b(?:close[sd]?|fix(?:e[sd])?|resolve[sd]?|refs?)\s*#\d+/i;

// 戻り値: [{ check, label, line }] — 空なら合格。
export function checkIssueBody(body) {
  const sections = splitSections(body ?? '');
  const findings = [];
  for (const req of ISSUE_REQUIRED_SECTIONS) {
    const section = findSection(sections, req.pattern);
    if (!section) {
      findings.push({ check: 'issue-missing-section', label: req.label, line: null });
    } else if (!isSectionFilled(section)) {
      findings.push({
        check: 'issue-empty-section',
        label: req.label,
        line: section.headingLine,
      });
    }
  }
  return findings;
}

export function checkPrBody(body) {
  const text = body ?? '';
  const sections = splitSections(text);
  const findings = [];
  for (const req of PR_REQUIRED_SECTIONS) {
    const section = findSection(sections, req.pattern);
    if (!section) {
      findings.push({ check: 'pr-missing-section', label: req.label, line: null });
    } else if (!isSectionFilled(section)) {
      findings.push({
        check: 'pr-empty-section',
        label: req.label,
        line: section.headingLine,
      });
    }
  }
  if (!ISSUE_LINK_PATTERN.test(text)) {
    findings.push({
      check: 'pr-missing-issue-link',
      label: '関連Issue（Closes #番号 または Refs #番号）',
      line: null,
    });
  }
  return findings;
}

// findings をコメント本文に変換する。kind は 'issue' か 'pr'。
export function renderFormatComment({ kind, findings }) {
  const name = kind === 'issue' ? 'issue' : 'PR';
  if (findings.length === 0) {
    return `${FORMAT_MARKER}\n✅ ${name} の書き方チェックはすべて通っています。`;
  }
  const rows = findings.map((f) => {
    const where = f.line ? `（${f.line} 行目あたり）` : '';
    return `- ${f.label} の記入が見つかりません${where}`;
  });
  return [
    FORMAT_MARKER,
    `❌ ${name} の書き方チェックで ${findings.length} 件の不足があります。`,
    '',
    ...rows,
    '',
    '本文を直すとこのコメントが更新されます。',
  ].join('\n');
}
