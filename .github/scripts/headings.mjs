// issue フォームから作られた本文は見出しが 1 段深い（###, #### …）ため、
// 作成直後に 1 段ずつ浅くする。コードフェンス内は触らない。
import { fenceMask } from './markdown.mjs';

// 戻り値: 変換後本文。変更が無いときは null。
export function demoteHeadings(body) {
  if (!body) return null;
  const lines = body.split('\n');
  const fenced = fenceMask(lines);
  let changed = false;
  const out = lines.map((line, i) => {
    if (fenced[i]) return line;
    if (/^####\s/.test(line)) {
      changed = true;
      return line.replace(/^####/, '###');
    }
    if (/^###\s/.test(line)) {
      changed = true;
      return line.replace(/^###/, '##');
    }
    return line;
  });
  return changed ? out.join('\n') : null;
}
