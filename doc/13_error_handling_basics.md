# Day 13: エラーハンドリングの基礎

---

## 今日のゴール

ユーザーが間違った操作をしても適切にエラーを表示し、アプリが正常に動作し続けるようにする

---

## なぜこれを学ぶのか？

Web アプリケーションでは、ユーザーが予期しない操作をしたり、データベースにアクセスできなかったりすることがあります。そんな時にアプリが止まってしまわないよう、適切にエラーを処理する方法を学びます。

---

## 実装内容

### 1. 基本的なエラーページの作成

404（ページが見つからない）や 500（サーバーエラー）が発生した時の専用ページを作成します。

```python
# app/__init__.py に追加
@app.errorhandler(404)
def not_found_error(error):
    return render_template("errors/404.html"), 404

@app.errorhandler(500)
def internal_error(error):
    db.session.rollback()
    return render_template("errors/500.html"), 500
```

### 2. フォームバリデーションエラーの表示

ユーザーが入力を間違えた時に、分かりやすくエラーを表示する仕組みを改善します。

```python
# フォーム処理での適切なエラーハンドリング
if form.validate_on_submit():
    # 正常処理
    pass
else:
    # エラーがある場合の処理
    for field, errors in form.errors.items():
        for error in errors:
            flash(f"{field}: {error}", "error")
```

### 3. データベースエラーの処理

データベース操作でエラーが発生した場合の安全な処理方法を実装します。

```python
try:
    db.session.add(new_user)
    db.session.commit()
    flash("ユーザーが正常に作成されました", "success")
except Exception as e:
    db.session.rollback()
    flash("データベースエラーが発生しました", "error")
    return redirect(url_for("user.register"))
```

---

## ポイント解説

### 1. エラーの種類

- **404 エラー**: 存在しないページにアクセスした時
- **500 エラー**: サーバー側でプログラムエラーが発生した時
- **バリデーションエラー**: フォーム入力に問題がある時

### 2. try-except 文の使い方

ゲームで言うなら、失敗した時のセーブポイントから再開するようなものです。エラーが起きても安全に処理を続けられます。

### 3. ユーザビリティの向上

エラーが発生しても、ユーザーが何をすべきかが分かるメッセージを表示することが重要です。

---

## 今日の成果

`task run` でサーバーを起動し、以下を確認してください：

1. 存在しない URL にアクセスして 404 ページが表示される
2. フォームに不正な値を入力してエラーメッセージが表示される
3. エラーが発生してもアプリケーションが停止しない

---

## まとめ

- エラーハンドリングはユーザー体験の向上に重要
- try-except 文でデータベースエラーを安全に処理
- 分かりやすいエラーメッセージでユーザーをサポート
