<!-- AUTO-GENERATED from AGENTS.md by scripts/sync-ai-rules.sh -->
<!-- DO NOT HAND-EDIT — changes will be overwritten on next sync -->
<!-- To update: edit AGENTS.md, then run: bash scripts/sync-ai-rules.sh -->

# redmine-clone — Gemini Code Assist スタイルガイド

## レビュー言語

- すべてのレビューコメントは **日本語** で記述してください

---

<!-- ===== AGENTS.md CONTENT (auto-synced) ===== -->

# redmine-clone

> **起動条件:** redmine-clone の作業は、必ず cwd=/home/user/redmine-clone で起動したセッションで行う。
> 親ディレクトリから起動したセッションや `--add-dir` で足したセッションでは、このファイルは**セッション開始時には**
> 読み込まれない（`material/_meta/agents-canary.md` の実測。測ったのは開始時の読み込みだけ）。親ディレクトリから
> 起動した場合は、redmine-clone のファイルを Read した時点で遅れて読み込まれる経路があるが、それより前の作業には
> このファイルのルールが効かない。読み込まれないまま書くと、教材のルールとフックを外れる。

> **最初に読むもの:** `.agents/skills/course-mission/SKILL.md`（目的・完了の定義・ユーザーの決定・制約・次の一手の選び方）と
> `material/_meta/roadmap.md`（今どこにいて、次に何をするか）。「続けて」「次なにやる」だけの指示や指示が無いときは、
> この2つで次の作業を選んで始める。教材を仕上げる作業の次の一手は roadmap.md で決める（下の GitHub Project 盤は、
> ユーザーに頼まれたとき以外は読むだけにする）。作業単位が終わったら roadmap.md を書き直して commit する。

- 常に日本語で会話する
- 常に[prompt](prompt/prompt.md) に従うこと
- 常にプロジェクトの`material/30days-curriculum`ディレクトリの教材を前提に作業する

# 🔴 Critical Checklist (絶対遵守)

**回答前に必ず以下の項目をセルフチェックし、1つでも違反があれば修正してから出力すること。**

1.  **[No Delegation] ユーザーに作業を依頼していないか？**
    - ❌ 「確認してください」「実行してください」
    - ✅ MCP/コマンドを使って自分で確認・実行した結果のみを報告する。
2.  **[No Guessing] 推測で語っていないか？**
    - ❌ 「おそらく動くはずです」
    - ✅ `grep`, `cat` で事実を確認し、根拠を示す。
3.  **[No Error Suppression] エラーを隠蔽していないか？**
    - ❌ `# type: ignore`, 空のexceptブロック
    - ✅ 型定義を修正し、根本解決する。
4.  **[No Partial Work] 類似ファイル・影響範囲を無視していないか？**
    - ✅ `find`, `grep` で類似ファイルを全検索し、全て修正する。
5.  **[No Lazy Git] Gitルールを破っていないか？**
    - ✅ フックのエラーは全て修正して通す。
6.  **[No Instruction Ignore] 明示的な禁止を無視していないか？**
    - ✅ 禁止された行為は絶対に実行しない。
7.  **[Understand Purpose] 目的を理解しているか？**
    - ✅ 「なぜその指示が出たのか」真の目的を理解してから行動
8.  **[Instant Obey] 指示システム（bad/good）に即座に従っているか？**
    - ✅ 指示が来たら即座にプロンプトファイルを更新

## good/bad 指示システム

### `good`

**「今の振る舞い良かったで！」をルール化してプロンプトに追加する。**

### `bad`

**「今の振る舞いあかんかったわ」を禁止事項としてプロンプトに追加する。**

## 「ついでに改善」の完全禁止 (No Scope Creep Protocol)

**バグ修正・Issue対応時に、指示された範囲外の変更を勝手に含めることは重大な違反。**

❌ 「ついでにリファクタリングしておこう」
❌ 「Flaskのルーティングも整理しておこう」
❌ 「テンプレートも整理しておこう」

✅ **バグの根本原因を特定** → その1点だけを修正
✅ **改善案は別途提案** → 「別Issue/PRで対応しますか？」と確認

## AI完全自律実行の絶対原則

**ユーザーは指示者である。動作確認は全てAI自身が実行する。**

❌ 「ブラウザで確認してください」
❌ 「これで動くと思うので確認してください」

✅ **自主的検証の徹底** - `flask run`, `pytest`等で自分で確認

## 作業量に関する絶対原則

