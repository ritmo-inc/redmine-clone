PAUSED 2026-11-14T04:09Z — redmine-clone [cloud]（予算の判断で一時停止。RESUME か後継のセッションが続ける）

## 一時停止の時点の状態

済み:
- #171 にパッチ（roadmap の次の一手 3・5）を push した。新しい head `6749475`。この head で ci-fast・pytest 202 passed・textlint・check_quality ALL PASS・zip-export rc0（sha256 `99697329…be2d`）
- #172 に 2 つの commit を push した（`806d888` 本文照合の検査 body、`9f890ac` meta.shape と了承の理由の合計分）。新しい head `9f890ac`。同じ検査がすべて緑、check_day_budget の自己テスト 107/107
- パッチの中身は、書いていないエージェントのレビューを通っている（下の「パッチの別レビュー」）

途中:
- 新しい head `6749475`（#171）・`9f890ac`（#172）を、書いていないエージェントがまだレビューしていない。PR のコメントもまだ書いていない
- #172 の本文はまだ前の diff のまま（検査と meta.shape の commit が本文に無い）

次の一手（この順）:
1. 書いていないエージェントに #171 `6749475` と #172 `9f890ac` をレビューさせ、判定と head SHA を各 PR にコメントする
2. #172 の本文の「変更内容」に 2 つの commit を足す（本文と diff を合わせる）
3. must が 0 になったら、下の表の #171・#172 を「マージ可・持ち主の merge #N 待ち」に書き換える
4. マージはしない。持ち主が「merge #N」と書いたときだけ


## waiting on owner / needs device

| PR | 足りない物（持ち主だけが出せる） | おすすめ |
|---|---|---|
| #171（head `69965c47`） | must 1 件の修正を #171 のブランチへ入れること。修正は作って `docs/notes/patches/pr171-roadmap-162-163.patch` に置いた（`git apply` で当たる、2 行）。このセッションは指定のブランチにしか push できない | パッチを #171 のブランチに当てて push する（このセッションに許可を出すか、前のセッションが当てる）。その後に別のレビューを通して「merge #171」 |
| #172（head `872eddaa`） | (1) 検査を #172 に入れる許可: `docs/notes/patches/pr172-check-body.patch`（check_day_budget.py に本文の照合 `body` を足し、自己テスト 6 件を追加）。develop では FATAL 22 件で落ち、#172 の head では通る。足した自己テスト 5 件は今の検査では落ち、パッチ後は 107/107 合格。(2) 本文の分を正にする判断。(3) `docs/notes/patches/pr172-meta-shape.patch`（meta.shape を 3183・281・218 に、説明文と over[].accepted.reason 14 件の「合計 3207 分」を 3183 に） | (1)(3) 2 つのパッチを #172 のブランチに当てる。(2) 本文を正にする。over[].accepted.reason の「3207 分」は了承の記録なので残し、直すかは持ち主が決める |
| #155（head `03573796`） | 依頼で対象外。残すか閉じるかの判断 | 依頼の範囲外なので判断は持ち主に任せる |
| #173（このノート） | 「merge #173」 | 検査はすべて緑（Semgrep 成功、mergeable clean）。マージしてよい |

パッチの別レビュー（2026-11-14T04:04Z、パッチを書いていないエージェント）: pr171-roadmap-162-163 OK、pr172-check-body OK、pr172-meta-shape は初版が FIX（over[].accepted.reason 14 件の「合計 3207 分」が残っていた）→ 直して置き直し、check_day_budget 緑。roadmap の「食い違い無し」の元の記録は #163 の 2026-11-11 のコメント（https://github.com/ritmo-inc/redmine-clone/issues/163）。
S19 の行: 依頼の決まり（一覧が issue にも確認のコメントにも無ければ、ノートにそう書いてこの行を止める）どおり止めた。見つかった不具合は #172 の 1 件だけで、その修正と検査は上のパッチまで済んでいる。

起票の提案（追加）: [SBI] check_day_budget の body 検査の改善（`全部で約` を行の形で絞る、目次の行が書式に合わないときに理由を出す、同じ Day の本文が 2 つあるときに出す）。[SBI] meta.shape の 3 つの数を検査で検算する。

CI の書き方チェック・公開内容チェックは draft だと skip する。draft を外すと有料の自動レビューが動くので、外すかどうかも持ち主が決める。

# cloud 作業ノート（redmine-clone・2026-11-13 の依頼）

新しい記録を上に書く。マージはしない（持ち主が「merge #N」と書いたときだけ）。

## 2026-11-14T03:53Z（訂正）

件数: a 0 / b 1（#171）/ c 1（#172）/ d 0。対象外 1（#155）。どちらも「マージ不可（must 未解決）」。前の版の表の「MERGE-WITH-FOLLOWUP」はこの意味に読み替える。

