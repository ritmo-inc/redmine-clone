# Day 3: Poetry で部品を入れ、HTTP と HTML を見る

Day 2 の最後に `import flask` を打つと `ModuleNotFoundError` になりました。今日はその Flask を入れます。

Flask（Python で Web アプリを作るための部品集）が使えるようになるまでに 4 つの作業をします。

1. Poetry（部品を入れる道具）を入れる
2. ターミナルのどこからでも `poetry` と打てるように PATH（ターミナルが命令を探しに行くフォルダの一覧）を設定する
3. 配布物の ZIP を展開する
4. `poetry install` で Flask などの部品を入れる

部品が入ったらブラウザとアプリの間で何が行き来するかを実際に見ます。明日からアプリのコードを書き始めます。その前にここまでをそろえます。

## 今日のゴール

Day 3 を終えると配布物の中で `poetry run flask --version` が動くようになります。ブラウザがページを頼み、返事を受け取る様子を開発者ツール（ブラウザに入っている、ページの中身とやり取りを調べる画面）とターミナルで読めるようにもなります。最後に、すべての画面の外枠になる `base.html` のタグを読みます。

![配布の base.html をブラウザで開いた画面](./screenshots/day03/base-with-bootstrap.png)

- [ ] Poetry 2.5.1 を入れ、`poetry --version` で版を表示する
- [ ] 配布物の ZIP を空のフォルダに展開し、`poetry install` で部品を入れる
- [ ] ブラウザの開発者ツールで `GET` とステータスコード（返事に付く 3 けたの番号）の `200`・`404` を見る
- [ ] `base.html` を開き、タグと Bootstrap（見た目を整える部品集）の class（タグに付ける見た目の名前）の意味を読む

## なぜこれをやるのか

アプリは Flask のほかに 40 個ほどの部品を使います。部品にはそれぞれ版があります。版が違うと関数の名前や引数が変わっていることがあり、教材のとおりに打ったコードがエラーになります。Poetry は配布物に入っている一覧のとおりに、版まで同じ部品を入れる道具です。あなたのパソコンと作者のパソコンで同じ版がそろえば、教材のとおりに打ったコードは作者の手元と同じ結果になります。

アプリの仕事は「ブラウザから頼まれたら、画面を返す」ことです。この頼みと返事の決まりが HTTP（ブラウザとアプリがやり取りするときの決まり）です。返事の中身が HTML（画面の部品を書く言葉）です。明日アプリを初めて起動すると、ブラウザには最初に `404` という返事が届きます。今日のうちに `404` を見ておけば、明日その意味がすぐ読めます。

### 新しく学ぶ概念

| 概念 | 読み方 | 役割 | 例え |
|------|--------|------|------|
| 仮想環境と Poetry | かそうかんきょう・ポエトリー | Poetry は部品の一覧を読んで部品を入れる道具。仮想環境はこのアプリ専用の部品置き場（`.venv` フォルダ） | 料理ごとの材料セット。カレーの箱にはカレーの材料だけを入れる |
| HTTP | エイチティーティーピー | ブラウザがページを頼み（リクエスト）、相手が返す（レスポンス）ときの決まり | 店での注文と品物の受け渡し。品物と一緒に「お待たせしました」か「品切れです」の札が付く |
| HTML | エイチティーエムエル | 画面の部品をタグで囲んで書く言葉。ブラウザが読んで画面にする | 引っ越しの段ボール。箱に「台所」と書いて中に物を入れる |

PATH・URL（ページの住所）・ステータスコード・CSS・class という言葉も今日出てきます。どれも表の 3 つを使うときに出てくる言葉です。出てきた場所で意味を 1 文ずつ添えます。覚えるのは表の 3 つです。Step 3 では `{%` で始まる見慣れない記号も見かけます。その書き方を学ぶのは Day 6 です。

## 実装ステップ一覧

| ステップ | 作業内容 | 所要時間 |
|---------|---------|---------|
| Step 1 | Poetry を入れて配布物を poetry install する | 45分 |
| Step 2 | ブラウザの開発者ツールで GET と応答を見る | 30分 |
| Step 3 | 配布の base.html を読んで HTML のタグと Bootstrap の class を知る | 30分 |

**合計時間**: 約 105 分です。

Step 1 の 45 分には Poetry と部品のダウンロードを待つ時間が入っています。今日もアプリのコードは書きません。配布物のファイルも書き換えません。

### Step 1: Poetry を入れて配布物を poetry install する（45分）

Poetry を入れ、配布物の ZIP を展開して、アプリの部品をまとめて入れます。部品を 1 つずつ手で入れると版の選び方が人によって変わります。配布物に入っている一覧を Poetry に読ませれば全員が同じ版をそろえられます。

#### Poetry を入れる

Poetry の公式の入れ方は「入れるための Python のプログラムをダウンロードして、そのまま Python に実行させる」形です。Day 1 で入れた Python 3.14 に実行させます。

Windows の PowerShell では次の 1 行を打ちます。途中で改行せず、1 行のまま打ちます。

```powershell
(Invoke-WebRequest -Uri https://install.python-poetry.org -UseBasicParsing).Content | py -V:3.14 - --version 2.5.1
```

macOS・Linux のターミナルでは次の 1 行を打ちます。

```bash
curl -sSL https://install.python-poetry.org | python3.14 - --version 2.5.1
```

`curl` はファイルをインターネットから受け取る命令です。Linux で `curl: command not found` と出たときは、先に `sudo apt install curl` を打って入れてから、もう一度この 1 行を打ちます。

`|` の左側がプログラムをダウンロードする命令で、右側がそれを Python 3.14 に実行させる命令です。`--version 2.5.1` は入れる Poetry の版の指定です。この教材は Poetry 2.5.1 で確かめています。

3.14 を選ぶ理由はどちらの OS でも確実に呼べる Python だからです。macOS の `python3` は Apple が入れた古い版のことがあります。Day 1 で `Install Certificates.command` を実行して証明書を入れたのも 3.14 の側だけです。

