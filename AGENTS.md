# redmine-clone

> **起動条件:** redmine-clone の作業は、必ず cwd=/home/user/redmine-clone で起動したセッションで行う。
> 親ディレクトリから起動したセッションや `--add-dir` で足したセッションでは、このファイルが読み込まれない
> （`material/_meta/agents-canary.md` の実測）。読み込まれないまま書くと、教材のルールとフックを外れる。

- 常に日本語で会話する
- 常に[prompt](prompt/prompt.md) に従うこと
- 常にプロジェクトの`material/21days-curriculum`ディレクトリの教材を前提に作業する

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

## GitHub Project での作業管理

- この repo の作業は GitHub Project（`.github/scrum-board.yml` の番号）で管理する
- 次にやる物を決める・課題を起票する・Status を動かす・繰り越す時は必ず先に `.agents/skills/scrum-board/SKILL.md`（`.claude/skills/scrum-board/`）を読んでから手を付ける
- 読めない・見つからない場合の要点: 次にやる物=盤の「今週の Iteration」で Wait 空の先頭（無ければ「無し」と答える・issue一覧や open PR から選ばない）・課題は題の頭に `[PBI]`/`[SBI]` を付け sub-issue と盤登録と項目（Iteration・Priority・Estimate・Size）までやる・繰り越しは `kouiso/.github` の `scripts/scrum_keeper/scrum_keeper.py --job carryover|okawari` を使う
- Status は Backlog / In progress / In review / Done の 4 つ。Todo は作らん