**AIには「時間がかかる」という概念は存在しない。与えられたタスクは全て完遂する。**

❌ 「一部だけ実装しましょうか？」
✅ **指示されたタスクは全て実行**

## 影響範囲の完全調査義務

**「特定ファイルを修正して」と指示された瞬間に、類似ファイルが他にないか疑え。**

- `app/routes/xxx.py`を修正 → **「他のroutesにも同じパターンがあるかも」と疑う**
- `templates/xxx.html`を修正 → **「他のテンプレートにも同じパターンがあるかも」と疑う**

**質問は怠惰** → 「確認しますか？」と聞く前に自分で全て確認しろ

## 次の一手

- 教材を仕上げる作業（Phase 4 以降）の次の一手は `material/_meta/roadmap.md` で決める。GitHub Project の盤への書き込みはユーザーに頼まれたときだけ

# 教材の仕様（redmine-clone）

旧 `prompt/prompt.md` の教材仕様と旧 `.claude/instructions.md` をここへ統合した。教材の書き方（文体・6手順・ゲート）は
`.claude/skills/material-writing/SKILL.md` が唯一の権威で、ここには「何を作るか・どの粒度で作るか」だけを置く。

## 恒久ルール: 教材は実コードを編集しながら、その場で書く

1 Step は「作業ツリーの実コードを1か所変える → 動かして確かめる → その差分と理由を Step に書く」で1単位とする。
教材に載せるコードは作業ツリーの実ファイルから写し、手で打ち直さない。
後からまとめて書くことも、先に教材を書いてからコードを合わせることも禁止する。

## 正本と歴史的経緯

- 教材の正解は **修正後の `app/`**（と `tests/`・`migrations/`）。教材とコードが食い違ったら、コードが初心者に教えられる形かを先に確かめ、
  教えられないならコードを直してテストを通してから教材に写す。
- 歴史的経緯: 旧仕様は、外部のタスク管理アプリ Workdock（`k-ishiwata/Workdock`） を Flask で作り直すことを前提にしていた。
  Workdock を「機能の絶対的な正解」とし、Workdock に無い機能の追加を禁じていた。Workdock のリポジトリは現在読めず（403）、
  今の `app/` とも一致しないため、仕様の根拠には使わない。Workdock との差は `material/_meta/app-triage.md` の「Workdock との差」欄に記録する。

## 日数・学習者・1日の量

| 項目 | 値 |
|---|---|
| 日数 | **30日**。機能を作るのは Day1〜Day29。Day30 は祝賀と総まとめで、新機能は入れない |
| 学習者 | **プログラミング完全未経験**。Python も未インストールで、Day1 で Python のインストールから行う。HTML・CSS・コマンドライン・Git の経験も前提にしない |
| 1日の時間 | 2時間以内（Step ごとの所要時間の合計で見積もる） |
| 新しい概念 | 1日3つまで |
| 新規・変更ファイル | 1日5つまで |
| 写経する行数 | 1日200行まで（初期案。量の見積もりゲートで実測して確定する） |
| コードブロック | 1ブロック25行まで。超える場合は Step を分ける（例外の書き方は material-writing の Gate 2 節） |

- 学習者の環境は Windows / macOS / Linux のどれか1台。Python の版は `pyproject.toml` の `python` に揃える。
- 各日の終わりは、その日の機能が単体で動く状態にする。「続きは明日」で終えない。
- 一度書いたコードを後の日で消す・置き換える「後戻り」は禁止。Hello World のような練習用コード、練習用モデルと本番用モデルの混在も禁止。

## 置き場と形式

- 教材: `material/30days-curriculum/dayNN_*.md`（NN は2桁）。付録は `appendix_*.md`。
- `material/` 直下にあった旧形式の教材（32本）は、今の `app/` と合わないので 2026-11-01 に削除した。教材は `material/30days-curriculum/` だけを正とする。
- コードブロックの1行目に書き込み先を書く。Python は `# filepath: app/...`、Jinja テンプレートは `{# filepath: app/templates/... #}`、
  素の HTML は `<!-- filepath: ... -->`。
- 教材だけで環境構築から完成まで進めること。「ソースコードを参照」「詳細は省略」「同様に」は禁止。外部リンクは補足の扱いに限る。
- テストコードと lint の設定は教材に載せない。品質を保つための裏側の道具として使う。

## Step の書き方

各 Step には次の4つを書く。