- 取り下げ: 「#163 の照合は古い画像」は誤り。照合したブランチ ccr-4b857f40-nu5lp8 の先頭（#166 の head `7eaf02fb`）の Day06・07 の画像は develop と同じ blob。起票の提案から外し、#171 のコメントも直した。
- 訂正: #172 の meta.shape は自分で計算し直した。develop は 3207・303 で実値と一致、head の実値は 3183・281（前の版の 279 は誤り）、minutes_left_on_other_days は 216 → 218。
- 付録 01 の照合は 30 行すべてに当たったことを確かめた。
- S19 で探した範囲: open・closed の issue と PR を「動作確認」「不具合」で検索した。2026-11-11 より後の不具合の一覧は #172 の本文だけだった。

## 2026-11-14T03:50Z

件数: a（マージ可・持ち主待ち）0 / b（ここで直せる）1 / c（持ち主の判断が要る）1 / d（死んだ・置き換え済み）0。対象外 1（#155）。

| 番号 | 区分 | やったこと | head | 検査 | レビュー | マージ済みか・足りない物 |
|---|---|---|---|---|---|---|
| #171 | b | 新しいレビュー、未解決スレッド 3 件を resolve（head で直っていることを確認） | `69965c47` | ci-fast rc0・pytest 202 passed・textlint rc0・check_quality ALL PASS・zip-export rc0（sha256 `99697329…be2d`）。replay --all は未実行 | [コメント](https://github.com/ritmo-inc/redmine-clone/pull/171#issuecomment-6871241432) MERGE-WITH-FOLLOWUP | 未マージ。must 1 件: roadmap.md 100・102 行の #162・#163 を「済み」に直す。このセッションは自分のブランチにしか push できないので直していない |
| #172 | c | 新しいレビュー。30 日分と目次を機械で照合（develop 12 件ずれ → head 0 件） | `872eddaa` | 同上（すべて rc0、zip は develop と同一）。replay --all は未実行 | [コメント](https://github.com/ritmo-inc/redmine-clone/pull/172#issuecomment-6871241677) MERGE-WITH-FOLLOWUP | 未マージ。must 1 件: 前で落ちて後で通る検査が無い。本文の側を正にする判断が持ち主待ち（PR 本文の「見て欲しいポイント」） |
| #155 | 対象外 | 触っていない | `03573796` | — | — | 依頼で対象外 |

### S19（前の確認で見つかった不具合の修正）

- 不具合の一覧は issue にも確認のコメントにも見つからなかった（open issue 0 件、最近の closed は #162・#163 だけ）。見つかったのは #172 の本文にある 1 件だけで、それは #172 が直している。この行はここで止める。

### 持ち主に聞くこと（needs owner）

1. #172 に検査を足すか。案: (A) check_day_budget.py に「本文の Step 表と json の分を完全一致で比べる」検査を足す、(B) 後続の issue にして #172 はこのまま、(C) 足さない。おすすめは A（手元の試作は develop で 12 件出て head で 0 件。数字の完全一致だけで、文の意味は判定しない）。
2. #172 の「本文の分を正にする」判断（日割りの式 8 分＋1 行 0.4 分から外れる）でよいか。案: (A) 本文を正（#172 のまま）、(B) 式を正にして本文を直す。おすすめは A（読者が読むのは本文）。
3. このノートの置き場とブランチ。依頼は `note/` と `chore/cloud-notes-redmine-clone` だったが、このセッションは指定のブランチ `claude/advisor-fable-68ok5e` にしか push できない。また `note/` は scaffold-manifest.json に区分が無く check_scaffold_zip_sync が落とす（`note/` に置いて実行し rc=1 を確認）なので、区分「除外」の `docs/` に置いた。案: (A) このまま、(B) manifest に `note/**` を足して移す。おすすめは A。
4. #171 の must を誰が直すか。案: (A) #171 のブランチに push してよいと許可する、(B) 前のセッションが直す。おすすめは A（2 行の修正）。

### 起票の提案（このセッションでは起票していない）

- [SBI] day-budget.json の meta.shape を実値に直す: minutes_needed 3207（Day4〜29 の実合計 3183）、minutes_over_total 303（281）、minutes_left_on_other_days、説明文と over[].accepted.reason の「3207 分」。develop では合っていて、#172 でずれる。#172 の中で直すのが筋。
- [SBI] 本文の Step 表と day-budget.json の突き合わせ検査を check_day_budget.py に足す（上の質問 1 の A）。

### 確かめ方のメモ

- 検査は head ごとに detached の作業ツリーを作って回した（`git rev-parse HEAD` で head を記録）。develop `1dbf877` も同じ結果。
- CI の「書き方チェック」「公開内容チェック」は draft の PR を workflow の `if:` で除外するので skip。pytest の CI（ci.yml）は main 向けの PR だけで動く。
- #171 の前回レビューの「FOLLOWUP」の中身は GitHub に無い（手元の記録だけ）。