画面に `Installing Poetry (2.5.1)` と出て、最後に `Poetry (2.5.1) is installed now. Great!` の 1 行が出れば成功です。

```text
Poetry (2.5.1) is installed now. Great!
```

その下に `To get started you need Poetry's bin directory` で始まる文も出ます。「`poetry` 命令を置いたフォルダが PATH に入っていない」という知らせです。失敗ではありません。次の「poetry 命令をどこからでも呼べるようにする」で PATH に足します。

この文のかっこの中に出るのが `poetry` 命令を置いたフォルダの場所です。macOS は `/Users/あなたの名前/.local/bin`、Windows は `C:\Users\あなたの名前\AppData\Roaming\Python\Scripts` です。

#### poetry 命令をどこからでも呼べるようにする

ターミナルは命令を PATH（命令を探しに行くフォルダの一覧）の中からしか探しません。Poetry を置いたフォルダを PATH に足します。

macOS では次の 1 行を打ちます。

```bash
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.zshrc
```

Linux では書き足す先が `~/.zshrc` ではなく `~/.bashrc` になります。Ubuntu の端末では bash が動いていると Day 1 で説明しました。bash が読む設定のファイルは `~/.bashrc` です。

```bash
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc
```

`~/.zshrc` と `~/.bashrc` はターミナルを開くたびに読まれる設定のファイルです。`~` は Day 1 で見たとおりホームフォルダを指します。`echo` は後ろの `'…'` の中の文字をそのまま出す命令です。出す文字の `export PATH="…"` は「PATH をこの値にする」というターミナルへの指示で、ここでは書き足すための文字として扱います。`$HOME` はホームフォルダの場所に置き換わる書き方です。`>>` は左の命令が出した文字をファイルの最後に書き足す記号です。だからこの 1 行で設定ファイルの最後に「ホームフォルダの中の `.local/bin` も探す」という設定が足されます。

Windows では次の 1 行を打ちます。

```powershell
[Environment]::SetEnvironmentVariable("Path", [Environment]::GetEnvironmentVariable("Path", "User") + ";$env:APPDATA\Python\Scripts", "User")
```

あなたのユーザーの PATH の最後に `AppData\Roaming\Python\Scripts` を足す命令です。`$env:APPDATA` は PowerShell が `C:\Users\あなたの名前\AppData\Roaming` に置き換えます。

どちらの OS でもターミナルをいったん閉じて開き直します。PATH の設定はターミナルを開いたときに読まれるからです。開き直したら版を表示します。

```text
poetry --version
```

`Poetry (version 2.5.1)` と表示されれば入っています。

#### 配布物の ZIP を空のフォルダに展開する

配布物の ZIP は、この教材を購入したときに付属のコードとして受け取った `redmine-clone.zip` というファイルです。これを Day 1 で作った `projects` の中の新しいフォルダ `redmine-clone` に展開します。ここでは、受け取った ZIP をダウンロードして「ダウンロード」フォルダに置いたとして書きます。

ZIP の中身はフォルダに包まれず、ファイルがそのまま並んでいます。`projects` に直接展開するとファイルが `projects` の中に散らばります。だから展開先に `redmine-clone` という空のフォルダを指定します。

macOS・Linux では次の 4 行を打ちます。

```bash
cd ~/projects
unzip ~/Downloads/redmine-clone.zip -d redmine-clone
cd redmine-clone
ls -a
```

Linux で `unzip: command not found` と出たときは、先に `sudo apt install unzip` を打って入れてから、もう一度この 4 行を打ちます。

Windows では次の 4 行を打ちます。

```powershell
cd ~\projects
Expand-Archive -Path ~\Downloads\redmine-clone.zip -DestinationPath redmine-clone
cd redmine-clone
ls -Force
```

1 行目の `~/projects` と `~\projects` は「ホームフォルダの中の `projects`」です。`~` は Day 1 で見たホームフォルダを指す印で、どのフォルダにいても同じ場所に移れます。`unzip` の `-d` と `Expand-Archive` の `-DestinationPath` はどちらも展開先のフォルダの指定です。フォルダがまだ無ければ作ってから展開します。

Windows でマウスを使う場合は、エクスプローラーで ZIP を右クリックして「すべて展開」を選びます。展開先の欄を `C:\Users\あなたの名前\projects\redmine-clone` に書き換えれば、命令で展開したのと同じ結果になります。展開が済んだら PowerShell で `cd ~\projects\redmine-clone` と `ls -Force` を打ちます。下の一覧と同じかを確かめます。

macOS では展開先を選べません。ZIP をダブルクリックすると「ダウンロード」の中に `redmine-clone` フォルダができ、そこに展開されます。Safari は既定の設定でダウンロードした ZIP を自動で展開するので、ダブルクリックしなくても同じフォルダができていることがあります。どちらの場合も上の `unzip` の行は打ちません。代わりに次の 1 行でフォルダを `projects` へ移します。

```bash
mv ~/Downloads/redmine-clone ~/projects/redmine-clone
```

`mv` はファイルやフォルダを移す命令です。移した後は `cd redmine-clone` と `ls -a` を打ち、下の一覧と同じかを確かめます。

`ls -a` と `ls -Force` は名前が `.` で始まるファイルも含めて一覧にします。`.` で始まるファイルは普段は隠れていて `ls` だけでは出ません。macOS では次の一覧が出ます。Windows では同じ名前が表の右端の `Name` 列に並びます。ただし Windows の一覧には先頭の `.` と `..` の 2 行が出ません。Windows と Linux では並ぶ順番が違うことがあります。名前が全部そろっていれば、正しく展開できています。

```text
.
..
.editorconfig
.env.example
.flake8
.gitignore
START_HERE.txt
app
mypy.ini
poetry.lock
poetry.toml
pyproject.toml
```

#### 展開した直後に入っているもの

配布物に入っているのはアプリを動かす準備のファイルです。アプリの本体のコードはまだ入っていません。明日から 1 つずつ書いていきます。

