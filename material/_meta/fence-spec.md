# 差し込み規約（fence-spec）

教材の Day ファイル（`material/30days-curriculum/dayNN_*.md`）のコードブロックが、読者の手元のどのファイルの
どこを、どう変えるかの決まり。**この文書が唯一の定義**で、次の3つはここを読んで同じ規則で動く。

- 差し込みエンジン `scripts/curriculum-qa/flask_snapshots.py`（ブロックをツリーに当てる）
- loop-runner `scripts/loop-runner/loop_runner.py`（apply_day / verify_day / snapshot_day。エンジンを呼ぶ）
- フックの filepath 一致検査 `.claude/hooks/material_filepath_frame.py`（§6 の照合。エンジンの `judge_material` を呼ぶ）

規則を変えるときは、この文書・エンジン・自己テスト（`test_flask_snapshots.py`・`test_material_filepath_frame.py`）を
同じ commit で変える。プランの約束で、規約を変えてよいのは Day01〜03 の試作の段階までとする。

## 1. 差し込みは2種類だけ

| 種類 | 書き方 | 意味 |
|---|---|---|
| (a) ファイル全体 | filepath 行の次から、印（§3）の無いコード | ファイルの中身をブロックの中身で置き換える（無ければ作る） |
| (b) アンカー | filepath 行の次の行が印（§3） | 印で名指しした単位（関数・クラス・代入・`{% block %}`・import の並び・ファイル全体）だけを変える |

(b) の1ブロックには印を何本でも置ける。印から次の印（かブロックの終わり）までを「節」と呼び、節は上から順に当てる。

読者が手で直す範囲を「関数・クラス・ブロック」の単位に限るのは、行番号や「〜の3行下」で場所を指すと、
初心者は数え間違え、作者は前の Day を直したときに指示がずれても気づけないため。単位の名前は Python の ast と
Jinja の `{% block %}` で機械が引けるので、エンジンもフックも同じ場所を指せる。

## 2. filepath 行

コードブロックの**1行目**に置く。値は `app/`・`tests/`・`migrations/` で始まるパスか、
`scaffold-manifest.json` で「写経」にしたルート直下のファイル名（`config.py`・`gunicorn.conf.py`・`render.yaml`）。

| ファイル | filepath 行 | 印・省略のコメント |
|---|---|---|
| `.py`・`.yaml`・`.toml`・`.ini` | `# filepath: app/routes/task.py` | `#` |
| `app/templates/**/*.html`（Jinja） | `{# filepath: app/templates/task/list.html #}` | `{# … #}` |
| それ以外の `.html` | `<!-- filepath: … -->` | `<!-- … -->` |

- Jinja のテンプレートで `#` を使わないのは、`#` の行が地の文として画面に出てしまうため。
- 値の後ろの `（続き）` のような括弧書きは人向けの注記で、エンジンは読まない（`curriculum_blocks._split_target`）。
- フェンスの言語は `python`・`html`・`jinja`・`yaml`・`toml`・`ini` のどれか。書き込み先のパスを持つのに
  言語が無いか別の言語のブロックはエラーにする（写経のつもりのブロックが黙って飛ばされないようにする）。
