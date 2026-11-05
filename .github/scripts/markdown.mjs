// Markdown の見出し構造を扱う純粋関数群。
// GitHub API や Actions ランタイムに依存しないため、そのまま node:test で検証できる。

// 行が「中身がある」とみなせるか。
// 空行・HTML コメント・テンプレートのプレースホルダ `[~ ... ~]`・
// 中身の無い箇条書き記号（`-` / `- [ ]` だけ）・見出し行・
// 「- ラベル：」や「- ラベル： 🔗」のようなラベルだけの箇条書きは未記入扱いにする。
const WORD_CHAR = /[0-9A-Za-zぁ-んァ-ヶ一-龠々ー]/;

export function isMeaningfulLine(line, inComment = false) {
  const text = line.trim();
  if (inComment) return { meaningful: false, stillInComment: !text.includes('-->') };
  if (text.includes('<!--') && !text.includes('-->')) {
    return { meaningful: false, stillInComment: true };
  }
  if (text.length === 0) return { meaningful: false, stillInComment: false };
  if (text.startsWith('<!--') && text.endsWith('-->')) {
    return { meaningful: false, stillInComment: false };
  }
  // テンプレートの記入例プレースホルダ
  if (/^\[~.*~\]$/.test(text)) return { meaningful: false, stillInComment: false };
  // 見出し行自体はセクションの中身として数えない
  if (/^#{1,6}\s/.test(text)) return { meaningful: false, stillInComment: false };
  // 記号だけの箇条書き行は未記入
  if (/^[-*+]\s*$/.test(text)) return { meaningful: false, stillInComment: false };
  if (/^[-*+]\s*\[[ xX]\]\s*$/.test(text)) return { meaningful: false, stillInComment: false };
  // 箇条書きで最後のコロンの後に文字が無い「ラベルだけ」の行は未記入
  // （例: `- 期待される挙動：` / `- 画面URL： 🔗`）
  if (/^[-*+]\s+/.test(text) && /[：:]/.test(text)) {
    const afterLastColon = text.split(/[：:]/).pop();
    if (!WORD_CHAR.test(afterLastColon)) {
      return { meaningful: false, stillInComment: false };
    }
  }
  return { meaningful: true, stillInComment: false };
}

// 本文を見出しセクションに分解する。全ての見出しがセクションになる。
// セクションの body には、自分より浅いか同じレベルの次の見出しが来るまでの全行が入る
// （深い見出しの行も含む）。つまり「## A」配下の「### B」は、
// B 自身のセクションと A の body の両方に現れる。
export function splitSections(body) {
  const lines = (body ?? '').split('\n');
  const sections = [];
  const open = [];
  const closeAt = (level) => {
    while (open.length && open[open.length - 1].level >= level) {
      sections.push(open.pop());
    }
  };
  for (let i = 0; i < lines.length; i++) {
    const m = lines[i].match(/^(#{1,6})\s+(.*)$/);
    if (m) {
      const level = m[1].length;
      closeAt(level);
      for (const s of open) s.body.push({ n: i + 1, text: lines[i] });
      open.push({ level, title: m[2].trim(), headingLine: i + 1, body: [] });
    } else {
      for (const s of open) s.body.push({ n: i + 1, text: lines[i] });
    }
  }
  closeAt(1);
  sections.sort((a, b) => a.headingLine - b.headingLine);
  return sections;
}

// セクションに実質的な記入があるか（HTML コメントの複数行は跨いで判定する）。
export function isSectionFilled(section) {
  let inComment = false;
  for (const { text } of section.body) {
    const r = isMeaningfulLine(text, inComment);
    inComment = r.stillInComment;
    if (r.meaningful) return true;
  }
  return false;
}

// 見出し名でセクションを探す。レベルは問わない（issue フォーム経由で 1 段深くなるため）。
export function findSection(sections, pattern) {
  return sections.find((s) => pattern.test(s.title));
}

// 本文中のコードフェンス（``` または ~~~）の内側かどうかを行ごとに判定する。
export function fenceMask(lines) {
  const mask = new Array(lines.length).fill(false);
  let inside = false;
  for (let i = 0; i < lines.length; i++) {
    if (/^\s*(```|~~~)/.test(lines[i])) {
      mask[i] = true;
      inside = !inside;
      continue;
    }
    if (inside) mask[i] = true;
  }
  return mask;
}