| ファイル・フォルダ | 中身 | 使う日 |
|-------------------|------|--------|
| `pyproject.toml` | 使う部品の名前と版の範囲。Python は 3.14 と決めてある | 今日 |
| `poetry.lock` | 実際に入れる部品の版を 1 つずつ固定した一覧 | 今日 |
| `poetry.toml` | Poetry の設定。部品置き場をこのフォルダの `.venv` に作る | 今日 |
| `app` | アプリのコードを置くフォルダ。今は配布のファイルが 7 つだけ | 今日（`base.html` を読む） |
| `.gitignore` | 変更の記録に入れないファイルの一覧 | Day 4 |
| `.env.example` | 秘密の設定を書くファイルの見本 | Day 5 |
| `.editorconfig` | 改行と字下げの決まり。対応したエディタが読む | 読者は開かない |
| `.flake8`・`mypy.ini` | コードの書き方を点検する道具の設定 | 読者は開かない |
| `START_HERE.txt` | 「Day 1 から読み進める」案内。このフォルダを使い始めるのは今日から | 今日（開いて読むだけ） |

`app` の中にも配布ファイルがあります。`templates/base.html`・`templates/errors/error.html`・`static/favicon.ico`・`static/tokens.css` が見た目の部品です。`seed.py`・`logging_config.py`・`forms/validators.py` が動きの部品です。打たずにそのまま使い、書き換えるときは教材がその日に指示します。

#### poetry install で部品を入れる

`redmine-clone` の中にいることを `pwd` で確かめてから、次の命令を打ちます。

```text
poetry install
```

![poetry install で部品が入り、flask の版が表示された結果](./screenshots/day03/poetry-install.png)

画面に `Creating virtualenv redmine-clone in` で始まる行が出ます。続く場所は `redmine-clone` の中の `.venv` です。これが仮想環境（このアプリ専用の部品置き場）です。そのあと `Installing` の行が部品の数だけ並びます。画像では途中の行を省いています。

Poetry は仮想環境を作るとき、PATH の先頭にある `python` か `python3` を最初に試します。それが 3.14 でないときは `Creating virtualenv` の前に次の 3 行が出ます。

```text
The currently activated Python version 3.13.17 is not supported by the project (>=3.14,<3.15).
Trying to find and use a compatible version.
Using python3.14 (3.14.6)
```

これはエラーではありません。1 行目は「今の `python` は 3.13 で、一覧の決まり（3.14 以上 3.15 未満）に合わない」という知らせです。Poetry は 2 行目のとおり自分で 3.14 を探し、3 行目で見つけた 3.14 を使っています。

上の 3 行は作者の手元で `python3` が 3.13 だったときの表示です。python.org から入れた Mac の Python では `python3` が 3.14 を指します。だから Mac ではこの 3 行はたいてい出ません。Windows で `python` と打って 3.15 が入っていれば、1 行目は 3.15 の番号になります。3 行目が `Using` で始まっていれば、そのまま進んで構いません。

Poetry は `poetry.lock` を読み、書かれた版の部品を `.venv` に入れます。Python 本体の部品置き場には入れません。部品はアプリごとの `.venv` へ別々に入ります。別のアプリの `.venv` で Flask の版を上げても変わるのはそのアプリの Flask だけです。このアプリの `.venv` の Flask は 3.1.3 のまま残ります。

入ったら次の 2 行を打ちます。

```text
poetry run python --version
poetry run flask --version
```

`poetry run` は「この後ろの命令を `.venv` の Python で実行する」という意味です。1 行目は `Python 3.14.` で始まる版を返します。2 行目は `Flask 3.1.3` を含む 3 行を返します。Flask の読み込みは Day 2 では失敗しましたが、今は通ります。仮想環境の中に Flask が入ったからです。

`poetry run` を付けずに `flask --version` と打った場合、ターミナルは `.venv` の中を探しません。この先もアプリに関わる命令は `poetry run` を付けて打ちます。

`poetry install` は何度打っても構いません。すべて入っていれば `No dependencies to install or update` と出て、何も変えずに終わります。

#### 確認ポイント

- `poetry --version` が `Poetry (version 2.5.1)` を返す
- `redmine-clone` の中に `.venv` フォルダができている（`ls -a` か `ls -Force` で見える）
- `poetry run flask --version` の結果に `Flask 3.1.3` がある

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `CERTIFICATE_VERIFY_FAILED` を含む文（macOS） | Day 1 の `Install Certificates.command` を実行していない | Finder でアプリケーションの中の `Python 3.14` フォルダを開き、`Install Certificates.command` をダブルクリックしてから入れ直す |
| `zsh: command not found: poetry` か `bash: command not found: poetry` か `The term 'poetry' is not recognized` を含む文 | PATH の設定の前に開いたターミナルを使っている。Linux で `~/.zshrc` に書き足したときも出る（Ubuntu は `~/.bashrc` を読む） | ターミナルを開き直す。それでも出るときは、Poetry を入れたときに出たフォルダの場所と PATH に足した場所が同じかを見比べる。Linux は `~/.bashrc` に書き足したかを確かめる |
| `unzip` が `replace redmine-clone/` で始まる問いを出す | 展開先の `redmine-clone` がすでにあり、中にファイルがある | 大文字の `N`（残りを全部書き換えない）を押すか Ctrl+C で止める。小文字の `n` は 1 ファイル分しか断らないので、同じ問いがファイルの数だけ続く。止めたら `cd ~/projects` に戻って `mv redmine-clone redmine-clone-old` で名前を変え、もう一度展開する |
| `Expand-Archive` が `は既に存在するため` と `作成できませんでした` を含む文を出す（Windows。英語の画面では `already exists` を含む文） | 展開先の `redmine-clone` がすでにある。`unzip` と違って問いは出ず、そのまま止まる | `cd ~/projects` に戻って `mv redmine-clone redmine-clone-old` で前のフォルダの名前を変え、もう一度 `Expand-Archive` を打つ。`-Force` は前のフォルダの中身ごと上書きするので、書き換えたものが無いときだけにする |
| `Poetry could not find a pyproject.toml file in` で始まる文 | `redmine-clone` の外で `poetry install` を打った | `cd ~/projects/redmine-clone` で中に入ってから打ち直す |
| `Poetry was unable to find a compatible version.` で始まる文 | PATH の `python` が 3.14 ではなく、Poetry が 3.14 を自分で探しても見つからなかった | macOS は `poetry env use python3.14`、Windows は `poetry env use (py -V:3.14 -c "import sys; print(sys.executable)")` で 3.14 の場所を Poetry に教え、`poetry install` を打ち直す |
| `cannot find or open` を含む文（macOS）か `either does not exist` を含む文（Windows） | 「ダウンロード」に `redmine-clone.zip` という名前の ZIP が無い。2 回目のダウンロードで `redmine-clone (1).zip` のように名前が変わったか、Safari が展開済み | `ls ~/Downloads` で名前を確かめる。名前が違えば、Finder かエクスプローラーでその ZIP の名前を `redmine-clone.zip` に変えてから打ち直す。同じ名前の古い ZIP があれば先にごみ箱へ入れる。`redmine-clone` フォルダになっていれば、上の `mv` の行で移す |

