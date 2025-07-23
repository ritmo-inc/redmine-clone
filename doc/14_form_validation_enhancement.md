# Day 14: フォームバリデーション強化

---

## 今日のゴール

ユーザーの入力データをより厳密にチェックし、安全で使いやすいフォームを作成する

---

## なぜこれを学ぶのか？

ユーザーからの入力は、アプリケーションの安全性に直結します。適切なバリデーション（検証）を行うことで、不正なデータの侵入を防ぎ、ユーザーにとって使いやすいインターフェースを提供できます。

---

## 実装内容

### 1. カスタムバリデーション関数の作成

```python
# app/forms/user.py
def validate_email(self, email):
    """メールアドレスの重複チェック"""
    if email.data:
        user = User.query.filter_by(email=email.data.lower()).first()
        if user:
            raise ValidationError("このメールアドレスは既に登録されています。")

def validate_password(self, password):
    """パスワード強度のチェック"""
    if password.data and len(password.data) < 8:
        raise ValidationError("パスワードは8文字以上で設定してください。")
```

### 2. リアルタイムバリデーションの実装

```javascript
// static/js/validation.js
function validatePasswordStrength(password) {
  const minLength = 8;
  const hasNumber = /\d/.test(password);
  const hasLetter = /[a-zA-Z]/.test(password);

  if (password.length < minLength) {
    return "パスワードは8文字以上で入力してください";
  }
  if (!hasNumber || !hasLetter) {
    return "パスワードには数字と文字の両方を含めてください";
  }
  return null;
}
```

### 3. フォームエラーの統一的な表示

```python
# app/core/error_helpers.py
def validate_required_fields(fields):
    """必須フィールドの一括チェック"""
    missing_fields = []
    for field_name, value in fields.items():
        if not value or not value.strip():
            missing_fields.append(field_name)

    if missing_fields:
        return f"以下の項目は必須です: {', '.join(missing_fields)}"
    return None
```

---

## ポイント解説

### 1. バリデーションの階層

- **フロントエンド**: JavaScript による即座のフィードバック
- **フォームレベル**: WTForms による構造的チェック
- **ビジネスロジック**: アプリケーション固有のルール

### 2. セキュリティの重要性

家の鍵をかけるのと同じように、安全確認は怠れません。ユーザー入力の検証は、アプリケーションを守る最初の防御線です。

### 3. ユーザー体験の向上

エラーは分かりやすく、修正方法も明確に示すことで、ユーザーがストレスなく操作できます。

---

## 今日の成果

`task run` でサーバーを起動し、以下を確認してください：

1. 不正なメールアドレス形式でエラーが表示される
2. 短すぎるパスワードで警告が出る
3. 重複するメールアドレスで登録ができない

---

## まとめ

- バリデーションは多層防御が基本
- ユーザーフレンドリーなエラーメッセージが重要
- セキュリティとユーザビリティの両立を目指す
