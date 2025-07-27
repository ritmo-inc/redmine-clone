# 🆘 初心者のための FAQ（よくある質問）

## 🎯 このページについて

30 日間の学習中に**よく出てくる質問と解決方法**をまとめました。困った時は、まずここを確認してください！

---

## 🚀 **環境構築・起動に関する質問**

### ❓ Q1: `poetry install` でエラーが出る

**症状**: `poetry install` を実行するとエラーメッセージが表示される

**解決方法**:

```bash
# 1. Poetryが正しくインストールされているか確認
poetry --version

# 2. Python 3.8以上がインストールされているか確認
python --version

# 3. ロックファイルを更新
poetry lock

# 4. 再度インストール
poetry install
```

**磯貝さんからのアドバイス**: 往々にして、この問題は Python のバージョンが古いことが原因です。馬で例えると、古い馬具では新しい馬に乗れないのと同じですね。

---

### ❓ Q2: アプリが起動しない・画面が表示されない

**症状**: `task run` や `poetry run python wsgi.py` を実行しても画面が表示されない

**解決方法**:

```bash
# 1. ポートが使用されているか確認
lsof -i :5000

# 2. 別のポートで起動してみる
FLASK_RUN_PORT=5001 poetry run python wsgi.py

# 3. データベースファイルの確認
ls -la instance/

# 4. 権限問題の場合
chmod 755 instance/
```

**よくある原因**:

- 他のアプリケーションがポート 5000 を使用中
- データベースファイルの権限問題
- 環境変数の設定不足

---

### ❓ Q3: ブラウザで「このサイトにアクセスできません」

**症状**: ブラウザで `http://127.0.0.1:5000` にアクセスできない

**解決方法**:

1. **アプリが正常に起動しているか確認**

   - ターミナルに `Running on http://127.0.0.1:5000` と表示されるか

2. **URL を正確に入力**

   - `http://127.0.0.1:5000` または `http://localhost:5000`

3. **ファイアウォールの確認**
   - セキュリティソフトがブロックしていないか

---

## 💾 **データベース・データに関する質問**

### ❓ Q4: 「テーブルが存在しません」エラー

**症状**: `sqlite3.OperationalError: no such table: user` などのエラー

**解決方法**:

```bash
# 1. データベースを初期化
poetry run python -c "from app import create_app, db; app = create_app(); app.app_context().push(); db.create_all()"

# 2. または setup.py を実行
poetry run python setup.py

# 3. マイグレーションの実行
poetry run flask db upgrade
```

**理解のコツ**: データベースは「空の本棚」のようなもの。最初に「本棚の設計図（テーブル）」を作る必要があります。

---

### ❓ Q5: 作成したデータが消える・保存されない

**症状**: タスクやユーザーを作成したのに、アプリを再起動すると消えている

**原因と解決方法**:

1. **データベースファイルの問題**

```bash
# データベースファイルの場所確認
ls -la instance/site.db

# 権限確認
chmod 666 instance/site.db
```

2. **トランザクションの問題**
   - フォーム送信後に必ず `db.session.commit()` が実行されているか確認

---

## 🔐 **ログイン・ユーザー管理に関する質問**

### ❓ Q6: ログインできない・パスワードが間違っていると表示される

**症状**: 正しいパスワードを入力してもログインできない

**解決方法**:

1. **ユーザーが正しく登録されているか確認**

```bash
# ユーザー確認用の簡単なスクリプト
poetry run python -c "
from app import create_app, db
from app.models.user import User
app = create_app()
app.app_context().push()
users = User.query.all()
for user in users:
    print(f'ID: {user.id}, Name: {user.name}, Email: {user.email}')
"
```

2. **パスワードのハッシュ化確認**

   - パスワードが平文で保存されていないか確認

3. **メールアドレスの大文字小文字**
   - 登録時とログイン時で大文字小文字が異なっていないか

---

### ❓ Q7: 「このページにアクセスするにはログインが必要です」と表示される

**症状**: ログインしているのに認証が必要と表示される

**解決方法**:

1. **セッションの確認**

```python
# ブラウザの開発者ツールでCookieを確認
# session という名前のCookieが存在するか
```

2. **SECRET_KEY の確認**

   - `.env` ファイルに正しい SECRET_KEY が設定されているか

3. **ブラウザの Cookie をクリア**
   - 開発者ツール → Application → Cookies → 削除

---

## 🎨 **画面表示・デザインに関する質問**

### ❓ Q8: CSS が効かない・画面のレイアウトが崩れる

**症状**: Bootstrap が効かない、スタイルが適用されない

**解決方法**:

1. **テンプレートの継承確認**

```html
<!-- 各ページの先頭に必ず記述 -->
{% extends 'base.html' %}
```

2. **静的ファイルの読み込み確認**