### Step 2: ブラウザの開発者ツールで GET と応答を見る（30分）

ブラウザとアプリの間のやり取りを両側から見ます。アプリはまだ無いので、Python に入っている小さな Web サーバー（頼まれたページを返すプログラム）を代わりに使います。

#### Web サーバーを起動する

`redmine-clone` の中で次の命令を打ちます。

```text
poetry run python -m http.server 8000 --bind 127.0.0.1
```

`-m http.server` は Python に入っている `http.server` モジュール（関数などをまとめた Python のファイル）を動かす指定です。このモジュールは今いるフォルダの中のファイルをブラウザに返します。`8000` はポート番号（1 台のパソコンの中で通信の窓口を分ける番号）です。`--bind 127.0.0.1` は「このパソコンの中からだけ受け付ける」という指定で、同じネットワークのほかのパソコンからは開けません。

`Serving HTTP on 127.0.0.1 port 8000` と出たら起動しています。この命令は止めるまで動き続けます。プロンプトは戻りません。

#### ブラウザを用意する

この教材ではブラウザに Chrome か Edge を使います。この 2 つは開発者ツールの画面がほぼ同じです。

Windows には Edge が最初から入っています。そのまま Edge を使います。

macOS では Day 1 で入れた Chrome を使います。macOS に最初から入っている Safari は、開発者ツールが設定を変えるまで出てこず、画面の名前も Chrome と違います。Day 1 の手順で Chrome を入れていないときは、Day 1 の「始める前に」の節へ戻って入れてから続けます。

日本語の設定のパソコンでは Chrome と Edge の開発者ツールも日本語で表示されます。本文では英語の名前の後ろのかっこに日本語の表示名を書きます。

#### ブラウザで開き、開発者ツールで見る

Day 1 で入れた Chrome（Edge を使う人は Edge）を開き、アドレス欄に次の URL（ページの住所）を打って Enter を押します。

```text
http://127.0.0.1:8000/
```

![Web サーバーが返したフォルダの一覧](./screenshots/day03/directory-listing.png)

`Directory listing for /` という見出しと、`redmine-clone` の中のファイルの一覧が出ます。ブラウザが「`/` のページをください」と頼み、Web サーバーがフォルダの一覧を HTML にして返した結果です。

次に開発者ツールを開きます。Windows は F12 キーを押します。ノート PC で F12 を押しても開かないときは Fn キーを押したまま F12 を押します。それでも開かなければ Ctrl・Shift・I の 3 つのキーを同時に押します。Edge では初めて開くときに確認の画面が出るので「開く」を押します。macOS は Command・Option・I の 3 つのキーを同時に押します。

開発者ツールの文字は、英語で出る場合と日本語で出る場合があります。この教材は英語の名前で書き、日本語の名前を下の表に並べます。

| 英語の画面 | 日本語の画面 | 何の名前か |
|-----------|-------------|-----------|
| Network | ネットワーク | 頼んだものと返事を並べるタブ |
| Elements | 要素 | 読み込んだ HTML を見るタブ（Step 3 で使う） |
| Name | 名前 | Network タブの一覧の左の列 |
| Headers | ヘッダー | 1 行を選んだときに右に出るタブ |

開いた画面の上の並びから Network タブを選びます。並びに見当たらないときは並びの右端の `>>` を押すと残りのタブが出ます。その状態でページを読み込み直します（Windows は F5、macOS は Command+R）。

Network タブに行が増えます。`Name` が `127.0.0.1` の行をクリックし、Headers（頼みと返事に付いている見出しの情報）を開くと次の値が見えます。日本語の画面では項目の名前も日本語になります。

| 項目 | 日本語の画面 | 値 | 意味 |
|------|-------------|-----|------|
| Request URL | リクエスト URL | `http://127.0.0.1:8000/` | 頼んだページの住所 |
| Request Method | リクエスト メソッド | `GET` | 「ページを見せて」という頼み方 |
| Status Code | ステータス コード | `200 OK` | 「頼まれたものを返しました」という返事の番号 |


`favicon.ico` という行も増えます。この行の Status（「ステータス」）は `404` のことがあります。ブラウザはタブに出す小さな絵を自動で頼みます。今のフォルダの一番外側にはその絵が無いので「ありません」と返されています。

#### URL の読み方

```text
http://127.0.0.1:8000/nothing
```

| 部分 | 例 | 意味 |
|------|-----|------|
| スキーム | `http` | やり取りの決まりの名前 |
| ホスト | `127.0.0.1` | 相手のパソコン。`127.0.0.1` は自分自身を指す |
| ポート | `8000` | 相手のパソコンの中の窓口 |
| パス | `/nothing` | 窓口に頼むページの名前 |

