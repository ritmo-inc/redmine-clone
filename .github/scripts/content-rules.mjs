// 公開内容チェック（B）の規則一覧。
// 依頼元から禁止語の一覧を受け取ったら CUSTOM_WORDS に足すだけでよい。
// 規則の本体をリポジトリ内に置くことは issue #143 で許可済み（非公開リポのため）。
// ただし実際の秘密値そのものはここにも書かない。

// 検出してはいけないメールアドレスの例外ドメイン。
// 組織ドメインと、明らかに例示・自動生成のドメインは許容する。
export const ALLOWED_EMAIL_DOMAINS = [
  'ritmo.co.jp',
  'users.noreply.github.com',
  'noreply.github.com',
  'example.com',
  'example.org',
  'example.net',
];

// 依頼元指定の禁止語（未提供のため空。語句は完全一致・大文字小文字無視で判定する）。
export const CUSTOM_WORDS = [];

// 文字列パターンの規則。re は本文全体に multiline 適用する。
export const PATTERN_RULES = [
  {
    id: 'private-key-block',
    label: '秘密鍵ブロック（BEGIN PRIVATE KEY）',
    re: /-----BEGIN [A-Z0-9 ]*PRIVATE KEY( BLOCK)?-----/,
  },
  {
    id: 'known-token-shape',
    label: '既知形式のトークン（GitHub/AWS/OpenAI/Slack 等）',
    re: /\b(ghp_[A-Za-z0-9]{20,}|gho_[A-Za-z0-9]{20,}|ghu_[A-Za-z0-9]{20,}|ghs_[A-Za-z0-9]{20,}|ghr_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{22,}|sk-[A-Za-z0-9_-]{20,}|xox[bapors]-[A-Za-z0-9-]{10,}|AKIA[0-9A-Z]{16})\b/,
  },
  {
    id: 'bearer-token',
    label: 'Bearer トークン',
    re: /\bBearer\s+[A-Za-z0-9._~+/=-]{16,}/,
  },
  {
    id: 'secret-assignment',
    label: 'APIキー・シークレット・トークン・パスワードの代入',
    re: /\b(?:api[_-]?key|apikey|secret|access[_-]?token|auth[_-]?token|password|passwd|pwd)\b\s*[:=]\s*['"]?[^\s'"]{8,}/i,
  },
  {
    id: 'db-connection-string',
    label: 'データベース接続文字列',
    re: /\b(?:postgres(?:ql)?|mysql|mariadb|mongodb(?:\+srv)?|redis|amqp):\/\/[^\s'"`)]+/i,
  },
];

// 顧客名と金額の併記は「同じ行に会社名っぽい語と金額っぽい語があるか」で簡易判定する。
export const COMPANY_PATTERN =
  /株式会社|有限会社|合同会社|（株）|\(株\)|㈱|\b(?:Corp|Inc|Ltd|LLC)\b/;
// 末尾の \b は日本語文字の直後では効かないため、英数字の後続だけを否定先読みで弾く。
export const AMOUNT_PATTERN =
  /[¥￥$]\s?[\d,]+(?:\.\d+)?|[\d,]+(?:\.\d+)?\s?(?:万?円|ドル|USD|JPY)(?![A-Za-z0-9])/;

// メールアドレスの抽出用。許可ドメイン以外を検出する。
export const EMAIL_PATTERN = /[\w.+-]+@([\w-]+\.)+[A-Za-z]{2,}/g;

export function isAllowedEmail(address) {
  const domain = address.split('@').pop().toLowerCase();
  return ALLOWED_EMAIL_DOMAINS.some(
    (d) => domain === d || domain.endsWith(`.${d}`),
  );
}