```html
<!-- base.htmlでBootstrapが正しく読み込まれているか -->
<link
  href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css"
  rel="stylesheet"
/>
```

3. **ブラウザのキャッシュクリア**
   - Ctrl+Shift+R（Windows）または Cmd+Shift+R（Mac）

---

### ❓ Q9: 画像やアイコンが表示されない

**症状**: Font Awesome アイコンや画像が表示されない

**解決方法**:

1. **CDN の確認**

```html
<!-- Font Awesomeが正しく読み込まれているか -->
<link
  rel="stylesheet"
  href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css"
/>
```

2. **ネットワーク接続の確認**
   - インターネット接続が安定しているか

---

## 🔧 **コード・プログラミングに関する質問**

### ❓ Q10: 「NameError: name 'xxx' is not defined」エラー

**症状**: 変数や関数が定義されていないエラー

**よくある原因と解決方法**:

1. **インポート忘れ**

```python
# ❌ 間違い
def create_task():
    task = Task(title="新しいタスク")

# ✅ 正しい
from app.models.task import Task
def create_task():
    task = Task(title="新しいタスク")
```

2. **スペルミス**

   - 変数名や関数名のタイプミスを確認

3. **インデント（字下げ）の問題**
   - Python では字下げが重要

---

### ❓ Q11: フォームの送信ができない・データが保存されない

**症状**: フォームを送信してもデータが保存されない

**解決方法**:

1. **CSRF トークンの確認**

```html
<form method="POST">
  {{ form.hidden_tag() }}
  <!-- これが必要 -->
  <!-- フォームの内容 -->
</form>
```

2. **フォームバリデーションの確認**

```python
if form.validate_on_submit():  # この条件が重要
    # データ保存処理
    db.session.commit()  # これも忘れずに
```

---

## 📱 **機能別のよくある質問**

### ❓ Q12: タスクの作成はできるが編集ができない

**解決方法**:

1. **権限の確認**

   - 作成者または管理者権限があるか

2. **URL の確認**

   - `/task/edit/<id>` の URL が正しいか

3. **テンプレートの確認**
   - 編集フォームが正しく表示されているか

---

### ❓ Q13: 検索機能が動かない

**解決方法**:

1. **JavaScript エラーの確認**

   - ブラウザの開発者ツールでコンソールエラーを確認

2. **検索フォームの確認**

```html
<form method="GET" action="{{ url_for('search.index') }}">
  <input type="text" name="q" required />
  <button type="submit">検索</button>
</form>
```

---

## 🆘 **緊急時の対処法**

### 🚨 アプリが完全に動かなくなった場合

1. **バックアップから復旧**

```bash
# Gitで前の状態に戻す
git log --oneline  # コミット履歴を確認
git reset --hard <前のコミットID>
```

2. **データベースのリセット**

```bash
# データベースファイルを削除して再作成
rm instance/site.db
poetry run python setup.py
```

3. **環境の再構築**

```bash
# 仮想環境を削除して再作成
rm -rf .venv
poetry install
```

---

## 🎯 **学習のコツ・心構え**

### 💪 エラーを恐れない

**エラーは成長のチャンス**: エラーメッセージは「先生」だと思って、しっかりと読みましょう。

**例え話**: 料理で失敗した時、「なぜ失敗したか」を理解すれば、次はもっと美味しく作れるのと同じです。

### 🔍 デバッグのコツ

1. **エラーメッセージをしっかり読む**
2. **最後に変更した部分を疑う**
3. **一つずつ確認していく**
4. **動いていた状態と比較する**

### 📝 記録を残す

**成功パターンを記録**: 解決できた時の手順をメモに残しておくと、同じ問題が起きた時に素早く対処できます。

---

## 📞 **まだ解決しない場合は**

### 🔍 参考リソース

- **Flask 公式ドキュメント**: https://flask.palletsprojects.com/
- **Bootstrap 公式ドキュメント**: https://getbootstrap.com/
- **SQLAlchemy 公式ドキュメント**: https://docs.sqlalchemy.org/

### 💬 質問する時のコツ

1. **エラーメッセージの全文をコピー**
2. **どの手順で問題が起きたかを説明**
3. **環境情報を共有**（OS、Python バージョンなど）

---

## 🎉 **最後に**

**プログラミングは試行錯誤の連続です**。エラーが出ることは普通のことで、それを乗り越えることで確実にスキルアップできます。

**磯貝さんからのメッセージ**: 往々にして、一番大きく成長するのは問題に直面した時です。馬術でも、馬が言うことを聞かない時こそ、人馬一体の関係が深まるものです。

**この FAQ で解決しない場合は、遠慮なく質問してください！** 🤝

---

**更新日**: 2025 年 7 月 25 日
**バージョン**: v1.0
**作成者**: 内田祐貴（うちだ ゆうき）