この URL をアドレス欄に打って開きます。

![無いページを頼んだときの 404 の画面](./screenshots/day03/not-found.png)

`Error code: 404` と `File not found` が出ます。`nothing` という名前のファイルはフォルダに無いので Web サーバーは `404`（見つかりません）を返しました。Network タブの Status も `404` になります。

#### ターミナル側のログを見る

Web サーバーを起動したターミナルに戻ります。

![Web サーバーのターミナルに出たログと Ctrl+C で止めた結果](./screenshots/day03/http-server-log.png)

頼まれるたびに 1 行ずつ文字が出ています。サーバーが自分の動きを書き出したこの行をログと呼びます。`"GET / HTTP/1.1" 200` は「`/` を `GET` で頼まれ、`200` を返した」という意味です。`"GET /nothing HTTP/1.1" 404` は無いページを頼まれて `404` を返したログです。

`404` の記録のすぐ上には `code 404, message File not found` という行も出ます。`404` を返したときに Web サーバーが書き足す説明の行です。favicon の `404` のときも同じ行が出ます。


ブラウザの Network タブとターミナルのログは、同じやり取りを両側から見ています。ブラウザ側は「頼んだもの」と「受け取った返事」を並べます。サーバー側は「頼まれたもの」と「返した返事」を書き出します。明日からはアプリがサーバーの側に立ちます。

#### ステータスコードと頼み方

アプリを作っていくと次のステータスコードに出会います。

| コード | 意味 | アプリで出る場面 |
|--------|------|-----------------|
| `200` | 頼まれたものを返した | 画面がふつうに開いたとき |
| `302` | 別のページへ行ってほしい | ログインした後に一覧の画面へ移るとき |
| `403` | 見る権限が無い | 他の人のプロフィールを編集しようとしたとき |
| `404` | 見つからない | 無いページや消したタスクを開いたとき |
| `500` | サーバーの中でエラーが起きた | アプリのコードに誤りがあるとき |

頼み方には `GET` のほかに `POST` があります。`GET` は「ページを見せて」、`POST` は「入力した内容を受け取って」です。ログインやタスクの登録のように、フォーム（名前やパスワードを打ち込む欄と送信のボタンが並んだ画面の部分）に書いた内容を送るときは `POST` を使います。

確かめ終わったら、ターミナルで Ctrl+C を押して Web サーバーを止めます。`Keyboard interrupt received, exiting.` と出てプロンプトが戻ります。

#### 確認ポイント

- `http://127.0.0.1:8000/` でファイルの一覧が出て、Network タブの Status が `200` になっている
- `http://127.0.0.1:8000/nothing` で `404` の画面が出る
- ターミナルの記録に `"GET / HTTP/1.1" 200` と `"GET /nothing HTTP/1.1" 404` がある（`404` の行のすぐ上には `code 404, message File not found` の行もある）

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| `Address already in use` を含む文（macOS・Linux）。`[WinError 10048]` の文が出るか、エラーが出ずに 2 つ目の Web サーバーも起動する（Windows） | 別のターミナルで同じ番号の Web サーバーが動いている | 動いているターミナルで Ctrl+C を押して止め、Web サーバーは 1 つだけにする。止めるターミナルが見つからなければ `8000` を `8001` に変え、URL の番号も `8001` にする |
| ブラウザに「このサイトにアクセスできません」と出る | Web サーバーが動いていない、か番号が違う | ターミナルで `Serving HTTP on 127.0.0.1 port 8000` が出たままか確かめる |
| 一覧に `pyproject.toml` が無い | `redmine-clone` の外で起動した | Ctrl+C で止め、`cd ~/projects/redmine-clone` してから起動し直す |
| Network タブに何も出ない | 開発者ツールを開く前にページを読み込んだ | Network タブを開いたまま、ページを読み込み直す |
| F12 を押しても開発者ツールが開かない | ノート PC で F12 が音量などの別のキーになっている | Fn キーを押したまま F12 を押すか、Ctrl・Shift・I を同時に押す（macOS は Command・Option・I） |

### Step 3: 配布の base.html を読んで HTML のタグと Bootstrap の class を知る（30分）

アプリの画面はどれも `app/templates/base.html` を外枠にして作ります。上の帯と下の帯はこのファイルが描きます。今日はこのファイルを読み、どの行が画面のどこになるかを確かめます。ファイルは書き換えません。

#### ブラウザで開く

Step 2 と同じ命令で Web サーバーを起動し、次の URL を開きます。

```text
http://127.0.0.1:8000/app/templates/base.html
```

冒頭の「今日のゴール」の画像と同じ画面が出ます。左上に `Redmine Clone` の文字が出ます。中ほどに `{%` で始まる見慣れない文字が並び、その下の中央に `© Redmine Clone` が出ます。帯の色はまだ付いていません。理由はこの後の「頭の部分を読む」で説明します。

VS Code でも同じファイルを開きます。File > Open Folder で `projects` の中の `redmine-clone` を選び、左の一覧から `app`・`templates`・`base.html` の順にクリックします。`Do you trust the authors of the files in this folder?` という問いが出たら Day 1 と同じく `Yes, I trust the authors` を選びます。中身は購入した配布物なので、信頼して開いて構いません。

#### 頭の部分を読む

`base.html` の 1 行目から 10 行目です。読むだけで、打ちません。

```text
<!DOCTYPE html>
<html lang="ja">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>{% block title %}Redmine Clone{% endblock %}</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet" />
    <link href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/bootstrap-icons.min.css" rel="stylesheet" />
    <link href="{{ url_for('static', filename='tokens.css') }}" rel="stylesheet" />
  </head>
```

HTML は名前を `<` と `>` で囲んだタグで中身をはさみます。`<html>` と `</html>` がその例です。前を開始タグ、`/` の付いた後ろを終了タグと呼びます。`<head>` の中はページの情報で、画面には出ません。`<title>` の中身はブラウザのタブに出る題名です。

