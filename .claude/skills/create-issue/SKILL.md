---
name: create-issue
description: GitHub の Issue（バグ報告・機能要望・作業依頼・PBI・SBI）を起票する・下書きする時に使う。起票の前に同じ件を探し、Issue Form を読んでその通りに書き、親に繋ぎ、起票後に読み直す。「issue を作って」「起票して」「チケットにして」「課題を切って」と言われた時にも使う。
---

# create-issue

`ritmo-inc/redmine-clone` の Issue を起票する。起票は依頼された物だけ。

## 手順

1. **対象を固定する**: `gh api` 以外の `gh` には `-R ritmo-inc/redmine-clone` を必ず付ける。`gh api` は `-R` を受け付けないので、エンドポイントの `repos/ritmo-inc/redmine-clone/...` でリポジトリを指す。
2. **小さく分ける**: 1 つの Issue は、独立して届けられる最小の変更にする。計画だけを頼まれた人は親の issue だけを立て、子は起票せず、分け方の案は親の本文に書く。実装する人は、自分が手を付ける子の issue だけを立てる。独立した依頼が混ざっていても、計画の段階で子まで起票しない（2026-12-14）。
3. **同じ件を探す**: 起票の前に `gh issue list -R ritmo-inc/redmine-clone --state all --search "<語>"` と関連する PR を探す。既存があれば新しく作らず、既存を指すか、そこにコメントする。開いている既存が無ければ、使い回せる閉じた issue を `--state closed` で探す。候補は次の条件を全部満たす物だけにし、1つでも確かめられない時は使い回さない（2026-12-14）。
   - bot が立てた issue ではない。
   - `gh api repos/<owner>/<repo>/issues/<番号> --jq .state_reason` が `not_planned` で、完了した作業の記録ではない。
   - `gh api graphql -f query='{repository(owner:"<owner>",name:"<repo>"){issue(number:<番号>){lastEditedAt}}}'` の `lastEditedAt` が null で、立てた時の本文が一度も書き換えられていない。
   - `gh api --paginate repos/<owner>/<repo>/issues/<番号>/timeline` を全ページ読み、コメント・参照（cross-referenced・referenced・connected）・親子・`reopened`・`renamed` が1件も無い。
   - `git fetch origin develop` の後に `git grep -nIE "#<番号>([^0-9]|$)" origin/develop` が 0 件で、最新の develop のファイルにも番号が出てこない。
   - `gh api graphql -f query='{repository(owner:"<owner>",name:"<repo>"){issue(number:<番号>){projectItems(first:1){nodes{id}}}}}'` がエラーなく終わり、`nodes` が空か、Project の Status を直す依頼がある。取得エラーを 0 件と読み違えない。
4. **Form を読む**: `.github/ISSUE_TEMPLATE/` に `bugfix.md` と `feature.md` がある。 起票先の Form を全部読み、見出しをそのまま使う。Form が聞く物だけを書き、勝手な見出しを足さない。書くことが無い欄は「なし」と書く。
5. **本文を書く**: 結論を先に、1 行に 1 つ。事実と推測を分ける。バグは再現手順・現状・期待を書く。既存の画面や流れを変える Issue は Before と After を並べる。完了の定義・受け入れ基準は、あとで動かして確かめられる形で書く。動かしていない物を「確認済み」と書かない。
6. **親に繋ぐ**: 親の Issue があれば、新しく作る時は `gh issue create --parent <番号>` で sub-issue として繋ぐ。使い回す時は新しく作らず、`gh api -X POST repos/<owner>/<repo>/issues/<親の番号>/sub_issues -F sub_issue_id=<id>` で繋ぐ（id は番号ではなく `gh api repos/<owner>/<repo>/issues/<番号> --jq .id` の値）。親が無ければ繋がない。子を閉じた人（その子を閉じる PR をマージした人も含む）は、兄弟の子が全部閉じていれば、親が本質的に完了していることを確かめる。親を閉じる依頼がある時だけ手で閉じ、依頼が無ければ閉じずに完了できる状態にあることだけを返す。自動の仕組みにはしない（2026-12-14）。
7. **起票する**: 使い回す候補がある時は、新しく作らずその issue の題と本文を書き直し、Form に合うラベルと担当者へ直して開け直す。Project に載っている時は、依頼どおり Status も新しく作る時と同じ値へ直す。親があれば手順6の形で親子を付ける。候補が無い時だけ、本文を一時ファイルに書き、`gh issue create -R ritmo-inc/redmine-clone --title ... --body-file <ファイル>` で新しく作る。ファイルは作業ツリーの外に置く。
8. **読み直す**: `gh issue view <番号> -R ritmo-inc/redmine-clone` で本文・ラベル・親子を読み直し、依頼と食い違う所を直す。URL を返す。

公開リポジトリなので、秘密の値・個人のメールアドレス・有料で売る教材の中身を本文に書かない。教材（`material/`）を変える Issue は、完了の定義に「教材どおりに写経して動く」を書く。
