# 教材の画面の画像を撮り直す道具（作者用）

教材 `material/30days-curriculum/screenshots/dayNN/*.png` のうち「ブラウザに出たこのアプリの画面」を、
その Day の終わりのコード（reader-tree の tag `day-NN-end`）で撮り直す。デザイン（`app/static/tokens.css` やテンプレート）を
変えたら、reader-tree を組み直してからここで撮り直す。

## 前提

- `build/reader-tree.git` と `build/reader-tree/.venv`（`material/_meta/roadmap.md` の手順で作る）
- Playwright（`require('playwright')` が動くこと）
- 日本語のフォント。Linux のコンテナには中国語の字形のフォント（WenQuanYi など）しか無いことがあり、そのまま撮ると日本語が中国語の字形で写る。
  撮る前に次を打つ（`scripts/screenshots/fonts.conf` は、日本語を Noto Sans CJK JP で描くように並べる設定）:
  ```bash
  apt-get install -y fonts-noto-cjk
  mkdir -p ~/.config/fontconfig && cp scripts/screenshots/fonts.conf ~/.config/fontconfig/fonts.conf && fc-cache -f
  fc-match "sans-serif:lang=ja"   # Noto Sans CJK JP と出れば撮ってよい
  ```

## 使い方

```bash
node scripts/screenshots/shoot.js scripts/screenshots/scenarios/day06-14.js          # その範囲を全部
node scripts/screenshots/shoot.js scripts/screenshots/scenarios/day21-25.js day22/   # パスの一部で絞り込む
```

1 枚ごとに、tag からツリーを取り出し（`build/shots/trees/` にキャッシュ。デザインを変えたら消す）、空の SQLite に
`flask db upgrade`、シナリオの `setup`（python）でデータを入れ、`flask run` して Playwright で操作して撮る。

| シナリオ | 範囲 |
|---|---|
| `day06-14.js` | Day06〜14 の画面（21枚） |
| `day15-20.js` | Day15〜20（18枚） |
| `day21-25.js` | Day21〜25（22枚） |
| `day26-30-tour.js` | Day26〜30、Day01 の完成品ツアーの6枚、Day30 の着せ替え（`patch` で accent の4行を青緑にした写しで撮る） |

撮らない画像: ターミナル・VS Code・flask shell・git の画面と、Flask/Werkzeug の既定のエラー画面（デザインと関係ない）。

撮ったら画像を目で見て、元と同じ場面か（データ・知らせ・ログインしている人）を確かめる。日付は撮った日になるので、
本文や alt に日付を書いた所があれば合わせる。