今日のタブには `{% block title %}Redmine Clone{% endblock %}` がそのまま出ます。`{%` の部分が文字のまま出る理由はこの Step の後半の「残りの部分と `{%` の行」で説明します。

1 行目から 5 行目は、どの HTML のファイルにもほぼ同じ形で書く決まった行です。

| 行 | 意味 |
|----|------|
| `<!DOCTYPE html>` | 「このファイルは今の決まりの HTML で書いた」という印 |
| `<html lang="ja">` | `lang="ja"` は「ページの言葉は日本語」という印。ブラウザの読み上げや翻訳の機能が読む |
| `<meta charset="UTF-8" />` | ファイルの文字は UTF-8（日本語も表せる文字の決まり）で書いた、という印。無いと日本語が読めない記号に化けることがある |
| `<meta name="viewport" …>` | スマートフォンで開いたとき、画面の幅に合わせて表示させる指定 |

`<link>` の行は見た目の決まりを書いた CSS（色や余白を決める言葉）のファイルを読み込みます。読み込む先は Bootstrap（よく使う見た目を class の名前で使えるようにした部品集）です。ファイルは CDN（ファイルを配る専用のサーバー）からインターネット越しに届きます。だから配布物の中に Bootstrap のファイルはありません。

`<link>` は 3 行あります。

| 行 | 読み込むもの |
|----|------|
| 7 行目 | Bootstrap の CSS |
| 8 行目 | Bootstrap Icons（Bootstrap の仲間のアイコン集）。Day 28 のダッシュボードでフォルダや砂時計の絵を出すのに使う |
| 9 行目 | 配布物の `app/static/tokens.css`。このアプリの色・角の丸み・影を決めた CSS で、作者が書いて配布物に入れた |

9 行目の `href` には `{{` で始まる Jinja（Python に似た命令を HTML の中へ書き込むための書き方。この Step の後半で説明します）の書き方が入っています。アプリを動かすと Flask がこの部分を `/static/tokens.css` に書き換えます。今日は Flask を動かしていないので書き換わらず、ブラウザは `{{` の文字のままのファイルを探して見つけられません。Network タブには、この行が `404` で並びます。帯の色や灰色の背景はこの CSS が付けるので、今日の画面はまだ白いままです。Day 6 で Flask がこの画面を返すようになると、白い帯の下に線が引かれ、背景が薄い灰色になります。

#### 帯の部分を読む

11 行目から 25 行目です。ここも読むだけです。

```text
  <body data-endpoint="{{ request.endpoint or '' }}">
    <nav class="navbar navbar-expand-lg navbar-light rc-navbar">
      <div class="container-fluid">
        <a class="navbar-brand" href="{{ url_for('main.index') }}">Redmine<span class="brand-mark"> Clone</span></a>
        <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#navbarNav">
          <span class="navbar-toggler-icon"></span>
        </button>
        <div class="collapse navbar-collapse" id="navbarNav">
          <ul class="navbar-nav me-auto">
          </ul>
          <ul class="navbar-nav">
          </ul>
        </div>
      </div>
    </nav>
```

`<body>` から下が画面に出る部分です。`<head>` の中は画面に出ず、`<body>` の中だけが描かれます。

`<body>` のタグに付いている `data-endpoint="…"` は、今どの画面を見ているかを CSS に伝える印です。`{{ request.endpoint or '' }}` の部分が、Flask がページを返すたびにその画面の名前へ書き換わります。配布の `tokens.css` はこの印を読んで、ナビの中で「今いる場所」のリンクに印を付けます。今日は `{{` のままなので効きません。ナビにリンクが並ぶ Day 14 に効き目が見えます。

タグは入れ子にできます。`<nav>` の中に `<div>` があり、その中に `<a>` があります。段ボールの中に小さな箱を入れるのと同じで、外のタグが中のタグをまとめます。字下げは入れ子の深さを見やすくするためのもので、ブラウザは字下げを見ません。

| タグ | 役割 | このファイルでの使いみち |
|------|------|------------------------|
| `<nav>` | 移動のためのリンクをまとめる | 上の帯 |
| `<div>` | 中身をまとめる箱。それ自体に意味は無い | 帯の中の並び |
| `<a href="...">` | リンク。`href` が行き先 | 左上の `Redmine Clone` |
| `<button>` | 押せるボタン | 幅の狭い画面で帯の右端に出るメニューのボタン |
| `<span>` | 文字や絵の一部をまとめる小さな箱 | ` Clone` の文字と、ボタンの中の三本線の絵 |
| `<ul>` | 箇条書きの一覧 | メニューの項目を入れる場所。今は空 |
| `<table>` | 表 | このファイルには無い。タスク一覧の画面で使う |

`<button>` の `data-bs-toggle="collapse"` と `data-bs-target="#navbarNav"` は、Bootstrap の JavaScript（ページの中で動くプログラム）が読む印です。「このボタンを押したら、`id="navbarNav"` の部分を開いたり閉じたりする」という意味になります。ブラウザの横幅を狭めると、帯の右に三本線のボタンが出ます。

`id="navbarNav"` の `id` は、ページの中の 1 つのタグにだけ付ける名前です。同じ id を 2 つのタグに付けてはいけない決まりなので、名前で 1 か所を指せます。`data-bs-target="#navbarNav"` の `#` は「この id のタグ」を指す書き方です。

`<ul>` の中が空なのは、メニューの項目をアプリの機能ができた日に 1 つずつ足すからです。

`class="navbar navbar-expand-lg navbar-light rc-navbar"` のように、`class` には空白で区切って名前を並べます。ほとんどは Bootstrap が見た目のために決めた名前で、意味は Bootstrap の CSS が決めています。`rc-` で始まる名前と `brand-mark` は、配布の `tokens.css` が決めた名前です。覚えなくても進められます。

