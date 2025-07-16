# 🎓 初心者向け Flask 学習チュートリアル

## このファイルの目的

プログラミング初心者が、Flask を使った Web アプリケーション開発を **段階的に** 学習できるようにサポートします。

## 📖 学習の順序

### Phase 1: 基本理解（1-7 日目）

#### 1. Web アプリケーションとは？

- **例**: オンラインの住所録や家計簿アプリ
- ブラウザ（Chrome, Firefox）でアクセスする
- データを保存・表示・編集できる

#### 2. Flask とは？

- Python で書かれた Web アプリケーション作成ツール
- **例**: レゴブロックのようなもの。基本的な部品を組み合わせて大きな作品を作る

#### 3. 最初に作る機能：ユーザー登録

```python
# app/routes/user.py (超シンプル版)
@user_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        # フォームからデータを取得
        name = request.form.get("name")
        email = request.form.get("email")

        # データベースに保存
        user = User(name=name, email=email)
        db.session.add(user)
        db.session.commit()

        return "登録完了！"

    # GET: 登録フォームを表示
    return render_template("user/register.html")
```

### Phase 2: データベース操作（8-14 日目）

#### 4. データベースとは？

- **例**: エクセルの表のようなもの
- 行（レコード）= 1 人のユーザー情報
- 列（カラム）= 名前、メールアドレスなど

#### 5. モデルの理解

```python
# app/models/user.py (超シンプル版)
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)

    def __repr__(self):
        return f"<User {self.name}>"
```

### Phase 3: フォーム処理（15-21 日目）

#### 6. HTML フォームと Python の連携

```html
<!-- templates/user/register.html -->
<form method="POST">
  <input type="text" name="name" placeholder="お名前" />
  <input type="email" name="email" placeholder="メールアドレス" />
  <button type="submit">登録</button>
</form>
```

### Phase 4: 機能拡張（22-30 日目）

#### 7. プロジェクト・タスク機能

- ユーザーができるようになったら
- 同じパターンでプロジェクト機能を追加
- さらにタスク機能を追加

## 🚫 初心者が避けるべき複雑な概念

### ❌ 避けるべきもの

1. **API 設計**: `/api/users` のような JSON 処理
2. **型アノテーション**: `def func(name: str) -> bool:`
3. **複雑なデコレータ**: `@require_permission`, `@validate_json`
4. **非同期処理**: `async/await`
5. **複雑なセキュリティ**: JWT、OAuth2

### ✅ 最初に覚えるべきもの

1. **基本的なルート**: `@app.route("/users")`
2. **シンプルなフォーム処理**: `request.form.get("name")`
3. **基本的なデータベース操作**: `User.query.all()`
4. **テンプレート表示**: `render_template("index.html")`

## 💡 学習のコツ

### 1. 一度に一つだけ覚える

```python
# ❌ 一度にたくさん覚えようとしない
@app.route("/api/users/<int:user_id>", methods=["GET", "POST", "PUT", "DELETE"])
@login_required
@admin_required
def handle_user_api(user_id: int) -> ResponseType:
    # 複雑すぎる

# ✅ 一つずつ覚える
@app.route("/user/list")
def show_users():
    users = User.query.all()
    return render_template("user/list.html", users=users)
```

### 2. エラーメッセージは友達

- エラーが出ても焦らない
- エラーメッセージをしっかり読む
- 一行ずつデバッグする

### 3. 動くものから始める

- 完璧を求めない
- まず動くもの（ハードコード）を作る
- その後で改善する

## 📚 参考資料

1. **Flask 公式チュートリアル**: 基本的な使い方
2. **HTML/CSS 基礎**: 画面を作るため
3. **SQLite 基礎**: データベースを理解するため

## 🎯 30 日後の目標

- ユーザー登録・ログイン機能
- プロジェクト作成・一覧表示
- タスク作成・編集・削除
- 簡単なダッシュボード

**重要**: 完璧である必要はありません。動くものを作ることが最優先です。