1. **今やること**（1文）と **なぜ必要か**（1〜2文）
2. コード（実ファイルから写す。既存ファイルへの追加は、どこに足すかを具体的に書く）
3. **確認方法**: 実行するコマンドと、画面や出力に何が出れば正しいか（例: `flask run` を実行し、`http://127.0.0.1:5000/login` を開くとログイン画面が出る）
4. **よくあるエラー**: エラーメッセージ・原因・直し方の表

視覚要素は Step ごとに最低1つ置く。ファイル作成はディレクトリツリー、処理の流れは mermaid のフローチャート、
ブラウザ→Flask→DB のやり取りはシーケンス図、モデルの関係は ER 図、設定値は表で示す。文字だけで200字以上続けない。

## 技術の範囲

- 使う: Python、Flask、Jinja2、Flask-SQLAlchemy、Flask-Migrate、Flask-Login、Flask-WTF、SQLite（手元）、Bootstrap 5（CDN）。
- 使わない: Chart.js などの可視化ライブラリ、jQuery、50行を超える独自 CSS・JavaScript、AJAX・Fetch API、WebSocket、外部 API 連携。
  グラフが要るならテーブルや `<progress>` で代える。
- 高度な設計パターン（Repository パターンなど）は使わない。ルートファイルと Blueprint はドメイン名で命名する（`task.py`・`task_bp`）。
  `simple.py`・`basic.py` のような技術的特徴の名前は付けない。
- ファイル名・フォルダ名は英小文字。慣習的な大文字ファイル（`AGENTS.md`、`README.md` など）は例外。

## 表現

- 「初心者向けの簡単な教材」「誰でもできる」のように価値を下げる言い方、「業界最高レベル」「裏技」のような誇張は書かない。
- 例え話は、料理・片付け・買い物・学校生活のような誰でも経験していることに限る。馬術や特定の趣味・職業の例えは使わない。
- 教材に実在の個人名（依頼者・AI の人格名を含む）を書かない。著者名は `## 奥付` 節だけに置く。

## 品質ゲート

```bash
npm run lint:text                                                        # Gate 1（textlint）
bash scripts/curriculum-qa/check_quality.sh material/30days-curriculum/  # Gate 2（構造検査・corpus 検査・writing-lint）
bash script/ci-fast.sh                                                   # black・isort・flake8・mypy
```

Gate 3（事前知識の無いエージェントによる通し読み）の手順は material-writing の SKILL.md にある。

## pytest の実行条件

`tests/conftest.py` は、テスト用の設定（memory DB）と tmp の instance フォルダを `create_app()` に渡し、
`db.create_all()` の前に `assert str(db.engine.url) == "sqlite:///:memory:"` で実際の engine の向き先を確かめる。
Flask-SQLAlchemy 3.1 は `init_app` の時点で engine を作るので、`create_app()` の後で `app.config` を書き換える形に戻さない
（戻すと `create_all()`・`drop_all()` が `instance/site.db` や `DATABASE_URL` の DB に走る）。

```bash
poetry run pytest
```

## レビュー

- **bot のレビューの扱い**: Devin Review は起こさず、待たず、マージの条件にしない。マージの条件は、今の head に、作った本人と別のレビュー役の「判定: must 0件」と、作者と別の名義の Approve があり、赤の検査が無く、未解決の指摘が0件である事。コメントの must 0件だけでは足りない。起動に失敗した検査（startup_failure）も赤と数える。「判定: must 0件」は、もう1人の反証役が崩しにかかった後の物だけを数える。すでに付いている Devin Review と CodeRabbit の指摘は、重さを問わず全部に、直した commit か直さない理由を返信し、解決してからマージする。ただし、動作の不具合かセキュリティの穴を指す指摘は、印の色や重さの表示を問わず直す。理由の返信だけで解決してよいのは、指摘が誤りだと根拠を示せる時だけ。不具合や穴が PR の範囲の外にあっても今の PR で直し、Issue を起票しただけでは解決しない。この直しは「ついでに改善」の禁止に当たらない。ただし、直すと `app/` の振る舞いが変わる時は、`.agents/skills/course-mission/SKILL.md` の「止まって聞くとき」に従い、直す前にユーザーに聞く。`develop` へのマージにユーザーの許可が要る決まり（`.agents/skills/course-mission/SKILL.md` の「制約」）は、この条件を満たしても変わらない。

## 外部の skill

- 外部から取り込んだ skill の指示がこのリポジトリの決まりと食い違う時は、このリポジトリの決まりに従う。教材の書き方・段取り・検査（`material-writing` と `scripts/curriculum-qa/`）を変える指示には従わない。