| class | 見た目 |
|-------|--------|
| `navbar` | 横長の帯にする |
| `navbar-light` | 明るい背景の帯にし、中の文字を暗い色にする |
| `rc-navbar` | 帯を白くして下に線を引く（`tokens.css` の名前。今日は効かない） |
| `brand-mark` | ` Clone` の文字をアプリの色（赤）にする（`tokens.css` の名前。今日は効かない） |
| `navbar-expand-lg` | 画面の横幅が広いときはメニューを横に並べ、狭いときは三本線のボタンの中へしまう |
| `container-fluid` | 画面の横幅いっぱいに広げ、左右に少し余白を付ける |
| `navbar-brand` | 帯の左のアプリの名前を、少し大きな文字にする |
| `navbar-toggler`・`navbar-toggler-icon` | 三本線のボタンと、その中の三本線の絵 |
| `collapse`・`navbar-collapse` | 三本線のボタンで開いたり閉じたりする部分にする |
| `navbar-nav` | 中の項目をメニューの並びにする |
| `me-auto` | 右側に空きを広げ、次の `<ul>` を帯の右端へ寄せる |

開発者ツールを右側に開くとページを表示する幅が狭くなります。幅が 992 ピクセルより狭いと `navbar-expand-lg` の決まりで帯の右端に三本線のボタンが出ます。冒頭の画像と見た目が違ってもファイルの中身は同じです。


#### Bootstrap が届かないときの画面

インターネットにつながっていないと Bootstrap の CSS が届きません。そのときは次のような画面になります。

![Bootstrap の CSS が届かなかったときの画面](./screenshots/day03/base-without-css.png)

文字が明朝体（細い線のはらいのある書体）になり、`Redmine Clone` が青い下線つきのリンクに変わって左上に詰まります。HTML のタグは前の画面と同じです。class の意味を決める CSS が無いと見た目が付きません。画面の見た目は HTML ではなく CSS が決めています。

#### 開発者ツールで class を変えてみる

開発者ツールの Elements タブ（日本語の画面では「要素」。ブラウザが読み込んだ HTML をタグの入れ子のまま表示する画面）を開きます。`<nav class="navbar navbar-expand-lg navbar-light rc-navbar">` の行を探し、`"` で囲まれた class の値の部分をダブルクリックします。値の全体が書き換えられる状態になり、文字が選ばれた色になります。

このまま文字を打つと、選ばれた値の全体が打った文字に置き換わります。今の名前を残したまま `bg-primary` を 1 つ足すために、次の順で操作します。

1. 右矢印キー（→）を 1 回押す。選ばれた色が消え、カーソルが値のいちばん最後（`rc-navbar` の最後の文字の後ろ）に移る
2. 空白を 1 つ打つ
3. `bg-primary` と打って Enter を押す

途中で値を消しすぎたときは Esc キーを押すと、書き換える前の値に戻ります。

![bg-primary を足したときの画面](./screenshots/day03/base-bg-primary.png)

白かった帯が青い帯に変わります。`bg-primary` は Bootstrap の主な色（青）の背景にする class です。class を 1 つ足すだけで、その名前の見た目が加わります。

ページを読み込み直すと白に戻ります。開発者ツールで変えたのはブラウザが持っている写しだけです。`base.html` のファイルは変わっていません。

読み込み直すと Network タブの `base.html` の行とターミナルの記録に `304` が出ることがあります。`304` は「前に渡したものから変わっていない」という返事です。ブラウザは前に受け取った `base.html` を手元にしまっています。読み込み直すときは「この日時より後に変わっていたら送って」と頼みます。ファイルが変わっていなければ Web サーバーは中身を送らず `304` だけを返します。ブラウザはしまっておいた書き換え前の中身から画面を作り直します。だから帯は白に戻ります。

#### 残りの部分と `{%` の行

27 行目から最後の 38 行目までです。26 行目は空の行です。

```text
    <main>
      {% for category, message in get_flashed_messages(with_categories=true) %}
      <div class="flash-area"><div class="alert alert-{{ 'danger' if category == 'error' else category }} mb-0">{{ message }}</div></div>
      {% endfor %}
      {% block content %}{% endblock %}
    </main>

    <footer class="rc-footer py-3 text-center">© Redmine Clone</footer>

    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
  </body>
</html>
```

`<main>` はページの主な中身をまとめるタグです。最後の 2 行の `</body>` と `</html>` は、11 行目の `<body>` と 2 行目の `<html>` を閉じる終了タグです。開始タグと終了タグは、後から開いたものを先に閉じる順で並びます。

`<script>` の行は Bootstrap の JavaScript のファイルを読み込みます。幅の狭い画面で三本線のボタンを押すとメニューが開くのはこのファイルの働きです。

`{%` と `%}`、`{{` と `}}` で囲んだ部分は HTML ではありません。Jinja（Python に似た命令を HTML の中へ書き込むための書き方）の記号です。`{% for ... %}` は Day 2 の `for` と同じくり返しで、`{% block content %}` は各画面の中身を差し込む場所です。

今日のブラウザは `{%` の行をそのまま文字として表示しました。タブの題名に `{% block title %}` が出たのも同じ理由です。Web サーバーがファイルを書き換えずに返したからです。アプリができた後は Flask が `{%` と `{{` の部分を実行します。ブラウザに返すのは実行した結果の HTML だけです。Jinja の書き方は Day 6 で学びます。

`<footer>` は下の帯です。`py-3` は上下の余白、`text-center` は中央ぞろえです。`rc-footer` は白い背景・上の線・控えめな文字の色を付ける `tokens.css` の名前で、Day 6 から効きます。

確かめ終わったら、ターミナルで Ctrl+C を押して Web サーバーを止めます。

#### 確認ポイント

- `http://127.0.0.1:8000/app/templates/base.html` で左上に `Redmine Clone` が出る
- 開発者ツールで class に `bg-primary` を足すと帯が青くなり、読み込み直すと白に戻る
- VS Code で開いた `base.html` の中身が、読み込み直した後も変わっていない

#### よくあるエラー

