# 教材の PDF を作る道具（作者用）

教材 `material/30days-curriculum/` の Day 01〜30 と付録 2 本を PDF にして、1 本の ZIP（`dist/redmine-clone-textbook.zip`）にまとめる。
販売サイト（course-library）は、この ZIP を `releases/redmine-clone/<version>/redmine-clone-textbook.zip` から配る。
R2 への置き方は `.github/workflows/deploy-r2.yml`（ソースの ZIP と同じ版の prefix に、先に教材の ZIP、あとでソースの ZIP を置く）。

## 手元で作る

```bash
npm ci                    # playwright と mermaid（どちらも package.json に版を固定）
make textbook-export      # PDF を作り、ZIP にして、ZIP の中身を検査する（約 1〜2 分）
```

できるもの:

| パス | 中身 |
|---|---|
| `dist/textbook/day01.pdf` … `day30.pdf`、`appendix_01.pdf`、`appendix_02.pdf` | 1 本ずつの PDF（名前は ASCII。日本語の名前は Windows で ZIP が文字化けするため） |
| `dist/redmine-clone-textbook.zip` | 上の 32 本。ファイル名順・更新日時固定・`TZ=UTC zip -X -q` で固める |

`dist/` は gitignore 済み。1 本だけ試すときは `node scripts/textbook/build_textbook.mjs --only day04`（ZIP は作らず `dist/textbook/` に出す）。
できた ZIP だけを検査し直すときは `npm run verify:textbook`。

## 要るもの

| 道具 | 用途 | Ubuntu での入れ方 |
|---|---|---|
| Node 22（`.node-version`） | スクリプトの実行 | `actions/setup-node` など |
| pandoc | Markdown → 単体の HTML5（画像は埋め込む） | `sudo apt-get install pandoc` |
| Playwright の Chromium | mermaid を SVG にして PDF へ出す | `npx playwright install --with-deps chromium` |
| 日本語フォント Noto Sans CJK JP | 本文のフォント（PDF に埋め込まれる） | `sudo apt-get install fonts-noto-cjk` |
| poppler-utils | 検査（`pdfinfo`・`pdftotext`・`pdffonts`） | `sudo apt-get install poppler-utils` |

日本語の字形を揃えるため、`scripts/screenshots/README.md` の「前提」と同じ fontconfig を入れておく
（`cp scripts/screenshots/fonts.conf ~/.config/fontconfig/fonts.conf && fc-cache -f`）。
Playwright が自分の版の Chromium を見つけられない環境（別の場所に入れたものを使うとき）は、
環境変数 `TEXTBOOK_CHROMIUM` に実行ファイルのパスを渡す。

## 止まる条件

作るとき（どれも exit 1）:

- pandoc が無い、日本語フォントが無い
- どれかの教材が pandoc で変換できない（警告も失敗として扱う）
- 参照している画像が無い、ブラウザで読み込めない画像がある
- ` ```mermaid ` のブロックが SVG にならない（構文エラーを含む）
- PDF が空

検査（`--verify`、違えば ZIP を消して exit 1）:

- ZIP のエントリが、期待する 32 個の名前とちょうど同じ
- どの PDF も 1 ページ以上ある
- `pdffonts` に Noto Sans CJK が埋め込まれている
- `pdftotext` の本文に `flowchart`（後ろに空白）・`sequenceDiagram` `erDiagram` `graph TD` `classDiagram` が行頭で残っていない
- その Day の H1 の見出しが本文にある

## 仕組みの注意

- コードブロックは `white-space: pre-wrap` で紙の幅に折り返す。pandoc の構文ハイライトが印刷時に付ける字下げは `print.css` で消している。
- mermaid は `node_modules/mermaid/dist/mermaid.min.js` をページへ注入して描く（`securityLevel: 'strict'`）。外部のネットワークには出ない。
- 辺のラベルに丸括弧を書くときは `|"validate()"|` のように `"` で囲む決まりで、囲んでいないと mermaid が構文エラーにする。
  スクリプトは教材の mermaid を書き換えず、構文エラーはそのまま組版の失敗にする（PDF だけ直すと VS Code や GitHub で見る図が壊れたまま残るため）。
  Day 27 の図は #212 で教材の側を直した。
- PDF の中身には作った時刻が入るので、ZIP のバイト列は毎回変わる。固定しているのは ZIP の梱包（順序・更新日時・属性）。