- filepath 行そのものは読者が打つ行ではない。エンジンも照合も、filepath 行を外した中身を見る。
- 次の形はエラーにする。どれも、写経のつもりのブロックが照合を素通りするか、読者のファイルに余計なものが入る形である。
  - 1行目が filepath 行のつもりで読めない（`# filepath：`（全角コロン）・`# File:`・`# path:`）
  - 値が `./app/…` や `/app/…`（`app/…` と書く）
  - 言語が上の表のどれかなのに filepath 行が無い（説明だけの断片は ` ```text ` で書く）
  - 閉じていないコードブロック
- 教材の改行は `\n` にそろえてから読み、各行の行末の空白は落とす（CRLF の教材を当てても読者のファイルに `\r` を入れない）。

## 3. アンカーの印

1行まるごとの印コメント。インデントは自由（メソッドの節で行頭をそろえてよい）。

```text
# ◆ <単位> を置き換え
# ◆ <単位> の後に追加
# ◆ <単位> の前に追加
# ◆ import に追加
{# ◆ block content を置き換え #}
<!-- ◆ ファイル全体を置き換え -->
```

`◆` は Python・Jinja・HTML のどれでも本物のコードに出てこない文字で、印と本文を取り違えない。
そのかわり、`◆` を含むのにそのファイルの印の書式で読めない行（Jinja のファイルの `# ◆ …`、Python のファイルの `{# ◆ … #}`）と、
記号で始まり操作の語で終わるコメント（`# ◇ a を置き換え`）はエラーにする。本文として黙って書き込むと、ファイルが印の文字で置き換わる。
操作の語を日本語にしたのは、読者が印を「打たない行」と見分けたうえで、どこに何をするかを読めるようにするため。

### 単位の名前

| ファイル | 単位 | 範囲 |
|---|---|---|
| Python | `create_app`・`User`・`db` | モジュール直下の関数・クラス・代入（`x = …` と `x: T = …`。左辺が名前1つのもの） |
| Python | `User.set_password`・`User.created_projects` | クラス直下の関数・代入 |
| Python | `import` | モジュールの先頭に続く import 文の並び（間の空行・コメントを含む）。`に追加` のほか、`の後に追加`・`の前に追加` の足場にも使える |
| Jinja | `block content` | `{% block content %}` から対応する `{% endblock %}` までの行 |
| すべて | `ファイル全体` | 1行目から最後の空でない行まで |

- Python の単位の範囲は、デコレータと、真上に空行なしで続くコメント行を含む（コメントは単位の説明なので一緒に動かす）。
- 同じ名前が同じ場所に2つあれば（`@x.setter` など）、その名前を指す印はエラー。
- 関数の中の入れ子の関数や、`if` の中の行は単位にしない。外側の関数を「置き換え」て省略記号（§4）で見せる。
- `ファイル全体を置き換え` は、どの単位の中にも無い行（`base.html` のナビのように block の外の HTML）を変えるときに使う。
  (a) との違いは省略記号が使えること。

### 操作

節の前後の空行は数えない（書いた空行が単位の間に溜まらないように、空行はエンジンが決める）。

| 操作 | 単位 | 当て方 |
|---|---|---|
| `を置き換え` | 既にある単位 | 単位の範囲を節の中身で置き換える。省略記号（§4）が使える |
| `の後に追加` / `の前に追加` | 既にある単位 | 節の中身を新しい行として単位の後・前に入れる。省略記号は使えない |
| `に追加` | `import` だけ | 節の import 行を並びに合流させる（§5） |

単位の名前と操作の語の間の空白はあってもなくてもよい（`create_app を置き換え` と `ファイル全体を置き換え`）。

`の後に追加`・`の前に追加` で入れる行と隣の単位の間の空行は、エンジンが次の順で決める。
1. 同じ入れ物（モジュール・クラス）の中で、その単位の後ろ（前に追加なら前）の単位との間にある空行の数
2. それが無ければ、反対側の隣の単位との間の空行の数
3. どちらも無ければ、Python のモジュール直下は2行、クラスの中とそれ以外のファイルは1行

入れた行の反対側には、もとの空行がそのまま残る。PEP 8（black）の「関数の間は2行、メソッドの間は1行」を、
読者に空行の数を数えさせずに保つための規則である。

## 4. 省略記号

既にある行を「ここは変えない」と示す1行。インデントは自由。

| ファイル | 省略記号 |
|---|---|
| `#` の書式 | `# ...` |
| Jinja | `{# ... #}` |
| HTML | `<!-- ... -->` |

使えるのは `を置き換え` と `import に追加` の節だけ。(a)・`の後に追加`・`の前に追加` に書けばエラー。
上の表と違う書式（`#  ...`（空白2つ）・`# …`・`# ・・・`、Jinja のファイルの `# ...`）もエラー。本文として書き込まれると読者のコードが壊れる。
省略記号のほかに行の無い節（何も変えない節）もエラー。

`を置き換え` の節は、省略記号で区切った「断片」の並びになる。断片は書いたとおりの行で、省略記号は単位の中の
既にある行の続きを表す。当て方は次のとおり（O は置き換える前の単位の行）。

1. 省略記号の直前の行と直後の行は、O に既にある行でなければならない（文脈の行）。
2. 直後の文脈の行は、前の断片の始まりより後ろの O の中で**ちょうど1回**現れること。直前の文脈の行は、
   前の断片の始まりから直後の文脈の行までの間で**ちょうど1回**現れること。0回なら「見つからない」、2回以上なら
   「あいまい」のエラーにする（`{% endif %}` や `return` のように何度も出る行を文脈にすると、黙って違う場所に当たるため）。
3. 省略記号は、その2行の間にある O の行で置き換わる。断片は、O の対応する範囲を書いたとおりに置き換える
   （断片の中で行を足しても直してもよい）。
4. 節が省略記号で始まれば O の先頭から、省略記号で終われば O の末尾までを省略記号が受け持つ。
5. O にデコレータ（`@` の行）があるのに置き換えた後に1行も無ければエラー。`def` の行から写すと `@main_bp.route` が黙って消え、
   URL が無くなるため（消すのは後戻りで、教材では起きない）。

当てた結果の `.py` が Python として読めなければ、その場でエラーにする（壊れたファイルを書いて、次の印や pytest で初めて気づくのを防ぐ）。

## 5. import に追加

`# ◆ import に追加` の節は、省略記号で区切った断片の並び。断片ごとに次のように合流させる。

1. 断片の中で、import の並び（§3）に既にある行のうち最初のもの（ちょうど1回現れること）を足場にする。
2. 足場より前の断片の行は、足場の直前に入れる。
3. 足場より後ろの行は、並びの続きの行と同じなら読み進め、違えばその位置に入れる（空行も同じ扱い）。
4. 足場が無い断片は、ファイルに import が1本も無いときだけ、ファイルの先頭（docstring と `from __future__` の後）に置く。
   前後の空行は、既にある空行と合わせて1行ずつにする。
   import が既にあるのに足場が無ければ「位置が決まらない」エラー（既にある import 行を1行含めて書く）。
5. 足す行が、並びの別の位置に既にあれば「二重の import」のエラー。

import を「名前を1行に1つ」の形（`from app.models.task import Task` を名前ごとの行にする）にしてあるのは、
Day ごとの合流が「行を足す」だけになり、既にある行の書き換えが要らないため（§8）。

## 6. 照合（§3-2 の filepath 一致検査と loop_runner.py replay）

照合の単位は Step である。reader-tree では Step ごとに1本 commit し、題を `day NN step K: 説明` にする
（`loop_runner.py step N K 説明`）。Day の終わりは `day NN end` の commit と tag `day-NN-end`（`loop_runner.py snapshot N`）。
教材の Step は見出し `## Step K: …`（`### Step K.M: …` も可。`check_step_ref.HEADING` と同じ形）で分ける。

Step K のブロックを、上から順に reader-tree の Step K の commit の**親**に当て（§1〜§5 のエンジンそのもの）、当てた後の
ファイルが Step K の commit のファイルと一致すれば通る。比べるときは行末の空白とファイル末尾の空行を数えない。

断片がファイルに含まれるかでは判定しない。含まれるかだけを見ると、印の単位の取り違え（`index を置き換え` の中身が別の関数）・
置き換えで行が欠ける形・既にある行を `の後に追加` して二重にする形・省略記号だけの節が、どれも通ってしまう（2026-10-31 の検証で実測）。
当てた結果を比べれば、読者が教材どおりに打った手元と作者の reader-tree が同じになることを、そのまま確かめられる。

- 照合先の範囲は `day-(NN-1)-end` から `day-NN-end`（無ければ HEAD）まで。この範囲に `day NN step K:` の commit がちょうど1本あること。
  0本なら「先に reader-tree で書いて commit する」、2本なら「直すときは commit を足さずに書き換える」で deny。
- Step の見出しより前に置いた写経のブロックはエラー。
- フックは、Write なら全 Step、Edit / MultiEdit なら変わった行に触れるブロックの Step だけを見る。1つの Step のブロックは、
  そろってから比べるので、Step の途中まで書いた Edit は deny される（1つの Step は1回の書き込みで書く）。
- `loop_runner.py replay N`（`--all` は書いた Day 全部。check_quality.sh が reader-tree のある機械で回す）は全 Step を見たうえで、
  Step の commit が変えたのに教材の Step にブロックが無いファイル（`migrations/` は読者がコマンドで作るので除く）、
  題が規約に合わない commit、ファイルを変えている `day NN end` の commit も問題にする。Phase 4 の合格条件5の apply は、
  reader-tree に当て直すのではなくこの replay で見る（作者が直したツリーに当て直すと、同じ行が二重に入る）。

### 付録（appendix_*.md）のブロック（2026-10-31 の Day01〜03 の試作で決定）

付録には Step が無いので、Step の commit の親に当てる照合は使えない。付録の filepath のブロックは次の形だけを許し、
`flask_snapshots.judge_appendix` で比べる（フックは Write・Edit のたびに全ブロック、`loop_runner.py replay --all` も全付録を見る）。

1. filepath 行の値の後ろに、どの Day の版かを注記で書く。`# filepath: app/models/task.py（Day 16 の終わり）`。
2. ブロックは (a) ファイル全体だけ。印（§3）と省略記号（§4）は使わない。
3. 当てた結果を、reader-tree の tag `day-NN-end`（注記の Day）の同じファイルと比べる。比べ方は Step の照合と同じ（行末の空白と
   ファイル末尾の空行を数えない）。tag が無い Day・その Day に無いファイルは deny。

こう決めた理由:

- 同じファイルは Day ごとに育つ（`app/__init__.py` は Day4〜29 で毎日増える）。付録が「どの Day の版か」を書かないと、
  照合先が決まらない。最後の Day の版と決め打ちにすると、途中の Day で詰まった読者が開く付録と、その読者の手元が合わない。
- 注記で Day を名指しておけば、過去の Day を fix-step で直して tag が動いたとき、直す前の版を写した付録は
  `replay --all` と次の書き込みで落ちる（自己テスト `test_loop_runner`・`test_material_filepath_frame`）。
- 印は「当てる前の版」が要る。付録の中にはその版が無く、読者が付録だけを見て当てることもできないので、ファイル全体に限る。
- 付録は販売 ZIP に入れない（scaffold-manifest の appendix）判断と両立する。付録は PDF の中の写しで、正は reader-tree の tag にある。

Day01〜03 は写経のファイルが無いので、この試作で付録のブロックは書いていない。最初の付録は Phase 4 で
その Day の snapshot の後に書く。

### 過去の Day を直す順序

1. `loop_runner.py fix-step N K --begin` で Step の commit を取り出し、reader-tree で直す。
2. `loop_runner.py fix-step N K --finish` で、その commit を書き換え（足さない）、後続の commit を rebase し、`retag` で
   `day NN end` の commit に tag を打ち直して、bare の写し（`--force-with-lease`）と progress.json を合わせる。
   rebase が衝突したら reader-tree で直して `git rebase --continue` の後に `loop_runner.py retag`。
3. 教材を直す。

commit を書き換えるのは、直す前の commit が照合先の範囲に残ると、直す前の教材がそのまま通ってしまうため。
tag を打ち直す前に教材を書くと deny されるのが正しい動きで、直す前の古い教材は打ち直した後も deny される（自己テストの4種目）。
後続の Day の教材が直した行に触れていれば、`replay --all` がその Day を落とす。

## 7. Day ごとのツリーと、日割りからのブロックの生成

教材がまだ無い段階でも、エンジンとループを確かめられるようにする。

- Day N の正しいツリーは、日割り（`day-budget.json`）の行の持ち主（`check_day_budget.line_owner`）で、
  Day N 以下の空でない行を残したもの。空行は、残した各行の**直前の空行の並び**を最終形（`app/`）から持ってくる
  （`check_day_trees.build_tree` は空行を全部残すので、途中の Day に後の Day の分の空行が溜まる。
  読者の手元はそうならない）。最後の写経の Day のツリーは `app/` と1バイトも違わない。
- `flask_snapshots.py generate` は、Day N-1 と Day N のツリーの差から (a)・(b) のブロックを作る。新しいファイルは (a)、
  新しい単位は `の後に追加`／`の前に追加`、育った単位は文脈1行つきの `を置き換え`、import は `import に追加`。
  作ったブロックはその場で当てて Day N のツリーと比べ、合わなければ（単位の外の行がある、§3 の空行の規則と `app/` の空行が違う）
  `ファイル全体を置き換え` にする。それでも合わなければ (a) にする。2026-10-31 の実測は、Day4〜29 の 113 節のうち
  (a) が 53（新しいファイル。既にあるファイルを (a) に倒したものは 0）、`ファイル全体を置き換え` が 15、ほかが単位の節。
- `flask_snapshots.py roundtrip` は、Day0 の scaffold に Day4〜29 の生成ブロックを順に当て、各 Day でツリーと一致し、
  最後に `app/` と一致することを見る。

## 8. 3.6b から持ち越した点の決定（2026-10-31）

| 項目 | 決定 | 理由 |
|---|---|---|
| `app/models/__init__.py` と create_app の `from app.routes.… import …_bp` が Day ごとに増える | models は `import に追加`、create_app の中は `create_app を置き換え`（省略記号つき）で1行ずつ足す。`app/` は名前ごとの行の形のまま | 既にある行を書き換えず「足す」だけで済む。書き換えは後戻り（AGENTS.md）になる |
| `UserMixin` を Day8 に書く | Day8 の User の class 行に `UserMixin` を書き、説明は Day10（LoginManager の Day）でする。Day10 で class 行は変えない | class 行を Day10 で書き換えると、既にある行の書き換えになる。Day8 の時点で UserMixin は動作に影響しない |
| `normalize_database_url`（Day8）が `_postgres_url`（Day12）を呼ぶ | そのままにする。Day8 の本文で「最後の行は Day12 で作る関数を呼ぶ。SQLite の URL ではこの行に来ない」と書き、エディタの下線（未定義の名前）もその場で説明する | 関数を Day12 に寄せると create_app の DB の行の持ち主も動き、Day8 の写経と見積もりが崩れる。Day8〜11 のツリーでは SQLite の URL しか使わず、その行は実行されない（check_day_trees で起動と画面を確認済み） |
| migrations（F2） | reader-tree では、スキーマの変わる Day（9・14・15・16・23）ごとに `flask db migrate` の版を1本ずつ作る（loop-runner が日割りの `kind: migrate` の Step で実行し、作者のツリーでは `--rev-id dayNN` で名前を固定する）。`app/` の `a746d6870e5f` 1本は Phase 4 の最後に reader-tree の連鎖で置き換える（プラン Phase 4「最後の組み直し」） | 読者はコマンドで migrations を作るので、写経のブロックにならない。版の id は読者ごとに違ってよい。`app/` を先に5本へ分けると、作者の手で作った版と読者の版が合っているかを見る手段が無い |

## 9. Day01〜03 の試作で決めたこと（2026-10-31）

| 項目 | 決定 | 理由 |
|---|---|---|
| 写経の無い Day（Day1〜3）の reader-tree | Step の commit を作らず、`loop_runner.py snapshot N` の `day NN end`（空の commit）と tag だけを打つ。progress.json の `steps` に Step ごとの「commit が無い理由」を書く | 読者のツリー（ZIP の中身）が変わらない Step に commit を作ると、`step` が「commit する変更がありません」で止まる。tag だけあれば、次の Day の照合範囲（`day-(NN-1)-end` から）が決まる |
| 対話モード・ターミナルの入出力 | ` ```text `（Windows だけの命令は ` ```powershell `、macOS だけは ` ```bash `）で書き、filepath 行を付けない | 練習用のファイルを作らない（AGENTS.md の「練習用コードの禁止」）。filepath 行の無い ` ```python ` はエラー（§2）なので、対話モードの入力も text にする |
| 読むだけの配布ファイル（`base.html` など）の抜粋 | ` ```text ` で 25 行以内に分けて載せ、「読むだけで、打ちません」と本文に書く。filepath 行は付けない | filepath 行は「この内容を書き込む」の印で、照合（§6）の対象になる。配布ファイルを写すブロックに付けると、読者が打つべきものと取り違え、照合も Step の commit を探して止まる |
| Step の見出し | `### Step K: タイトル（N分）`（`## 実装ステップ一覧` の下）。`check_step_time` が見出しの分と表の分を突き合わせるのは ### の見出しだけなので、### にそろえる | §6 の照合は ## と ### のどちらも読む。分の検査が効く形に寄せる |
| 付録の照合 | §6 の「付録」の節のとおり（注記の Day の `day-NN-end` と比べる） | 同上 |

## 10. 並行で書くための先回り（prebuild、2026-10-31）

| 項目 | 決定 | 理由 |
|---|---|---|
| reader-tree の Day06〜30 | `loop_runner.py prebuild --days 6-30` で日割りだけから先に作った。ファイルを変える Step に `days[].files` を順に1対1で当て（`generate_file` のフェンスをエンジンで当て、日割りの Day のツリーと一致を確かめる）、`kind: migrate` の Step は `flask db migrate`、Step ごとに `day NN step K: 日割りの題` で commit、Day の終わりに verify → snapshot | Day のコードは日割りで決まっている。ツリーが先にあれば、どの Day の教材も前の Day の本文を待たずに照合（§6）できるので、Day を並行で書ける |
| Step の番号 | 教材の Step K は日割りの `steps` の順番（commit を作らない Step も数える）。ブラウザで見る・`flask shell` で試す・commit/push の Step は commit が無い | §6 の照合は番号で commit を探す。番号を日割りに固定すれば、書き手どうしで決め事が要らない |
| 書き手と reader-tree | 書き手は reader-tree を変えない。コードを変えたくなったら止めて統合担当に報告し、統合担当が `fix-step`（後の Day は全部 rebase・retag）を直列に打つ | 並行の書き手が reader-tree を変えると、後の Day の commit が書き手ごとに別の物になる |
| 並行の安全 | reader-tree を変えるコマンド・本体の commit（`scripts/loop-runner/commit-lock.sh`）・progress.json の書き込み（`progress_update.py`）は同じ `build/locks/commit.lock` の flock の中で行う。verify は毎回別の作業フォルダと空いているポート | index・progress.json・ポート 5000 を書き手どうしで取り合わないため |
| verify N が見るツリー | tag `day-NN-end` があり作業ツリーがそれと違えば、tag を `git archive` で取り出したものを見る。tag の無い Day と `--worktree` のときだけ作業ツリー | prebuild の後の作業ツリーは day-30-end。作業ツリーのまま verify N をすると Day N の pytest と確認ポイントを Day 30 のコードに当て、Day N のツリーが壊れていても通る（2026-10-31 の検証で見つけた） |
| writing-lint の処置 | 書き手は `writing-lint-dispositions.json` を Edit で直さず、`progress_update.py` の patch の `dispositions` で自分の Day の行だけを lock の中で置き換えて commit する | 1ファイルを2人が Edit すると後の人が先の人の行を消し、commit-lock.sh の commit は相手の書きかけの行まで含めてファイル全体を記録する |