| エラーメッセージ | 原因 | 直し方 |
|-----------------|------|--------|
| 文字が明朝体になり、`Redmine Clone` が青い下線つきで左上に詰まる | インターネットにつながっていないので Bootstrap が届かない | つながる場所で読み込み直す。Step 3 の内容は、この画面でもタグを読む分には進められる |
| `Error code: 404` が出る | URL の打ち間違いか、Web サーバーを `redmine-clone` の外で起動した | URL の `app/templates/base.html` のつづりを見直す。Step 2 の表の直し方で起動し直す |
| VS Code の左の一覧に `app` が無い | `projects` を開いたまま、`redmine-clone` を開いていない | File > Open Folder で `redmine-clone` を選び直す |
| class を書き換えたら帯が低くなり、文字が詰まった。Elements の行は `class="bg-primary"` だけになっている | ダブルクリックで値の全体が選ばれたまま打ったので、`navbar` などの名前が消えた | ページを読み込み直して元に戻し、手順 1 の右矢印キーを押してから足し直す |
| 開発者ツールで書き換えた後、白に戻せない | 書き換えた値が残っている | ページを読み込み直す。ファイルは変わっていないので元に戻る |

## 今日手に入れたもの

Poetry 2.5.1 を入れ、配布物を `projects` の中の `redmine-clone` に展開しました。`poetry install` で `.venv` に部品が入り、`poetry run flask --version` が動きました。

ブラウザの Network タブとターミナルのログで、同じ `GET` のやり取りを両側から見ました。`200` と `404` の違いも見ました。

`base.html` を読み、タグの入れ子と Bootstrap の class が画面のどこになるかを確かめました。

## 今日学んだ用語

| 用語 | 意味 |
|------|------|
| Poetry | 部品の一覧（`pyproject.toml` と `poetry.lock`）を読んで、部品をまとめて入れる道具 |
| 仮想環境 | アプリ専用の部品置き場。このアプリでは `redmine-clone` の中の `.venv` |
| `poetry run` | 後ろの命令を仮想環境の Python で実行する |
| PATH | ターミナルが命令を探しに行くフォルダの一覧 |
| リクエストとレスポンス | ブラウザの頼み（リクエスト）と、相手からの返事（レスポンス） |
| ステータスコード | レスポンスに付く番号。`200` は成功、`404` は見つからない |
| ログ | サーバーが頼まれるたびにターミナルへ書き出す 1 行。頼まれた URL と返した番号が入る |
| URL | ページの住所。スキーム・ホスト・ポート・パスでできている |
| タグ | `<nav>` と `</nav>` のように HTML で中身をはさむ印 |
| class | タグに付ける名前。Bootstrap はこの名前で見た目を決める |

## 理解チェック

今日見た画面とログを思い出しながら答えてみてください。答えは各問のすぐ下にあります。

**Q1. `poetry run flask --version` は動くのに、`poetry run` を付けない `flask --version` はエラーになります。なぜですか。**

A. Flask は `redmine-clone` の中の `.venv` にだけ入っているためです。`poetry run` を付けると `.venv` の中の命令が使われます。付けないとターミナルは PATH のフォルダだけを探すので、`flask` が見つかりません。

**Q2. Web サーバーを起動して `http://127.0.0.1:8000/pyproject.toml` を開くと、ステータスコードはいくつになりますか。**

A. `200` です。`pyproject.toml` は `redmine-clone` の中にあるファイルです。Web サーバーはその中身を返します。ターミナルには `"GET /pyproject.toml HTTP/1.1" 200` のログが出ます。

Chrome と Edge では画面に何も出ません。代わりにファイルがダウンロードされます。Web サーバーが `.toml` というファイルの種類を知らないためです。知らない種類のファイルは「画面に出す文書」ではなく「ただのデータ」として返します。ダウンロードになったときも頼んだファイルは届いています。だから `200` です。

**Q3. 開発者ツールで class に `bg-primary` を足した後、ページを読み込み直すと白い帯に戻りました。なぜですか。**

A. 開発者ツールで変えたのはブラウザが持っている写しだけだからです。`base.html` のファイルは変わっていません。読み込み直すとブラウザは Web サーバーにもう一度頼みます。ファイルが変わっていなければ返事は `304` です。そのときブラウザは手元にしまっておいた書き換え前の中身から画面を作ります。どちらの場合も画面はファイルの中身どおりの白い帯に戻ります。

## 次回予告

Day 4 からアプリのコードを書きます。最初に Git（ファイルの変更を記録する道具）を使い始めます。

そのあと `app` の中にアプリを組み立てる関数を書き、Flask の Web サーバーを起動します。ブラウザへ最初に返ってくるのは、今日見たのと同じ `404` です。明日はなぜ `404` になるのかをアプリの側から確かめます。

---

## 次に読むもの

- 前の日: [Day 2](./day02_if・for・関数・importを対話モードで試す.md)
- 次の日: [Day 4](./day04_Gitで記録を始めcreate_appでアプリを起動する.md)
- 最初の日: [Day 1](./day01_ターミナルを開きPythonを入れて値と変数を試す.md)

<!-- textlint-disable ja-technical-writing/ja-no-mixed-period, ja-technical-writing/no-doubled-conjunction, ja-technical-writing/no-exclamation-question-mark -->

---

## 奥付

| | |
|---|---|
| タイトル | Day 3: Poetry で部品を入れ、HTTP と HTML を見る |
| 著者 | 磯貝光佑 |
| 版 | 第1版（2026年10月31日） |

© 2026 磯貝光佑

本書は購入者個人の利用に限ります。本書に掲載されたコードの写経、および自分のプロジェクトへの転用・改変は自由です。本書（PDF・Markdown）および付属コードの再配布・転売・第三者との共有は、形態を問わず禁止します。

<!-- textlint-enable ja-technical-writing/ja-no-mixed-period, ja-technical-writing/no-doubled-conjunction, ja-technical-writing/no-exclamation-question-mark -->
